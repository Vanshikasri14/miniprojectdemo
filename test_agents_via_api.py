"""Test all 8 agents via API endpoint."""

import requests
import time
import json

BASE_URL = "http://localhost:8000"


def test_agents_execution():
    """Test that all 8 agents execute through the API."""
    print("=" * 80)
    print("TESTING ALL 8 AGENTS VIA API")
    print("=" * 80)
    
    # Create a new run
    print("\n📝 Creating new run...")
    
    run_data = {
        "user_id": "test_user",
        "problem_statement": "Build a classification model to predict customer churn in telecom",
        "mode": "ps_provided"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/runs", json=run_data, timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Failed to create run: {response.status_code}")
            print(f"Response: {response.text}")
            return False
        
        run = response.json()
        run_id = run.get("run_id") or run.get("id")
        print(f"✅ Created run: {run_id}")
        print(f"   Status: {run.get('status')}")
        print(f"   Response: {run}")
        
        # Wait for execution to complete
        print(f"\n⏳ Waiting for agents to execute...")
        max_wait = 120  # 2 minutes
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            # Get run details
            response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}", timeout=10)
            
            if response.status_code != 200:
                print(f"❌ Failed to get run details: {response.status_code}")
                return False
            
            run_details = response.json()
            status = run_details.get("status")
            
            print(f"   Status: {status}", end="\r")
            
            if status in ["completed", "failed"]:
                break
            
            time.sleep(2)
        
        # Get final run details
        response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}", timeout=10)
        run_details = response.json()
        
        print(f"\n\n📊 Final Run Status: {run_details.get('status')}")
        
        # Get agent logs
        print(f"\n📋 Fetching agent logs...")
        response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}/logs", timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Failed to get logs: {response.status_code}")
            return False
        
        logs_data = response.json()
        logs = logs_data.get("logs", []) if isinstance(logs_data, dict) else logs_data
        print(f"✅ Retrieved {len(logs)} log entries")
        
        # Analyze which agents executed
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
        
        agents_found = set()
        
        for log in logs:
            agent_name = log.get("agent_name", "")
            message = log.get("message", "")
            # Check agent_name field first, then message content
            for agent in expected_agents:
                if agent == agent_name or agent in message or agent.replace("Agent", "").lower() in message.lower():
                    agents_found.add(agent)
        
        print(f"\n🔍 Agent Execution Analysis:")
        print(f"   Expected: {len(expected_agents)} agents")
        print(f"   Found: {len(agents_found)} agents")
        
        for agent in expected_agents:
            status = "✅ EXECUTED" if agent in agents_found else "❌ NOT FOUND"
            print(f"   {agent}: {status}")
        
        # Show sample logs
        print(f"\n📝 Sample Log Entries:")
        for log in logs[:10]:
            print(f"   [{log.get('level')}] {log.get('message')[:80]}...")
        
        if len(agents_found) == len(expected_agents):
            print(f"\n✅ SUCCESS: All 8 agents executed!")
            return True
        else:
            print(f"\n⚠️  WARNING: Only {len(agents_found)}/8 agents executed")
            print(f"   Missing: {set(expected_agents) - agents_found}")
            return False
        
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to backend at {BASE_URL}")
        print(f"   Make sure the backend is running!")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_agents_execution()
    exit(0 if success else 1)
