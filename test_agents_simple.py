"""
Simple test to demonstrate all 8 agents working with different problem statements.
"""

import requests
import time
import json

BASE_URL = "http://localhost:8000/api/v1"

# Test problems
PROBLEMS = [
    {
        "name": "Fraud Detection",
        "statement": "Detect fraudulent credit card transactions based on transaction amount, location, time, and merchant category",
        "user": "test-fraud"
    },
    {
        "name": "House Prices",
        "statement": "Predict house prices based on square footage, bedrooms, location, and year built",
        "user": "test-house"
    },
    {
        "name": "Customer Churn",
        "statement": "Predict customer churn for telecom based on usage patterns and demographics",
        "user": "test-churn"
    }
]

AGENTS = [
    "ProblemStatementAgent",
    "DataCollectionAgent",
    "PreprocessingAgent",
    "FeatureEngineeringAgent",
    "TrainingAgent",
    "EvaluationAgent",
    "DeploymentAgent",
    "ReportGenerationAgent"
]

def create_run(problem):
    """Create a new run."""
    response = requests.post(
        f"{BASE_URL}/runs",
        json={
            "user_id": problem["user"],
            "mode": "ps_provided",
            "problem_statement": problem["statement"],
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

def get_results(run_id):
    """Get run results."""
    try:
        response = requests.get(f"{BASE_URL}/runs/{run_id}/results")
        return response.json()
    except:
        return {}

def print_header(text):
    """Print header."""
    print("\n" + "="*80)
    print(text.center(80))
    print("="*80)

def print_section(text):
    """Print section."""
    print("\n" + text)
    print("-" * len(text))

def monitor_run(run_id, problem_name):
    """Monitor run progress."""
    print_section(f"Monitoring: {problem_name}")
    print(f"Run ID: {run_id}")
    
    start_time = time.time()
    last_status = None
    
    while time.time() - start_time < 120:
        status = get_status(run_id)
        current_status = status.get("status")
        current_agent = status.get("current_agent")
        completed = status.get("completed_agents", [])
        progress = status.get("progress_percentage", 0)
        
        # Print if changed
        if current_status != last_status:
            print(f"\nStatus: {current_status.upper()}")
            print(f"Progress: {progress:.1f}%")
            print(f"Current Agent: {current_agent or 'None'}")
            
            # Show agent status
            for i, agent in enumerate(AGENTS, 1):
                if agent in completed:
                    symbol = "[DONE]"
                elif agent == current_agent:
                    symbol = "[WORK]"
                else:
                    symbol = "[WAIT]"
                print(f"  {i}. {symbol} {agent}")
            
            last_status = current_status
        
        # Check if done
        if current_status in ["completed", "failed"]:
            elapsed = time.time() - start_time
            print(f"\nFinal Status: {current_status.upper()}")
            print(f"Duration: {elapsed:.2f} seconds")
            return current_status == "completed"
        
        time.sleep(2)
    
    print("\nTimeout!")
    return False

def show_results(run_id, problem_name):
    """Show results."""
    print_section(f"Results: {problem_name}")
    
    results = get_results(run_id)
    
    if not results or "error" in results:
        print("No results available")
        return
    
    # Model info
    model = results.get("model")
    if model:
        print(f"\nModel: {model.get('name', 'N/A')}")
        print(f"Algorithm: {model.get('algorithm', 'N/A')}")
        
        metrics = model.get("metrics", {})
        if metrics:
            print("\nMetrics:")
            for key, value in list(metrics.items())[:5]:
                if isinstance(value, (int, float)):
                    print(f"  {key}: {value:.4f}")
    
    # Artifacts
    artifacts = results.get("artifacts", [])
    if artifacts:
        print(f"\nArtifacts: {len(artifacts)} files generated")
        for art in artifacts[:5]:
            print(f"  - {art.get('name', 'unknown')}")

def test_problem(problem):
    """Test a single problem."""
    print_header(f"TEST: {problem['name']}")
    print(f"\nProblem: {problem['statement'][:80]}...")
    
    # Create run
    print("\nCreating run...")
    run_id = create_run(problem)
    print(f"Run created: {run_id}")
    
    # Monitor
    success = monitor_run(run_id, problem['name'])
    
    if success:
        print("\n[SUCCESS] Run completed!")
        show_results(run_id, problem['name'])
    else:
        print("\n[FAILED] Run did not complete")
    
    return success

def main():
    """Main function."""
    print_header("AGENTIC AUTOML PLATFORM - AGENT TESTING")
    print("\nTesting all 8 agents with different problem statements")
    print(f"Total tests: {len(PROBLEMS)}")
    
    # Check backend
    try:
        response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/health")
        print("[OK] Backend is running")
    except:
        print("[ERROR] Backend not accessible")
        return 1
    
    # Run tests
    results = []
    for i, problem in enumerate(PROBLEMS, 1):
        print(f"\n\n{'='*80}")
        print(f"TEST {i}/{len(PROBLEMS)}")
        print(f"{'='*80}")
        
        success = test_problem(problem)
        results.append({"name": problem["name"], "success": success})
        
        if i < len(PROBLEMS):
            print("\nWaiting 3 seconds before next test...")
            time.sleep(3)
    
    # Summary
    print_header("TEST SUMMARY")
    
    successful = sum(1 for r in results if r["success"])
    failed = len(results) - successful
    
    print(f"\nTotal: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {100*successful/len(results):.1f}%")
    
    print("\nResults:")
    for result in results:
        status = "[PASS]" if result["success"] else "[FAIL]"
        print(f"  {status} {result['name']}")
    
    return 0 if successful == len(results) else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
