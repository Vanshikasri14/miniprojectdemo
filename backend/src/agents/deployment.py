"""Deployment Agent for model deployment to Azure."""

from typing import Any, Dict

from src.agents.base import BaseAgent
from src.services.llm import OllamaLLMService
from src.services.prompts import prompts
from src.services.storage import StorageService


class DeploymentAgent(BaseAgent):
    """Agent for deploying models to Azure Container Instances."""

    def __init__(self, llm_service: OllamaLLMService, storage: StorageService) -> None:
        super().__init__(llm_service)
        self.storage = storage

    @property
    def name(self) -> str:
        return "DeploymentAgent"

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute deployment workflow."""
        await self.log(state["run_id"], "INFO", "Starting deployment preparation...")
        
        # Check if deployment is requested
        if not state.get("preferences", {}).get("deploy", False):
            await self.log(state["run_id"], "INFO", "Deployment skipped - not requested by user")
            state["deployment"] = {"status": "skipped", "reason": "deployment not requested"}
            return state
        
        model_uri = state.get("model_uri")
        if not model_uri:
            raise ValueError("Model URI is required for deployment")
        
        # Generate deployment code
        await self.log(state["run_id"], "INFO", "Generating API deployment code with LLM...")
        api_code = await self._generate_api_code(state)
        await self.log(state["run_id"], "INFO", "API code generated")
        
        # Generate Dockerfile
        await self.log(state["run_id"], "INFO", "Generating Dockerfile...")
        dockerfile = self._generate_dockerfile()
        
        # Generate requirements
        requirements = self._generate_requirements()
        await self.log(state["run_id"], "INFO", "Deployment configuration files generated")
        
        # Save deployment artifacts
        await self.storage.save_text(api_code, state["run_id"], "deployment/app.py")
        await self.storage.save_text(dockerfile, state["run_id"], "deployment/Dockerfile")
        await self.storage.save_text(requirements, state["run_id"], "deployment/requirements.txt")
        await self.log(state["run_id"], "INFO", "Deployment artifacts saved successfully")
        
        # For now, just prepare deployment artifacts
        # Actual Azure deployment would require Azure credentials
        state["deployment"] = {
            "status": "prepared",
            "artifacts": {
                "api_code": f"deployment/app.py",
                "dockerfile": f"deployment/Dockerfile",
                "requirements": f"deployment/requirements.txt"
            },
            "instructions": "Deploy using: docker build -t model-api . && docker run -p 8000:8000 model-api"
        }
        
        await self.log(state["run_id"], "INFO", "Deployment preparation complete - ready to deploy")
        return state

    async def _generate_api_code(self, state: Dict) -> str:
        """Generate FastAPI deployment code using LLM."""
        feature_names = state["metadata"].get("feature_names", [])
        target_name = state["metadata"].get("transformer", {}).get("target", "target")
        
        prompt = prompts.deployment_code_generation(
            model_name=state["metadata"].get("training", {}).get("best_model", "model"),
            task_type=state["task_type"],
            feature_names=feature_names[:10],  # Limit to 10 for prompt
            target_name=target_name
        )
        
        try:
            code = await self.llm.predict(prompt)
            return code
        except:
            # Fallback to template
            return self._get_default_api_code(state)

    def _get_default_api_code(self, state: Dict) -> str:
        """Get default API code template."""
        return """from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import pandas as pd

app = FastAPI(title="ML Model API")

# Load model
model = joblib.load("model.pkl")

class PredictionRequest(BaseModel):
    features: dict

class PredictionResponse(BaseModel):
    prediction: float

@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    # Convert to DataFrame
    df = pd.DataFrame([request.features])
    
    # Make prediction
    prediction = model.predict(df)[0]
    
    return PredictionResponse(prediction=float(prediction))

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
"""

    def _generate_dockerfile(self) -> str:
        """Generate Dockerfile for deployment."""
        return """FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY model.pkl .

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
"""

    def _generate_requirements(self) -> str:
        """Generate requirements.txt for deployment."""
        return """fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
pandas==2.1.4
numpy==1.26.3
scikit-learn==1.4.0
joblib==1.3.2
"""

    async def prepare_approval_data(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare data for user approval before deployment.
        
        Shows deployment options and configurations, making deployment optional.
        """
        from src.models.schemas import ApprovalOption
        
        # Get model info
        best_model = state["metadata"].get("training", {}).get("best_model", "unknown")
        model_performance = state["metadata"].get("evaluation", {}).get("metrics", {})
        
        # Prepare deployment options
        deployment_options = [
            {
                "name": "Docker Container",
                "description": "Deploy as a containerized FastAPI service",
                "pros": ["Portable", "Easy to scale", "Isolated environment"],
                "cons": ["Requires Docker", "Additional overhead"],
                "estimated_setup_time_minutes": 10
            },
            {
                "name": "Azure Container Instances",
                "description": "Deploy to Azure ACI for serverless containers",
                "pros": ["Fully managed", "Pay per use", "Auto-scaling"],
                "cons": ["Requires Azure account", "Cloud costs"],
                "estimated_setup_time_minutes": 15
            },
            {
                "name": "Local API",
                "description": "Run as a local FastAPI service",
                "pros": ["No cloud costs", "Full control", "Easy debugging"],
                "cons": ["Manual management", "No auto-scaling"],
                "estimated_setup_time_minutes": 5
            }
        ]
        
        # Prepare approval data
        approval_data = {
            "type": "deployment_decision",
            "data": {
                "model_info": {
                    "best_model": best_model,
                    "performance": model_performance,
                    "task_type": state["task_type"]
                },
                "deployment_options": deployment_options,
                "artifacts_ready": True,
                "deployment_files": [
                    "app.py - FastAPI application",
                    "Dockerfile - Container configuration",
                    "requirements.txt - Python dependencies"
                ],
                "recommendation": self._get_deployment_recommendation(state)
            },
            "options": [
                ApprovalOption(
                    label="Deploy Model",
                    value="approve",
                    description="Proceed with model deployment",
                    is_default=False
                ),
                ApprovalOption(
                    label="Skip Deployment",
                    value="skip",
                    description="Skip deployment and complete workflow",
                    is_default=True
                ),
                ApprovalOption(
                    label="Modify Configuration",
                    value="reject",
                    description="Change deployment configuration"
                )
            ]
        }
        
        return approval_data
    
    async def apply_user_modifications(
        self,
        state: Dict[str, Any],
        modifications: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Apply user modifications to deployment configuration.
        
        Allows users to:
        - Enable/disable deployment
        - Choose deployment target
        - Modify deployment settings
        """
        # Update deployment preference
        if "deploy" in modifications:
            if "preferences" not in state:
                state["preferences"] = {}
            state["preferences"]["deploy"] = modifications["deploy"]
        
        # Update deployment target
        if "deployment_target" in modifications:
            if "preferences" not in state:
                state["preferences"] = {}
            state["preferences"]["deployment_target"] = modifications["deployment_target"]
        
        # Update deployment configuration
        if "deployment_config" in modifications:
            if "deployment" not in state:
                state["deployment"] = {}
            state["deployment"]["config"] = modifications["deployment_config"]
        
        return state
    
    def _get_deployment_recommendation(self, state: Dict[str, Any]) -> str:
        """Get deployment recommendation based on model performance."""
        metrics = state["metadata"].get("evaluation", {}).get("metrics", {})
        
        # Get primary metric value
        primary_metric = state.get("preferences", {}).get("primary_metric", "accuracy")
        metric_value = metrics.get(primary_metric, 0)
        
        # Simple recommendation logic
        if metric_value > 0.9:
            return "Excellent model performance - Recommended for production deployment"
        elif metric_value > 0.8:
            return "Good model performance - Suitable for deployment with monitoring"
        elif metric_value > 0.7:
            return "Moderate performance - Consider further tuning before deployment"
        else:
            return "Low performance - Recommend improving model before deployment"
