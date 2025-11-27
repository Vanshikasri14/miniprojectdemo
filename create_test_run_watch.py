"""Create a test run and immediately check backend logs."""

import requests
import time

print("Creating new test run...")

payload = {
    "user_id": "test_user_debug",
    "problem_statement": "Predict house prices based on features",
    "dataset_source": "synthetic",
    "target_column": "price",
    "problem_type": "regression",
    "mode": "ps_provided"
}

response = requests.post(
    "http://localhost:8000/api/v1/runs",
    json=payload
)

if response.status_code == 200:
    run_data = response.json()
    run_id = run_data["run_id"]
    print(f"✓ Run created: {run_id}")
    print(f"\nNow check backend logs with:")
    print(f"docker logs miniproject-backend-1 --follow")
    print(f"\nOr check for this run specifically:")
    print(f"docker logs miniproject-backend-1 2>&1 | grep -i '{run_id}'")
else:
    print(f"✗ Failed: {response.status_code}")
    print(response.text)
