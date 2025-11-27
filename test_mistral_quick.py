"""Quick test to verify Mistral model is working."""

import asyncio
import httpx


async def test_mistral():
    """Test Mistral model with a simple prompt."""
    print("="*60)
    print("Testing Mistral Model")
    print("="*60)
    
    prompt = """Extract the following information and return ONLY valid JSON:

Problem: "Predict customer churn based on usage patterns"

Return:
{
    "task_type": "classification or regression",
    "domain": "business domain",
    "target": "what to predict"
}"""
    
    print("\nSending prompt to Mistral...")
    print(f"Prompt: {prompt[:100]}...")
    
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "mistral",
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 256
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                output = result.get('response', '')
                
                print("\n" + "="*60)
                print("✓ Mistral Response:")
                print("="*60)
                print(output)
                print("="*60)
                
                # Check quality
                if '"task_type"' in output and '"classification"' in output:
                    print("\n✓✓✓ SUCCESS: Mistral is working correctly!")
                    print("  - JSON extraction: ✓")
                    print("  - Correct task type: ✓")
                    print("  - Model loaded: ✓")
                else:
                    print("\n⚠ WARNING: Response may need improvement")
                    print("  But Mistral is responding!")
                
                return True
            else:
                print(f"\n✗ ERROR: HTTP {response.status_code}")
                return False
                
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        print("\nTroubleshooting:")
        print("1. Check Ollama is running: docker-compose ps ollama")
        print("2. Check model is loaded: docker-compose exec ollama ollama list")
        print("3. Restart services: docker-compose restart ollama backend")
        return False


if __name__ == "__main__":
    asyncio.run(test_mistral())
