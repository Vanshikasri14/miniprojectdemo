"""
Simple demo to show agent workflow with real-time progress visualization.
"""

import requests
import time
import sys

BASE_URL = "http://localhost:8000/api/v1"

# Test problem statements
PROBLEMS = {
    "fraud": "Detect fraudulent credit card transactions based on transaction amount, location, time, and merchant category",
    "house": "Predict house prices based on square footage, bedrooms, location, and year built",
    "churn": "Predict customer churn for telecom based on usage patterns and demographics",
    "medical": "Classify disease diagnosis based on patient symptoms and lab results",
    "sales": "Forecast monthly sales revenue based on historical data and marketing spend"
}

def create_run(problem_statement):
    """Create a new run."""
    response = requests.post(
        f"{BASE_URL}/runs",
        json={
            "user_id": "demo-user",
            "mode": "ps_provided",
            "problem_statement": problem_statement,
            "preferences": {
                "auto_select_dataset": True,
                "training_budget_minutes": 5
            }
        }
    )
    return response.json()["run_id"]

def get_status(run_id):
    """Get run status."""
    response = requests.get(f"{BASE_URL}/runs/{run_id}/status")
    return response.json()

def print_progress(status):
    """Print progress visualization."""
    agents = [
        "ProblemStatementAgent",
        "DataCollectionAgent",
        "PreprocessingAgent",
        "FeatureEngineeringAgent",
        "TrainingAgent",
        "EvaluationAgent",
        "DeploymentAgent",
        "ReportGenerationAgent"
    ]
    
    completed = set(status.get("completed_agents", []))
    current = status.get("current_agent")
    
    print("\n" + "="*80)
    print(f"Status: {status['status'].upper()}")
    print(f"Progress: {status.get('progress_percentage', 0):.1f}%")
    print("="*80)
    
    for i, agent in enumerate(agents, 1):
        if agent in completed:
            symbol = "✓"
            status_text = "COMPLETED"
        elif agent == current:
            symbol = "⟳"
            status_text = "IN PROGRESS"
        else:
            symbol = "○"
            status_text = "PENDING"
        
        print(f"{i}. {symbol} {agent:<30} {status_text}")

def monitor_run(run_id, problem_name):
    """Monitor run progress."""
    print(f"\n{'='*80}")
    print(f"MONITORING: {problem_name}")
    print(f"Run ID: {run_id}")
    print(f"{'='*80}")
    
    start_time = time.time()
    last_agent = None
    
    while True:
        status = get_status(run_id)
        current_agent = status.get("current_agent")
        
        # Print progress if agent changed
        if current_agent != last_agent:
            print_progress(status)
            last_agent = current_agent
        
        # Check if done
        if status["status"] in ["completed", "failed"]:
            elapsed = time.time() - start_time
            print(f"\n{'='*80}")
            print(f"FINAL STATUS: {status['status'].upper()}")
            print(f"Duration: {elapsed:.2f} seconds")
            print(f"{'='*80}\n")
            return status["status"] == "completed"
        
        time.sleep(2)

def main():
    """Main demo function."""
    print("\n" + "="*80)
    print("AGENTIC AUTOML PLATFORM - AGENT WORKFLOW DEMO")
    print("="*80)
    
    # Check backend
    try:
        response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/health")
        print("✓ Backend is running")
    except:
        print("✗ Backend is not accessible")
        print("  Run: docker-compose up -d")
        sys.exit(1)
    
    # Choose problem
    print("\nAvailable problem statements:")
    for key, desc in PROBLEMS.items():
        print(f"  {key}: {desc[:60]}...")
    
    choice = input("\nEnter problem key (or press Enter for 'fraud'): ").strip() or "fraud"
    
    if choice not in PROBLEMS:
        print(f"Invalid choice. Using 'fraud'")
        choice = "fraud"
    
    problem_statement = PROBLEMS[choice]
    
    print(f"\nSelected: {problem_statement}")
    print("\nCreating run...")
    
    # Create and monitor run
    run_id = create_run(problem_statement)
    print(f"✓ Run created: {run_id}")
    
    success = monitor_run(run_id, choice.upper())
    
    if success:
        print("✓ All agents completed successfully!")
        
        # Show results
        try:
            response = requests.get(f"{BASE_URL}/runs/{run_id}/results")
            results = response.json()
            
            if "model" in results and results["model"]:
                print("\nMODEL INFORMATION:")
                print(f"  Name: {results['model'].get('name', 'N/A')}")
                print(f"  Algorithm: {results['model'].get('algorithm', 'N/A')}")
                
                metrics = results['model'].get('metrics', {})
                if metrics:
                    print("\n  Metrics:")
                    for key, value in list(metrics.items())[:5]:
                        if isinstance(value, (int, float)):
                            print(f"    {key}: {value:.4f}")
            
            artifacts = results.get("artifacts", [])
            if artifacts:
                print(f"\n  Generated {len(artifacts)} artifacts")
        except:
            pass
    else:
        print("✗ Run failed")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
