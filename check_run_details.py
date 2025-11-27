"""Check detailed run information to see agent execution."""

import requests
import json

# Use the run ID from the test
run_id = "b810f2cd-25b5-4f03-96e1-66dbff26d9ae"

print("="*60)
print(f"Checking Run Details: {run_id}")
print("="*60)

# Get run details
print("\n1. Run Details:")
response = requests.get(f"http://localhost:8000/api/v1/runs/{run_id}")
if response.status_code == 200:
    run_data = response.json()
    print(json.dumps(run_data, indent=2))
else:
    print(f"Failed to get run: {response.status_code}")
    print(response.text)

# Get logs
print("\n2. Agent Logs:")
response = requests.get(f"http://localhost:8000/api/v1/runs/{run_id}/logs")
if response.status_code == 200:
    logs = response.json()
    print(f"Total logs: {len(logs)}")
    print(json.dumps(logs, indent=2))
else:
    print(f"Failed to get logs: {response.status_code}")
    print(response.text)

# Check database directly
print("\n3. Checking Database:")
import psycopg2

try:
    conn = psycopg2.connect(
        "postgresql://automl:automl@localhost:5432/automl"
    )
    cursor = conn.cursor()
    
    # Check run
    cursor.execute("SELECT * FROM runs WHERE id = %s", (run_id,))
    run = cursor.fetchone()
    if run:
        print(f"Run found in database: {run}")
    else:
        print("Run not found in database")
    
    # Check agent logs
    cursor.execute("SELECT * FROM agent_logs WHERE run_id = %s", (run_id,))
    logs = cursor.fetchall()
    print(f"\nAgent logs in database: {len(logs)}")
    for log in logs:
        print(f"  - {log}")
    
    cursor.close()
    conn.close()
except Exception as e:
    print(f"Database error: {e}")
