"""Test that all 8 agents are logging their progress."""

import requests
import time
import subprocess
import threading

def watch_logs(run_id):
    """Watch Docker logs in real-time."""
    print("\n" + "="*60)
    print("AGENT EXECUTION LOGS (Real-time)")
    print("="*60 + "\n")
    
    cmd = f'docker logs miniproject-backend-1 --follow 2>&1 | findstr "[Agent]"'
    process = subprocess.Popen(
        cmd,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    
    try:
        for line in process.stdout:
            print(line.strip())
    except KeyboardInterrupt:
        process.kill()

print("="*60)
print("Testing All 8 Agents with Logging")
print("="*60)

# Create a new run
payload = {
    "user_id": "test_all_agents",
    "problem_statement": "Build a regression model to predict house prices based on features like size, location, and age",
    "dataset_source": "synthetic",
    "target_column": "price",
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
    
    # Start watching logs in a separate thread
    log_thread = threading.Thread(target=watch_logs, args=(run_id,), daemon=True)
    log_thread.start()
    
    print("\n2. Monitoring workflow execution...")
    print("   (Watch for agent logs below)")
    print("   (Press Ctrl+C to stop monitoring)\n")
    
    # Wait for workflow to complete
    start_time = time.time()
    last_agent = None
    
    while time.time() - start_time < 180:  # 3 minute timeout
        try:
            response = requests.get(f"http://localhost:8000/api/v1/runs/{run_id}")
            if response.status_code == 200:
                run_info = response.json()
                status = run_info.get("status")
                current_agent = run_info.get("current_agent")
                
                if current_agent != last_agent:
                    print(f"\n>>> Current Agent: {current_agent} <<<")
                    last_agent = current_agent
                
                if status in ["completed", "failed"]:
                    print(f"\n{'='*60}")
                    print(f"Workflow {status.upper()}!")
                    print(f"{'='*60}")
                    print(f"\nFinal Status:")
                    print(f"  Status: {status}")
                    print(f"  Task Type: {run_info.get('task_type')}")
                    print(f"  Domain: {run_info.get('domain')}")
                    print(f"  Execution Time: {time.time() - start_time:.1f}s")
                    break
            
            time.sleep(2)
        except KeyboardInterrupt:
            print("\n\nMonitoring stopped by user")
            break
    
    # Give logs a moment to flush
    time.sleep(2)
    
else:
    print(f"✗ Failed to create run: {response.status_code}")
    print(response.text)
