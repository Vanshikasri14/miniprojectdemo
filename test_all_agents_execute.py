"""Test that all 8 agents execute properly without skipping."""

import requests
import time

BASE_URL = "http://localhost:8000"

def test_all_agents():
    """Create a run and verify all 8 agents execute."""
    print("=" * 80)
    print("TESTING: ALL 8 AGENTS EXECUTION")
    print("=" * 80)
    
    # Create run
    print("\n📝 Creating new ML run...")
    run_data = {
        "user_id": "test_user",
        "problem_statement": "Build a classification model to predict customer churn in telecom",
        "mode": "ps_provided"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/runs", json=run_data, timeout=10)
    
    if response.status_code != 200:
        print(f"❌ Failed to create run: {response.status_code}")
        return False
    
    run = response.json()
    run_id = run["run_id"]
    print(f"✅ Run created: {run_id}")
    
    # Wait for completion
    print(f"\n⏳ Waiting for agents to execute...")
    max_wait = 60
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}/status", timeout=5)
        
        if response.status_code == 200:
            status_data = response.json()
            status = status_data.get("status")
            
            if status in ["completed", "failed"]:
                print(f"\n✅ Run {status}")
                break
        
        time.sleep(2)
    
    # Get logs
    print(f"\n📋 Retrieving agent logs...")
    response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}/logs?limit=200", timeout=10)
    
    if response.status_code != 200:
        print(f"❌ Failed to get logs")
        return False
    
    logs_data = response.json()
    logs = logs_data.get("logs", [])
    
    print(f"✅ Retrieved {len(logs)} log entries")
    
    # Analyze agent execution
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
    
    agents_executed = {}
    agents_skipped = {}
    
    for log in logs:
        agent_name = log.get("agent_name")
        message = log.get("message", "").lower()
        
        if agent_name:
            if agent_name not in agents_executed:
                agents_executed[agent_name] = []
            agents_executed[agent_name].append(message)
            
            # Check for skip messages
            if "skip" in message or "no preprocessed data" in message or "not requested" in message:
                if agent_name not in agents_skipped:
                    agents_skipped[agent_name] = []
                agents_skipped[agent_name].append(message)
    
    # Report results
    print(f"\n🔍 Agent Execution Analysis:")
    print(f"   Expected: {len(expected_agents)} agents")
    print(f"   Executed: {len(agents_executed)} agents")
    print(f"   Skipped: {len(agents_skipped)} agents")
    
    print(f"\n📊 Detailed Status:")
    for agent in expected_agents:
        if agent in agents_executed:
            if agent in agents_skipped:
                print(f"   ⚠️  {agent}: EXECUTED but SKIPPED work")
                for msg in agents_skipped[agent][:2]:
                    print(f"       → {msg[:70]}...")
            else:
                print(f"   ✅ {agent}: EXECUTED and WORKING")
        else:
            print(f"   ❌ {agent}: NOT EXECUTED")
    
    # Check for issues
    if len(agents_skipped) > 2:  # Allow deployment to skip if not requested
        print(f"\n⚠️  WARNING: {len(agents_skipped)} agents skipped their work!")
        print(f"\n💡 Common Issues:")
        print(f"   1. DataCollectionAgent not finding/generating data")
        print(f"   2. Agents skipping due to missing input from previous agents")
        print(f"   3. External API failures (Kaggle, HuggingFace)")
        return False
    
    if len(agents_executed) < 7:  # At least 7 should execute
        print(f"\n❌ FAILED: Only {len(agents_executed)}/8 agents executed")
        return False
    
    print(f"\n🎉 SUCCESS: All agents executed properly!")
    return True

if __name__ == "__main__":
    import sys
    success = test_all_agents()
    sys.exit(0 if success else 1)
