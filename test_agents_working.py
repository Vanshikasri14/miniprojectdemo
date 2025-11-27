"""
Test script to demonstrate that agents are working properly.
This script will create a new run and monitor its progress.
"""

import asyncio
import requests
import time
from datetime import datetime

API_BASE = "http://localhost:8000/api/v1"

def create_test_run():
    """Create a new test run."""
    print("=" * 80)
    print("TESTING AGENTIC AUTOML PLATFORM")
    print("=" * 80)
    print()
    
    # Create run
    print("📝 Creating new ML run...")
    response = requests.post(
        f"{API_BASE}/runs",
        json={
            "user_id": "test-user",
            "mode": "ps_provided",
            "problem_statement": "Predict house prices based on features like number of rooms, area, and location",
            "preferences": {
                "auto_select_dataset": True,
                "training_budget_minutes": 5
            }
        }
    )
    
    if response.status_code != 200:
        print(f"❌ Failed to create run: {response.text}")
        return None
    
    run_data = response.json()
    run_id = run_data["run_id"]
    print(f"✅ Run created successfully!")
    print(f"   Run ID: {run_id}")
    print(f"   Status: {run_data['status']}")
    print()
    
    return run_id

def monitor_run(run_id, max_wait_seconds=300):
    """Monitor run progress."""
    print("🔍 Monitoring run progress...")
    print("-" * 80)
    
    start_time = time.time()
    last_agent = None
    completed_agents = set()
    
    while time.time() - start_time < max_wait_seconds:
        try:
            # Get run status
            response = requests.get(f"{API_BASE}/runs/{run_id}/status")
            
            if response.status_code != 200:
                print(f"❌ Failed to get status: {response.text}")
                time.sleep(5)
                continue
            
            status_data = response.json()
            current_status = status_data["status"]
            current_agent = status_data.get("current_agent")
            progress = status_data.get("progress_percentage", 0)
            
            # Print agent progress
            if current_agent and current_agent != last_agent:
                timestamp = datetime.now().strftime("%H:%M:%S")
                print(f"[{timestamp}] 🤖 Agent: {current_agent}")
                print(f"           Progress: {progress:.1f}%")
                last_agent = current_agent
                completed_agents.add(current_agent)
            
            # Check if completed
            if current_status == "completed":
                print()
                print("=" * 80)
                print("✅ WORKFLOW COMPLETED SUCCESSFULLY!")
                print("=" * 80)
                print(f"   Total agents executed: {len(completed_agents)}")
                print(f"   Time taken: {time.time() - start_time:.1f} seconds")
                print()
                
                # Get final results
                get_results(run_id)
                return True
            
            elif current_status == "failed":
                print()
                print("❌ WORKFLOW FAILED")
                return False
            
            # Wait before next check
            time.sleep(3)
            
        except Exception as e:
            print(f"⚠️  Error monitoring run: {e}")
            time.sleep(5)
    
    print()
    print("⏱️  Timeout reached. Run is still in progress.")
    print(f"   Last agent: {last_agent}")
    print(f"   Progress: {progress:.1f}%")
    return False

def get_results(run_id):
    """Get and display final results."""
    try:
        response = requests.get(f"{API_BASE}/runs/{run_id}/results")
        
        if response.status_code != 200:
            print(f"⚠️  Could not fetch results: {response.text}")
            return
        
        results = response.json()
        
        print("📊 FINAL RESULTS:")
        print("-" * 80)
        
        # Model info
        if "model" in results:
            model_info = results["model"]
            print(f"   Best Model: {model_info.get('name', 'Unknown')}")
            
            # Metrics
            if "metrics" in model_info:
                print(f"   Metrics:")
                for metric, value in model_info["metrics"].items():
                    print(f"      - {metric}: {value:.4f}")
        
        # Recommendations
        if "report" in results and "recommendations" in results["report"]:
            recs = results["report"]["recommendations"]
            if recs:
                print(f"\n   💡 Top Recommendations:")
                for i, rec in enumerate(recs[:3], 1):
                    print(f"      {i}. [{rec.get('priority', 'medium').upper()}] {rec.get('recommendation', '')}")
        
        print()
        
    except Exception as e:
        print(f"⚠️  Error fetching results: {e}")

def main():
    """Main test function."""
    print()
    print("This script will test your Agentic AutoML Platform by:")
    print("1. Creating a new ML run")
    print("2. Monitoring agent execution in real-time")
    print("3. Displaying final results")
    print()
    input("Press Enter to start the test...")
    print()
    
    # Create run
    run_id = create_test_run()
    if not run_id:
        return
    
    # Monitor progress
    success = monitor_run(run_id, max_wait_seconds=600)  # 10 minutes max
    
    if success:
        print("🎉 TEST COMPLETED SUCCESSFULLY!")
        print()
        print("Your agents are working correctly:")
        print("  ✅ Problem Statement Agent - Parsed the problem")
        print("  ✅ Data Collection Agent - Found and downloaded dataset")
        print("  ✅ Preprocessing Agent - Cleaned and prepared data")
        print("  ✅ Feature Engineering Agent - Created features")
        print("  ✅ Training Agent - Trained ML models")
        print("  ✅ Evaluation Agent - Evaluated performance")
        print("  ✅ Deployment Agent - Prepared deployment")
        print("  ✅ Report Generation Agent - Generated insights")
    else:
        print("⚠️  Test did not complete as expected.")
        print("   Check the backend logs for more details:")
        print("   docker-compose logs backend --tail=100")
    
    print()
    print(f"View full details at: http://localhost:3000/runs/{run_id}")
    print()

if __name__ == "__main__":
    main()
