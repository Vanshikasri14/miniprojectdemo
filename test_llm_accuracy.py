"""
Test LLM accuracy for AutoML agent tasks.
Compares different models on typical agent reasoning tasks.
"""

import asyncio
import httpx
import time
from typing import Dict, List


class LLMAccuracyTester:
    """Test LLM accuracy on AutoML tasks."""
    
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama_url = ollama_url
        self.results = []
    
    async def test_model(self, model: str) -> Dict:
        """Test a specific model on various tasks."""
        print(f"\n{'='*60}")
        print(f"Testing Model: {model}")
        print(f"{'='*60}\n")
        
        tasks = [
            self.test_problem_analysis(model),
            self.test_json_extraction(model),
            self.test_algorithm_selection(model),
            self.test_feature_reasoning(model),
        ]
        
        results = await asyncio.gather(*tasks)
        
        avg_score = sum(r['score'] for r in results) / len(results)
        avg_time = sum(r['time'] for r in results) / len(results)
        
        return {
            'model': model,
            'average_score': avg_score,
            'average_time': avg_time,
            'task_results': results
        }
    
    async def test_problem_analysis(self, model: str) -> Dict:
        """Test problem statement analysis."""
        prompt = """Analyze this problem statement and extract key information:
        
"I want to predict customer churn based on usage patterns and demographics."

Return ONLY a JSON object with:
{
    "task_type": "classification or regression",
    "domain": "business domain",
    "target": "what to predict",
    "features": ["list", "of", "features"]
}"""
        
        start = time.time()
        response = await self.call_ollama(model, prompt)
        elapsed = time.time() - start
        
        # Check if response contains valid JSON
        score = 0
        if '"task_type"' in response and '"classification"' in response:
            score += 25
        if '"domain"' in response:
            score += 25
        if '"target"' in response and 'churn' in response.lower():
            score += 25
        if '"features"' in response:
            score += 25
        
        print(f"  ✓ Problem Analysis: {score}% ({elapsed:.2f}s)")
        return {'task': 'problem_analysis', 'score': score, 'time': elapsed}
    
    async def test_json_extraction(self, model: str) -> Dict:
        """Test JSON extraction accuracy."""
        prompt = """Extract dataset information and return ONLY valid JSON:

Dataset: "Iris flower classification dataset with 150 samples"

Return:
{
    "name": "dataset name",
    "samples": number,
    "task": "classification or regression"
}"""
        
        start = time.time()
        response = await self.call_ollama(model, prompt)
        elapsed = time.time() - start
        
        score = 0
        if '"name"' in response and 'iris' in response.lower():
            score += 33
        if '"samples"' in response and '150' in response:
            score += 33
        if '"task"' in response and 'classification' in response.lower():
            score += 34
        
        print(f"  ✓ JSON Extraction: {score}% ({elapsed:.2f}s)")
        return {'task': 'json_extraction', 'score': score, 'time': elapsed}
    
    async def test_algorithm_selection(self, model: str) -> Dict:
        """Test algorithm selection reasoning."""
        prompt = """Given a classification task with 1000 samples and 20 features, 
recommend the top 3 algorithms. Return ONLY a JSON array:

["algorithm1", "algorithm2", "algorithm3"]

Choose from: logistic_regression, random_forest, svm, neural_network, xgboost"""
        
        start = time.time()
        response = await self.call_ollama(model, prompt)
        elapsed = time.time() - start
        
        score = 0
        good_choices = ['random_forest', 'xgboost', 'logistic_regression', 'svm']
        
        for algo in good_choices:
            if algo in response.lower():
                score += 25
        
        print(f"  ✓ Algorithm Selection: {score}% ({elapsed:.2f}s)")
        return {'task': 'algorithm_selection', 'score': score, 'time': elapsed}
    
    async def test_feature_reasoning(self, model: str) -> Dict:
        """Test feature engineering reasoning."""
        prompt = """For a customer churn prediction task, suggest 3 useful engineered features.
Return ONLY a JSON array:

["feature1_description", "feature2_description", "feature3_description"]"""
        
        start = time.time()
        response = await self.call_ollama(model, prompt)
        elapsed = time.time() - start
        
        score = 0
        keywords = ['usage', 'frequency', 'time', 'ratio', 'average', 'total']
        
        for keyword in keywords:
            if keyword in response.lower():
                score += 16
        
        if '[' in response and ']' in response:
            score += 4
        
        print(f"  ✓ Feature Reasoning: {score}% ({elapsed:.2f}s)")
        return {'task': 'feature_reasoning', 'score': score, 'time': elapsed}
    
    async def call_ollama(self, model: str, prompt: str) -> str:
        """Call Ollama API."""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.ollama_url}/api/generate",
                    json={
                        "model": model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.3,
                            "num_predict": 512
                        }
                    }
                )
                
                if response.status_code == 200:
                    return response.json().get('response', '')
                else:
                    return ""
        except Exception as e:
            print(f"    ERROR: {e}")
            return ""
    
    def print_summary(self, results: List[Dict]):
        """Print comparison summary."""
        print(f"\n{'='*60}")
        print("SUMMARY: Model Comparison")
        print(f"{'='*60}\n")
        
        print(f"{'Model':<25} {'Accuracy':<12} {'Avg Time':<12} {'Rating'}")
        print(f"{'-'*60}")
        
        for result in sorted(results, key=lambda x: x['average_score'], reverse=True):
            model = result['model']
            score = result['average_score']
            time_avg = result['average_time']
            
            # Rating
            if score >= 90:
                rating = "⭐⭐⭐⭐⭐ Excellent"
            elif score >= 80:
                rating = "⭐⭐⭐⭐ Very Good"
            elif score >= 70:
                rating = "⭐⭐⭐ Good"
            elif score >= 60:
                rating = "⭐⭐ Fair"
            else:
                rating = "⭐ Poor"
            
            print(f"{model:<25} {score:>5.1f}%      {time_avg:>5.2f}s      {rating}")
        
        print(f"\n{'='*60}")
        print("Recommendation:")
        best = max(results, key=lambda x: x['average_score'])
        print(f"  Best Model: {best['model']}")
        print(f"  Accuracy: {best['average_score']:.1f}%")
        print(f"  Avg Time: {best['average_time']:.2f}s")
        print(f"{'='*60}\n")


async def main():
    """Main test function."""
    print("="*60)
    print("LLM Accuracy Test for AutoML Platform")
    print("="*60)
    print("\nThis will test different models on typical agent tasks:")
    print("  1. Problem statement analysis")
    print("  2. JSON extraction")
    print("  3. Algorithm selection")
    print("  4. Feature engineering reasoning")
    print("\nNote: Make sure Ollama is running with models pulled.")
    print("="*60)
    
    # Models to test
    models_to_test = [
        "tinyllama",           # Current model
        "llama3.2:3b",        # Recommended
        # "phi3:mini",          # Uncomment if you want to test
        # "mistral:7b-instruct-q4_0",  # Uncomment if you want to test
    ]
    
    tester = LLMAccuracyTester()
    results = []
    
    for model in models_to_test:
        try:
            result = await tester.test_model(model)
            results.append(result)
        except Exception as e:
            print(f"\nERROR testing {model}: {e}")
            print("Make sure the model is pulled: docker-compose exec ollama ollama pull {model}")
    
    if results:
        tester.print_summary(results)
    else:
        print("\nNo results to display. Make sure Ollama is running and models are pulled.")


if __name__ == "__main__":
    asyncio.run(main())
