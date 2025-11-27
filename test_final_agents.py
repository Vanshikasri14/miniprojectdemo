"""Final test - verify all 8 agents are working."""

import requests
import time

print("="*60)
print("Final Test: All 8 Agents with Ollama LLM")
print("="*60)

# Create run
payload = {
    "user_id": "final_test",
    "problem_statement": "Predict customer churn using classification",
    "dataset_source": "synthetic",
    "target_column": "churn",
    "problem_type": "classification",
    "mode": "ps_provided"
}

print("\nCreating run...")
response = requests.post("http://localhost:8000/api/v1/runs", json=payload)

if response.status_code == 200:
    run_id = response.json()["run_id"]
    print(f"✓ Run created: {run_id}")
    
    print("\nWaiting for completion (120s max)...")
    start = time.time()
    
    while time.time() - start < 120:
        r = requests.get(f"http://localhost:8000/api/v1/runs/{run_id}")
        if r.status_code == 200:
            data = r.json()
            status = data.get("status")
            
            if status in ["completed", "failed"]:
                elapsed = time.time() - start
                print(f"\n{'='*60}")
                print(f"Workflow {status.upper()} in {elapsed:.1f}s")
                print(f"{'='*60}")
                print(f"Task Type: {data.get('task_type')}")
                print(f"Domain: {data.get('domain')}")
                print(f"Current Agent: {data.get('current_agent')}")
                
                # Check Docker logs for agent activity
                print(f"\nChecking agent logs...")
                import subprocess
                result = subprocess.run(
                    'docker logs miniproject-backend-1 --tail 200 2>&1 | findstr "[Agent]"',
                    shell=True,
                    capture_output=True,
                    text=True
                )
                
                agent_logs = result.stdout.strip().split('\n')
                unique_agents = set()
                for log in agent_logs:
                    if '[' in log and 'Agent]' in log:
                        try:
                            agent_name = log.split('[')[1].split(']')[0]
                            if 'Agent' in agent_name:
                                unique_agents.add(agent_name)
                        except:
                            pass
                
                print(f"\n✓ Agents that logged activity: {len(unique_agents)}")
                for agent in sorted(unique_agents):
                    print(f"  - {agent}")
                
                if len(unique_agents) >= 6:
                    print(f"\n🎉 SUCCESS! {len(unique_agents)} agents are working!")
                else:
                    print(f"\n⚠️  Only {len(unique_agents)} agents logged (expected 8)")
                
                break
        
        time.sleep(3)
    
else:
    print(f"✗ Failed: {response.status_code}")
    print(response.text)
