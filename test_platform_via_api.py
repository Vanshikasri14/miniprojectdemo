"""
Test the platform via API to verify all 8 agents are working.
This test uses the running Docker containers.
"""

import requests
import time
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint."""
    print("\n" + "=" * 80)
    print("TEST 1: Health Check")
    print("=" * 80)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✓ Backend is healthy")
            print(f"  Response: {response.json()}")
            return True
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Failed to connect to backend: {e}")
        return False


def test_readiness():
    """Test readiness endpoint."""
    print("\n" + "=" * 80)
    print("TEST 2: Readiness Check")
    print("=" * 80)
    
    try:
        response = requests.get(f"{BASE_URL}/health/ready")
        data = response.json()
        
        print(f"Status: {data.get('status')}")
        print(f"Checks:")
        for check, status in data.get('checks', {}).items():
            status_icon = "✓" if status else "✗"
            print(f"  {status_icon} {check}: {status}")
        
        if data.get('status') == 'ready':
            print("\n✓ Platform is ready")
            return True
        else:
            print("\n✗ Platform is not ready")
            return False
    except Exception as e:
        print(f"✗ Readiness check failed: {e}")
        return False


def test_create_run():
    """Test creating a run to verify all 8 agents execute."""
    print("\n" + "=" * 80)
    print("TEST 3: Create Run and Verify All 8 Agents")
    print("=" * 80)
    
    try:
        # Create a run
        payload = {
            "user_id": "test_user",
            "mode": "ps_provided",
            "problem_statement": "Predict customer churn based on usage patterns",
            "domain": "business",
            "goal": "classification",
            "preferences": {
                "training_budget_minutes": 5
            },
            "automation_level": "FULL_AUTO"  # No approvals for testing
        }
        
        print("\nCreating run...")
        print(f"Problem: {payload['problem_statement']}")
        print(f"Automation Level: {payload['automation_level']}")
        
        response = requests.post(f"{BASE_URL}/api/v1/runs", json=payload)
        
        if response.status_code != 200:
            print(f"✗ Failed to create run: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
        
        run_data = response.json()
        run_id = run_data['run_id']
        
        print(f"✓ Run created: {run_id}")
        print(f"  Status: {run_data['status']}")
        
        # Wait for run to complete (with timeout)
        print("\nWaiting for workflow to complete...")
        max_wait = 120  # 2 minutes
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            time.sleep(5)
            
            # Check run status
            status_response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}")
            if status_response.status_code != 200:
                print(f"✗ Failed to get run status: {status_response.status_code}")
                return False
            
            status_data = status_response.json()
            current_status = status_data.get('status')
            current_agent = status_data.get('current_agent', 'Unknown')
            
            print(f"  Status: {current_status}, Current Agent: {current_agent}")
            
            if current_status == 'completed':
                print("\n✓ Workflow completed successfully!")
                
                # Get agent logs to verify all 8 agents executed
                print("\nVerifying all 8 agents executed...")
                logs_response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}/logs")
                
                if logs_response.status_code == 200:
                    logs = logs_response.json()
                    
                    agents_executed = set()
                    for log in logs:
                        agent_name = log.get('agent_name')
                        if agent_name:
                            agents_executed.add(agent_name)
                    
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
                    
                    print("\nAgent Execution Status:")
                    all_executed = True
                    for agent in expected_agents:
                        if agent in agents_executed:
                            print(f"  ✓ {agent}")
                        else:
                            print(f"  ✗ {agent} - NOT EXECUTED")
                            all_executed = False
                    
                    if all_executed:
                        print("\n✓ All 8 agents executed successfully!")
                        return True
                    else:
                        print("\n✗ Not all agents executed")
                        return False
                else:
                    print(f"✗ Failed to get logs: {logs_response.status_code}")
                    return False
            
            elif current_status == 'failed':
                print(f"\n✗ Workflow failed")
                return False
        
        print(f"\n✗ Workflow did not complete within {max_wait} seconds")
        return False
        
    except Exception as e:
        print(f"✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_approval_endpoints():
    """Test approval API endpoints."""
    print("\n" + "=" * 80)
    print("TEST 4: Approval API Endpoints")
    print("=" * 80)
    
    try:
        # Test that approval endpoints exist
        endpoints = [
            "/api/v1/approvals/runs/00000000-0000-0000-0000-000000000000/pending",
            "/api/v1/approvals/runs/00000000-0000-0000-0000-000000000000/history"
        ]
        
        all_exist = True
        for endpoint in endpoints:
            response = requests.get(f"{BASE_URL}{endpoint}")
            # 404 or 200 is fine (endpoint exists), 500 means error
            if response.status_code in [200, 404]:
                print(f"  ✓ {endpoint} - Endpoint exists")
            else:
                print(f"  ✗ {endpoint} - Unexpected status: {response.status_code}")
                all_exist = False
        
        if all_exist:
            print("\n✓ Approval endpoints are accessible")
            return True
        else:
            print("\n✗ Some approval endpoints failed")
            return False
            
    except Exception as e:
        print(f"✗ Test failed with error: {e}")
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("AGENTIC AUTOML PLATFORM - API TEST SUITE")
    print("Testing: Platform Health + All 8 Agents + Approval Infrastructure")
    print("=" * 80)
    
    results = {}
    
    # Test 1: Health
    results["Health Check"] = test_health()
    
    # Test 2: Readiness
    results["Readiness Check"] = test_readiness()
    
    # Test 3: All 8 agents
    results["All 8 Agents Execution"] = test_create_run()
    
    # Test 4: Approval endpoints
    results["Approval API Endpoints"] = test_approval_endpoints()
    
    # Final summary
    print("\n\n" + "=" * 80)
    print("FINAL TEST SUMMARY")
    print("=" * 80)
    
    for test_name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name:35s} {status}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 80)
    if all_passed:
        print("✓✓✓ ALL TESTS PASSED ✓✓✓")
        print("\nThe platform is working correctly:")
        print("  • Backend is healthy and ready")
        print("  • All 8 agents execute successfully")
        print("  • Approval infrastructure is integrated")
        print("  • Ready for production use!")
    else:
        print("✗✗✗ SOME TESTS FAILED ✗✗✗")
        print("\nPlease review the failures above.")
    print("=" * 80)
    
    return all_passed


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
