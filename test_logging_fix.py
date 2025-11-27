"""Test if agent logging is now working."""

import requests
import time

print("="*60)
print("Testing Agent Logging Fix")
print("="*60)

# Create a new run
payload = {
    "user_id": "test_logging",
    "problem_statement": "Build a model to predict customer satisfaction scores",
    "dataset_source": "synthetic",
    "target_column": "satisfaction",
    "problem_type": "regression",
    "mode": "ps_provided"
}

print("\n1. Creating new run...")
response = requests.post(
    "http://localhost:8000/api/v1/runs",
    json=payload
)

if response.status_code == 200:
    run_data = response.json()
    run_id = run_data["run_id"]
    print(f"✓ Run created: {run_id}")
    
    print("\n2. Waiting for workflow to execute (30 seconds)...")
    time.sleep(30)
    
    print("\n3. Checking agent logs...")
    logs_response = requests.get(f"http://localhost:8000/api/v1/runs/{run_id}/logs")
    
    if logs_response.status_code == 200:
        logs_data = logs_response.json()
        total_logs = logs_data.get("total_logs", 0)
        logs = logs_data.get("logs", [])
        
        print(f"\n✓ Total logs found: {total_logs}")
        
        if total_logs > 0:
            print("\n✓ SUCCESS! Agent logging is working!")
            print("\nAgent logs:")
            for log in logs[:10]:  # Show first 10 logs
                agent = log.get("agent_name", "Unknown")
                level = log.get("level", "INFO")
                message = log.get("message", "")
                timestamp = log.get("timestamp", "")
                print(f"  [{timestamp}] [{agent}] [{level}] {message[:80]}...")
        else:
            print("\n✗ No logs found yet. Workflow may still be running.")
            print("   Wait a bit longer and check:")
            print(f"   http://localhost:8000/api/v1/runs/{run_id}/logs")
    else:
        print(f"✗ Failed to get logs: {logs_response.status_code}")
        
    print("\n4. Checking run status...")
    run_response = requests.get(f"http://localhost:8000/api/v1/runs/{run_id}")
    if run_response.status_code == 200:
        run_info = run_response.json()
        print(f"   Status: {run_info.get('status')}")
        print(f"   Current Agent: {run_info.get('current_agent')}")
        print(f"   Task Type: {run_info.get('task_type')}")
        print(f"   Domain: {run_info.get('domain')}")
        
else:
    print(f"✗ Failed to create run: {response.status_code}")
    print(response.text)
