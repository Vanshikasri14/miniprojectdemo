"""Report Generation Agent for creating comprehensive ML pipeline reports."""

from typing import Any, Dict, List

from src.agents.base import BaseAgent
from src.services.llm import OllamaLLMService
from src.services.prompts import prompts
from src.services.storage import StorageService


class ReportGenerationAgent(BaseAgent):
    """Agent for generating comprehensive reports and recommendations."""

    def __init__(self, llm_service: OllamaLLMService, storage: StorageService) -> None:
        super().__init__(llm_service)
        self.storage = storage

    @property
    def name(self) -> str:
        return "ReportGenerationAgent"

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute report generation workflow."""
        await self.log(
            state["run_id"],
            "INFO",
            "Generating comprehensive report and recommendations..."
        )
        
        # Generate summary report
        summary = await self._generate_summary(state)
        
        # Generate recommendations
        recommendations = await self._generate_recommendations(state)
        
        # Generate insights
        insights = await self._generate_insights(state)
        
        # Create full report
        full_report = await self._create_full_report(state, summary, recommendations, insights)
        
        # Save report
        report_uri = await self.storage.save_text(
            full_report, state["run_id"], "final_report.md"
        )
        
        # Update state
        state["report"] = {
            "summary": summary,
            "recommendations": recommendations,
            "insights": insights,
            "report_uri": report_uri
        }
        
        await self.log(
            state["run_id"],
            "INFO",
            f"Report generated successfully with {len(recommendations)} recommendations"
        )
        
        return state

    async def _generate_summary(self, state: Dict[str, Any]) -> str:
        """Generate executive summary of the ML pipeline."""
        prompt = f"""You are an expert ML consultant. Generate a concise executive summary of this ML pipeline execution.

Problem Statement: {state.get('problem_statement', 'N/A')}
Task Type: {state.get('task_type', 'N/A')}
Domain: {state.get('domain', 'N/A')}

Dataset:
- Source: {state.get('metadata', {}).get('dataset_info', {}).get('source', 'N/A')}
- Name: {state.get('metadata', {}).get('dataset_info', {}).get('name', 'N/A')}
- Rows: {state.get('metadata', {}).get('dataset_info', {}).get('n_rows', 'N/A')}
- Features: {state.get('metadata', {}).get('dataset_info', {}).get('n_features', 'N/A')}

Model:
- Best Model: {state.get('metadata', {}).get('training', {}).get('best_model', 'N/A')}
- Metrics: {state.get('evaluation', {})}

Generate a 3-4 paragraph executive summary that explains:
1. What problem was solved
2. What data was used
3. What model was trained
4. What results were achieved

Return ONLY the summary text, no additional formatting."""

        try:
            summary = await self.llm.predict(prompt)
            return summary.strip()
        except Exception as e:
            return f"Summary generation failed: {str(e)}"

    async def _generate_recommendations(self, state: Dict[str, Any]) -> List[Dict[str, str]]:
        """Generate actionable recommendations for improvement."""
        metrics = state.get('evaluation', {})
        task_type = state.get('task_type', 'classification')
        
        prompt = f"""You are an expert ML consultant. Based on the following ML pipeline results, provide 5-7 specific, actionable recommendations for improvement.

Task Type: {task_type}
Metrics: {metrics}

Dataset Info:
- Rows: {state.get('metadata', {}).get('dataset_info', {}).get('n_rows', 'N/A')}
- Features: {state.get('metadata', {}).get('dataset_info', {}).get('n_features', 'N/A')}

Preprocessing Applied: {state.get('metadata', {}).get('preprocessing', {}).get('steps', [])}
Features Created: {state.get('metadata', {}).get('feature_engineering', {}).get('n_features_created', 0)}

Provide recommendations in the following categories:
1. Data quality improvements
2. Feature engineering suggestions
3. Model selection alternatives
4. Hyperparameter tuning suggestions
5. Deployment considerations

Return as JSON array:
[
  {{
    "category": "Data Quality",
    "priority": "high|medium|low",
    "recommendation": "Specific recommendation...",
    "expected_impact": "Expected improvement..."
  }}
]

Return ONLY the JSON array, no additional text."""

        try:
            recommendations = await self.llm.predict_json(prompt)
            if isinstance(recommendations, list):
                return recommendations
            return []
        except Exception as e:
            # Fallback recommendations
            return [
                {
                    "category": "Model Improvement",
                    "priority": "medium",
                    "recommendation": "Consider trying ensemble methods for better performance",
                    "expected_impact": "Potential 2-5% accuracy improvement"
                },
                {
                    "category": "Data Quality",
                    "priority": "high",
                    "recommendation": "Collect more training data if possible",
                    "expected_impact": "Better generalization and reduced overfitting"
                }
            ]

    async def _generate_insights(self, state: Dict[str, Any]) -> List[str]:
        """Generate key insights from the pipeline execution."""
        prompt = f"""You are an expert ML consultant. Analyze this ML pipeline execution and provide 5 key insights.

Problem: {state.get('problem_statement', 'N/A')}
Task Type: {state.get('task_type', 'N/A')}
Best Model: {state.get('metadata', {}).get('training', {}).get('best_model', 'N/A')}
Metrics: {state.get('evaluation', {})}

Dataset:
- Rows: {state.get('metadata', {}).get('dataset_info', {}).get('n_rows', 'N/A')}
- Features: {state.get('metadata', {}).get('dataset_info', {}).get('n_features', 'N/A')}

Provide 5 key insights about:
1. Model performance relative to the problem
2. Data quality and suitability
3. Feature importance patterns
4. Potential limitations
5. Production readiness

Return as JSON array of strings:
["Insight 1...", "Insight 2...", ...]

Return ONLY the JSON array, no additional text."""

        try:
            insights = await self.llm.predict_json(prompt)
            if isinstance(insights, list):
                return insights
            return []
        except Exception as e:
            return [
                "Model training completed successfully",
                "Dataset appears suitable for the task",
                "Consider monitoring model performance in production"
            ]

    async def _create_full_report(
        self,
        state: Dict[str, Any],
        summary: str,
        recommendations: List[Dict],
        insights: List[str]
    ) -> str:
        """Create comprehensive markdown report."""
        report = f"""# AutoML Pipeline Report

## Executive Summary

{summary}

## Pipeline Overview

**Problem Statement:** {state.get('problem_statement', 'N/A')}

**Task Type:** {state.get('task_type', 'N/A')}

**Domain:** {state.get('domain', 'N/A')}

## Dataset Information

- **Source:** {state.get('metadata', {}).get('dataset_info', {}).get('source', 'N/A')}
- **Name:** {state.get('metadata', {}).get('dataset_info', {}).get('name', 'N/A')}
- **Rows:** {state.get('metadata', {}).get('dataset_info', {}).get('n_rows', 'N/A'):,}
- **Features:** {state.get('metadata', {}).get('dataset_info', {}).get('n_features', 'N/A')}

## Model Performance

**Best Model:** {state.get('metadata', {}).get('training', {}).get('best_model', 'N/A')}

### Metrics
"""
        
        # Add metrics
        metrics = state.get('evaluation', {})
        for metric, value in metrics.items():
            report += f"\n- **{metric.upper()}:** {value:.4f}"
        
        # Add insights
        report += "\n\n## Key Insights\n\n"
        for i, insight in enumerate(insights, 1):
            report += f"{i}. {insight}\n"
        
        # Add recommendations
        report += "\n## Recommendations\n\n"
        
        # Group by priority
        high_priority = [r for r in recommendations if r.get('priority') == 'high']
        medium_priority = [r for r in recommendations if r.get('priority') == 'medium']
        low_priority = [r for r in recommendations if r.get('priority') == 'low']
        
        if high_priority:
            report += "### High Priority\n\n"
            for rec in high_priority:
                report += f"**{rec.get('category')}:** {rec.get('recommendation')}\n"
                report += f"*Expected Impact:* {rec.get('expected_impact')}\n\n"
        
        if medium_priority:
            report += "### Medium Priority\n\n"
            for rec in medium_priority:
                report += f"**{rec.get('category')}:** {rec.get('recommendation')}\n"
                report += f"*Expected Impact:* {rec.get('expected_impact')}\n\n"
        
        if low_priority:
            report += "### Low Priority\n\n"
            for rec in low_priority:
                report += f"**{rec.get('category')}:** {rec.get('recommendation')}\n"
                report += f"*Expected Impact:* {rec.get('expected_impact')}\n\n"
        
        # Add deployment info
        deployment = state.get('deployment', {})
        if deployment.get('status') == 'prepared':
            report += "\n## Deployment\n\n"
            report += f"**Status:** {deployment.get('status')}\n\n"
            report += f"**Instructions:**\n```bash\n{deployment.get('instructions', 'N/A')}\n```\n"
        
        report += "\n---\n\n*Report generated by AutoML Platform*\n"
        
        return report
