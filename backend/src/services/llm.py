"""LLM service for agent intelligence using Ollama and LangChain."""

import asyncio
import hashlib
import json
from typing import Any, Dict, List, Optional

import redis
from langchain.callbacks.manager import CallbackManager
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from langchain.llms.base import LLM
from langchain_community.llms import Ollama

from src.config import settings


class OllamaLLMService:
    """Service for interacting with Ollama LLM."""

    def __init__(
        self,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        enable_cache: bool = True,
    ) -> None:
        """
        Initialize Ollama LLM service.

        Args:
            model: Model name (defaults to settings.OLLAMA_MODEL)
            temperature: Sampling temperature (defaults to settings.OLLAMA_TEMPERATURE)
            max_tokens: Maximum tokens to generate (defaults to settings.OLLAMA_MAX_TOKENS)
            enable_cache: Whether to enable response caching
        """
        self.model = model or settings.OLLAMA_MODEL
        self.temperature = temperature or settings.OLLAMA_TEMPERATURE
        self.max_tokens = max_tokens or settings.OLLAMA_MAX_TOKENS
        self.enable_cache = enable_cache

        # Initialize Ollama LLM
        self.llm = Ollama(
            base_url=settings.OLLAMA_BASE_URL,
            model=self.model,
            temperature=self.temperature,
            callback_manager=CallbackManager([StreamingStdOutCallbackHandler()]),
        )

        # Initialize Redis cache if enabled
        if self.enable_cache:
            try:
                self.redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
                self.cache_ttl = 86400  # 24 hours
            except Exception as e:
                print(f"Failed to initialize Redis cache: {e}")
                self.enable_cache = False

    def _generate_cache_key(self, prompt: str, **kwargs: Any) -> str:
        """
        Generate cache key from prompt and parameters.

        Args:
            prompt: Input prompt
            **kwargs: Additional parameters

        Returns:
            str: Cache key
        """
        cache_data = {
            "model": self.model,
            "prompt": prompt,
            "temperature": self.temperature,
            **kwargs,
        }
        cache_str = json.dumps(cache_data, sort_keys=True)
        return f"llm_cache:{hashlib.sha256(cache_str.encode()).hexdigest()}"

    async def _get_from_cache(self, cache_key: str) -> Optional[str]:
        """Get response from cache."""
        if not self.enable_cache:
            return None

        try:
            cached = self.redis_client.get(cache_key)
            if cached:
                print(f"Cache hit for key: {cache_key[:16]}...")
                return cached
        except Exception as e:
            print(f"Cache read error: {e}")

        return None

    async def _save_to_cache(self, cache_key: str, response: str) -> None:
        """Save response to cache."""
        if not self.enable_cache:
            return

        try:
            self.redis_client.setex(cache_key, self.cache_ttl, response)
        except Exception as e:
            print(f"Cache write error: {e}")

    async def predict(self, prompt: str, **kwargs: Any) -> str:
        """
        Generate prediction from prompt.

        Args:
            prompt: Input prompt
            **kwargs: Additional parameters

        Returns:
            str: Generated response
        """
        # Check cache
        cache_key = self._generate_cache_key(prompt, **kwargs)
        cached_response = await self._get_from_cache(cache_key)
        if cached_response:
            return cached_response

        # Generate response with retry logic
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = await asyncio.to_thread(self.llm.invoke, prompt, **kwargs)
                
                # Save to cache
                await self._save_to_cache(cache_key, response)
                
                return response
            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    print(f"LLM request failed (attempt {attempt + 1}/{max_retries}): {e}")
                    print(f"Retrying in {wait_time} seconds...")
                    await asyncio.sleep(wait_time)
                else:
                    raise Exception(f"LLM request failed after {max_retries} attempts: {e}")

    async def predict_json(self, prompt: str, **kwargs: Any) -> Dict[str, Any]:
        """
        Generate JSON response from prompt.

        Args:
            prompt: Input prompt (should request JSON output)
            **kwargs: Additional parameters

        Returns:
            Dict: Parsed JSON response
        """
        response = await self.predict(prompt, **kwargs)
        
        # Try multiple strategies to extract JSON from response
        json_str = None
        
        # Strategy 1: Look for JSON in code blocks
        if "```json" in response:
            try:
                json_str = response.split("```json")[1].split("```")[0].strip()
            except IndexError:
                pass
        
        # Strategy 2: Look for any code block
        if not json_str and "```" in response:
            try:
                json_str = response.split("```")[1].split("```")[0].strip()
            except IndexError:
                pass
        
        # Strategy 3: Find first { to last }
        if not json_str and "{" in response and "}" in response:
            try:
                start = response.index("{")
                end = response.rindex("}") + 1
                json_str = response[start:end]
            except (ValueError, IndexError):
                pass
        
        # Strategy 4: Find first [ to last ]
        if not json_str and "[" in response and "]" in response:
            try:
                start = response.index("[")
                end = response.rindex("]") + 1
                json_str = response[start:end]
            except (ValueError, IndexError):
                pass
        
        # Strategy 5: Use the whole response
        if not json_str:
            json_str = response.strip()
        
        # Try to parse the extracted JSON
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            # Last resort: try to clean up common issues
            try:
                # Remove any leading/trailing non-JSON text
                cleaned = json_str.strip()
                # Try parsing again
                return json.loads(cleaned)
            except json.JSONDecodeError:
                print(f"Failed to parse JSON response after all strategies: {e}")
                print(f"Original response: {response[:500]}...")
                print(f"Extracted string: {json_str[:500]}...")
                raise ValueError(f"LLM did not return valid JSON: {e}")

    async def predict_list(self, prompt: str, **kwargs: Any) -> List[str]:
        """
        Generate list response from prompt.

        Args:
            prompt: Input prompt (should request list output)
            **kwargs: Additional parameters

        Returns:
            List[str]: Parsed list response
        """
        response_dict = await self.predict_json(prompt, **kwargs)
        
        # Handle different response formats
        if isinstance(response_dict, list):
            return response_dict
        elif isinstance(response_dict, dict):
            # Try common keys
            for key in ["items", "list", "results", "options"]:
                if key in response_dict:
                    return response_dict[key]
            # Return first list value found
            for value in response_dict.values():
                if isinstance(value, list):
                    return value
        
        raise ValueError("LLM response does not contain a list")

    async def batch_predict(self, prompts: List[str], **kwargs: Any) -> List[str]:
        """
        Generate predictions for multiple prompts in parallel.

        Args:
            prompts: List of input prompts
            **kwargs: Additional parameters

        Returns:
            List[str]: List of generated responses
        """
        tasks = [self.predict(prompt, **kwargs) for prompt in prompts]
        return await asyncio.gather(*tasks)

    def clear_cache(self) -> None:
        """Clear all cached responses."""
        if not self.enable_cache:
            return

        try:
            # Delete all keys matching the cache pattern
            keys = self.redis_client.keys("llm_cache:*")
            if keys:
                self.redis_client.delete(*keys)
                print(f"Cleared {len(keys)} cached responses")
        except Exception as e:
            print(f"Failed to clear cache: {e}")

    async def check_connection(self) -> bool:
        """
        Check if Ollama service is available.

        Returns:
            bool: True if connection is successful
        """
        try:
            response = await self.predict("Hello", max_tokens=10)
            return bool(response)
        except Exception as e:
            print(f"Ollama connection check failed: {e}")
            return False


# Global LLM service instance
llm_service = OllamaLLMService()


# Convenience functions
async def predict(prompt: str, **kwargs: Any) -> str:
    """Generate prediction from prompt using global LLM service."""
    return await llm_service.predict(prompt, **kwargs)


async def predict_json(prompt: str, **kwargs: Any) -> Dict[str, Any]:
    """Generate JSON response from prompt using global LLM service."""
    return await llm_service.predict_json(prompt, **kwargs)


async def predict_list(prompt: str, **kwargs: Any) -> List[str]:
    """Generate list response from prompt using global LLM service."""
    return await llm_service.predict_list(prompt, **kwargs)
