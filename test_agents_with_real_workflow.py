"""
Test all 8 agents with REAL workflow (FAST_MODE=false).
Tests external dataset search with timeouts and synthetic data fallback.
"""

import requests
import time

BASE_URL = "http://localhost:8000"

def test_workflow_with_external_search():
    """Test workflow with external dataset search (with timeouts)."""
    print("\n" + "=" * 80)
    print("Testing All 8 Agents with REAL Workflow (FAST_MODE=false)")
    print("=" * 80)
    
    # Create run
    payload = {
        "user_id": "test_user",
        "mode": "ps_provided",
        "problem_statement": "Predict customer churn",
        "domain": "business",
        "preferences": {
            "training_budget_minutes": 2,
            "auto_select_dataset": True
        },
        "automation_level": "FULL_AUTO"
    }
    
    print("\n1. Creating run...")
    response = requests.post(f"{BASE_URL}/api/v1/runs", json=payload)
    
    if response.status_code != 200:
        print(f"✗ Failed to create run: {response.status_code}")
        return False
    
    run_data = response.json()
    run_id = run_data['run_id']
    print(f"✓ Run created: {run_id}")
    
    # Monitor workflow progress
    print("\n2. Monitoring workflow progress...")
    print("   (External dataset search with 30s timeout, then synthetic data fallback)")
    
    max_wait = 120  # 2 minutes max
    start_time = time.time()
    last_agent = None
    
    while time.time() - start_time < max_wait:
        time.sleep(3)
        
        # Get run status
        status_response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}")
        if status_response.status_code != 200:
            continue
        
        status_data = status_response.json()
        current_status = status_data.get('status')
        current_agent = status_data.get('current_agent', 'Unknown')
        
        if current_agent != last_agent:
            print(f"   → {current_agent}")
            last_agent = current_agent
        
        if current_status == 'completed':
            print(f"\n✓ Workflow completed in {int(time.time() - start_time)} seconds!")
            
            # Get logs to verify all agents
            logs_response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}/logs")
            if logs_response.status_code == 200:
                logs = logs_response.json()
                agents_executed = set(log.get('agent_name') for log in logs if log.get('agent_name'))
                
                expected_agents = [
                    "ProblemStatementAgent",
                    "DataCollectionAgent",
                    "PreprocessingAgent",
                    "FeatureEngineeringAgent",
                    "TrainingAgent",
                    "EvaluationAgent",
                    "DeploymentAgent",
                    "ReportGenerationAgent"
                ]
                
                print("\n3. Verifying all 8 agents executed:")
                all_executed = True
                for agent in expected_agents:
                    if agent in agents_executed:
                        print(f"   ✓ {agent}")
                    else:
                        print(f"   ✗ {agent}")
                        all_executed = False
                
                if all_executed:
                    print("\n" + "=" * 80)
                    print("✓✓✓ SUCCESS: All 8 agents executed with REAL workflow!")
                    print("=" * 80)
                    return True
                else:
                    print("\n✗ Not all agents executed")
                    return False
            
        elif current_status == 'failed':
            print(f"\n✗ Workflow failed")
            return False
    
    print(f"\n✗ Workflow did not complete within {max_wait} seconds")
    print(f"   Last agent: {last_agent}")
    return False


if __name__ == "__main__":
    import sys
    success = test_workflow_with_external_search()
    sys.exit(0 if success else 1)
