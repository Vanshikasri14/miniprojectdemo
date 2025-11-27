"""
Detailed test to show real-time agent progress with frequent polling.
"""

import requests
import time

BASE_URL = "http://localhost:8000/api/v1"

def create_run(problem):
    """Create a new run."""
    response = requests.post(
        f"{BASE_URL}/runs",
        json={
            "user_id": "progress-test",
            "mode": "ps_provided",
            "problem_statement": problem,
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

def get_logs(run_id, limit=100):
    """Get run logs."""
    try:
        response = requests.get(f"{BASE_URL}/runs/{run_id}/logs?limit={limit}")
        return response.json().get("logs", [])
    except:
        return []

def monitor_with_logs(run_id, problem_name):
    """Monitor run with detailed logging."""
    print(f"\n{'='*80}")
    print(f"MONITORING: {problem_name}")
    print(f"Run ID: {run_id}")
    print(f"{'='*80}\n")
    
    start_time = time.time()
    last_log_count = 0
    last_agent = None
    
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
    
    while time.time() - start_time < 60:
        # Get status
        status = get_status(run_id)
        current_status = status.get("status")
        current_agent = status.get("current_agent")
        progress = status.get("progress_percentage", 0)
        
        # Get logs
        logs = get_logs(run_id)
        
        # Print new logs
        if len(logs) > last_log_count:
            new_logs = logs[last_log_count:]
            for log in new_logs:
                agent = log.get("agent_name", "Unknown")
                level = log.get("level", "INFO")
                message = log.get("message", "")
                print(f"  [{agent}] [{level}] {message[:80]}")
            last_log_count = len(logs)
        
        # Print agent change
        if current_agent != last_agent and current_agent:
            print(f"\n>>> NOW EXECUTING: {current_agent} <<<\n")
            last_agent = current_agent
        
        # Check if done
        if current_status in ["completed", "failed"]:
            elapsed = time.time() - start_time
            print(f"\n{'='*80}")
            print(f"FINAL STATUS: {current_status.upper()}")
            print(f"Duration: {elapsed:.2f} seconds")
            print(f"Total Logs: {len(logs)}")
            print(f"{'='*80}\n")
            
            # Show final agent status
            print("AGENT EXECUTION SUMMARY:")
            for i, agent in enumerate(agents, 1):
                agent_logs = [l for l in logs if l.get("agent_name") == agent]
                if agent_logs:
                    print(f"  {i}. [DONE] {agent} - {len(agent_logs)} logs")
                else:
                    print(f"  {i}. [SKIP] {agent} - no logs")
            
            return current_status == "completed"
        
        # Poll frequently to catch progress
        time.sleep(0.5)
    
    print("\nTimeout!")
    return False

def main():
    """Main function."""
    print("\n" + "="*80)
    print("DETAILED AGENT PROGRESS MONITORING")
    print("="*80)
    
    # Check backend
    try:
        response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/health")
        print("[OK] Backend is running\n")
    except:
        print("[ERROR] Backend not accessible")
        return 1
    
    # Test problem
    problem = "Predict customer lifetime value based on purchase history, demographics, and engagement metrics"
    
    print(f"Problem: {problem}\n")
    print("Creating run...")
    
    # Create and monitor run
    run_id = create_run(problem)
    print(f"Run created: {run_id}\n")
    
    success = monitor_with_logs(run_id, "Customer Lifetime Value")
    
    if success:
        print("\n[SUCCESS] All agents executed!")
    else:
        print("\n[FAILED] Run did not complete")
    
    return 0 if success else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
