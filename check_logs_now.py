"""Check logs for the test run."""
import requests

run_id = "0bea841b-4630-4b84-8946-45e380f925dd"

# Check logs
response = requests.get(f"http://localhost:8000/api/v1/runs/{run_id}/logs")
if response.status_code == 200:
    data = response.json()
    total = data.get("total_logs", 0)
    logs = data.get("logs", [])
    
    print(f"Total logs: {total}")
    print("\nLogs:")
    for log in logs[:10]:
        print(f"  [{log['agent_name']}] {log['message'][:80]}")
        
# Check run status
response = requests.get(f"http://localhost:8000/api/v1/runs/{run_id}")
if response.status_code == 200:
    data = response.json()
    print(f"\nRun Status: {data.get('status')}")
    print(f"Current Agent: {data.get('current_agent')}")
    print(f"Task Type: {data.get('task_type')}")
    print(f"Domain: {data.get('domain')}")
