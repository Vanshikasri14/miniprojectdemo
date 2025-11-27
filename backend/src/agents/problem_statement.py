"""Problem Statement Agent for parsing and generating problem statements."""

from typing import Any, Dict, List, Optional

from src.agents.base import BaseAgent
from src.services.llm import OllamaLLMService
from src.services.prompts import prompts


class ProblemStatementAgent(BaseAgent):
    """Agent for understanding and generating problem statements."""

    def __init__(self, llm_service: OllamaLLMService) -> None:
        """
        Initialize Problem Statement Agent.

        Args:
            llm_service: LLM service instance
        """
        super().__init__(llm_service)

    @property
    def name(self) -> str:
        """Agent name."""
        return "ProblemStatementAgent"

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute problem statement agent logic.

        Args:
            state: Current workflow state

        Returns:
            Dict: Updated workflow state
        """
        mode = state.get("mode", "ps_provided")
        
        if mode == "ps_provided":
            # Parse provided problem statement
            return await self.parse(state)
        elif mode == "ps_generate":
            # Generate problem statement options
            return await self.generate(state)
        else:
            raise ValueError(f"Invalid mode: {mode}")

    async def parse(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse user-provided problem statement.

        Args:
            state: Current workflow state with problem_statement

        Returns:
            Dict: Updated state with parsed information
        """
        problem_statement = state.get("problem_statement")
        if not problem_statement:
            raise ValueError("Problem statement is required for parsing")

        await self.log(
            state["run_id"],
            "INFO",
            f"Parsing problem statement: {problem_statement[:100]}..."
        )

        # Generate prompt
        prompt = prompts.problem_statement_parse(problem_statement)

        # Get LLM response
        try:
            parsed = await self.llm.predict_json(prompt)
            
            # Update state with parsed information
            state["task_type"] = parsed.get("task_type")
            state["domain"] = parsed.get("domain")
            
            # Store additional metadata
            if "metadata" not in state:
                state["metadata"] = {}
            
            state["metadata"]["target"] = parsed.get("target")
            state["metadata"]["entities"] = parsed.get("entities", [])
            state["metadata"]["keywords"] = parsed.get("keywords", [])
            state["metadata"]["constraints"] = parsed.get("constraints", {})
            state["metadata"]["plan"] = parsed.get("plan", {})

            await self.log(
                state["run_id"],
                "INFO",
                f"Successfully parsed problem statement. Task type: {state['task_type']}, Domain: {state['domain']}"
            )

            return state

        except Exception as e:
            await self.log(
                state["run_id"],
                "ERROR",
                f"Failed to parse problem statement with LLM: {str(e)}"
            )
            
            # Fallback: Use keyword-based detection
            await self.log(
                state["run_id"],
                "INFO",
                "Using fallback keyword-based detection..."
            )
            
            ps_lower = problem_statement.lower()
            
            # Detect task type from keywords
            if any(word in ps_lower for word in ["classify", "classification", "categorize", "category"]):
                state["task_type"] = "classification"
            elif any(word in ps_lower for word in ["predict", "regression", "forecast", "estimate", "price", "value", "score"]):
                state["task_type"] = "regression"
            elif any(word in ps_lower for word in ["cluster", "clustering", "segment", "group"]):
                state["task_type"] = "clustering"
            elif any(word in ps_lower for word in ["time series", "temporal", "forecast", "trend"]):
                state["task_type"] = "time-series"
            else:
                state["task_type"] = "classification"  # Default
            
            # Detect domain from keywords
            if any(word in ps_lower for word in ["finance", "financial", "stock", "trading", "investment"]):
                state["domain"] = "finance"
            elif any(word in ps_lower for word in ["health", "medical", "patient", "disease", "diagnosis"]):
                state["domain"] = "healthcare"
            elif any(word in ps_lower for word in ["retail", "sales", "customer", "product", "ecommerce", "shop"]):
                state["domain"] = "retail"
            elif any(word in ps_lower for word in ["real estate", "house", "property", "rent"]):
                state["domain"] = "real-estate"
            else:
                state["domain"] = "general"
            
            # Initialize metadata with proper keywords
            if "metadata" not in state:
                state["metadata"] = {}
            
            # Extract keywords from problem statement for dataset search
            keywords = []
            if state["task_type"]:
                keywords.append(state["task_type"])
            if state["domain"]:
                keywords.append(state["domain"])
            
            # Add common keywords from problem statement
            ps_words = problem_statement.lower().split()
            important_words = ["customer", "churn", "predict", "classification", "regression", 
                             "sales", "price", "fraud", "sentiment", "recommendation"]
            for word in important_words:
                if word in ps_words and word not in keywords:
                    keywords.append(word)
            
            state["metadata"]["target"] = "target"
            state["metadata"]["entities"] = []
            state["metadata"]["keywords"] = keywords if keywords else ["machine learning", state["task_type"]]
            state["metadata"]["constraints"] = {}
            state["metadata"]["plan"] = {}
            
            await self.log(
                state["run_id"],
                "INFO",
                f"Fallback detection complete. Task type: {state['task_type']}, Domain: {state['domain']}"
            )
            
            return state

    async def generate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate problem statement options for user.

        Args:
            state: Current workflow state with domain and goal

        Returns:
            Dict: Updated state with generated options
        """
        domain = state.get("domain")
        goal = state.get("goal", "")
        
        if not domain:
            raise ValueError("Domain is required for generating problem statements")

        await self.log(
            state["run_id"],
            "INFO",
            f"Generating problem statement options for domain: {domain}, goal: {goal}"
        )

        # Generate prompt
        prompt = prompts.problem_statement_generate(domain, goal)

        # Get LLM response
        try:
            response = await self.llm.predict_json(prompt)
            options = response.get("options", [])

            # Store options in metadata
            if "metadata" not in state:
                state["metadata"] = {}
            
            state["metadata"]["ps_options"] = options
            state["status"] = "needs_user_input"

            await self.log(
                state["run_id"],
                "INFO",
                f"Generated {len(options)} problem statement options"
            )

            return state

        except Exception as e:
            await self.log(
                state["run_id"],
                "ERROR",
                f"Failed to generate problem statements: {str(e)}"
            )
            raise

    async def select_option(self, state: Dict[str, Any], option_index: int) -> Dict[str, Any]:
        """
        Select a generated problem statement option.

        Args:
            state: Current workflow state
            option_index: Index of selected option

        Returns:
            Dict: Updated state with selected problem statement
        """
        options = state.get("metadata", {}).get("ps_options", [])
        
        if not options:
            raise ValueError("No problem statement options available")
        
        if option_index < 0 or option_index >= len(options):
            raise ValueError(f"Invalid option index: {option_index}")

        selected = options[option_index]
        
        # Update state with selected option
        state["problem_statement"] = selected["statement"]
        state["task_type"] = selected["task_type"]
        
        if "metadata" not in state:
            state["metadata"] = {}
        
        state["metadata"]["selected_ps_option"] = option_index
        state["status"] = "in_progress"

        await self.log(
            state["run_id"],
            "INFO",
            f"Selected problem statement option {option_index}: {selected['title']}"
        )

        return state

    async def validate_problem_statement(self, problem_statement: str) -> Dict[str, Any]:
        """
        Validate if a problem statement is suitable for AutoML.

        Args:
            problem_statement: Problem statement to validate

        Returns:
            Dict: Validation result with is_valid and feedback
        """
        validation_prompt = f"""You are an expert ML consultant. Evaluate if this problem statement is suitable for automated machine learning.

Problem Statement:
{problem_statement}

Evaluate based on:
1. Clarity of the problem
2. Feasibility for ML solution
3. Availability of potential data sources
4. Measurability of success

Return as JSON:
{{
    "is_valid": true/false,
    "confidence": 0.0-1.0,
    "feedback": "Detailed feedback...",
    "suggestions": ["suggestion1", "suggestion2"]
}}

Return ONLY the JSON object, no additional text."""

        try:
            result = await self.llm.predict_json(validation_prompt)
            return result
        except Exception as e:
            return {
                "is_valid": False,
                "confidence": 0.0,
                "feedback": f"Validation failed: {str(e)}",
                "suggestions": []
            }

    async def refine_problem_statement(
        self, problem_statement: str, feedback: str
    ) -> str:
        """
        Refine problem statement based on feedback.

        Args:
            problem_statement: Original problem statement
            feedback: Feedback for refinement

        Returns:
            str: Refined problem statement
        """
        refinement_prompt = f"""You are an expert ML consultant. Refine this problem statement based on the feedback.

Original Problem Statement:
{problem_statement}

Feedback:
{feedback}

Provide a refined, clearer problem statement that addresses the feedback.
Return ONLY the refined problem statement, no additional text."""

        try:
            refined = await self.llm.predict(refinement_prompt)
            return refined.strip()
        except Exception as e:
            raise ValueError(f"Failed to refine problem statement: {str(e)}")
