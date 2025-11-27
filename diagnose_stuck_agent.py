"""Diagnose why the platform is stuck at Problem Understanding Agent."""
import requests
import json

BASE_URL = "http://localhost:8000"

def diagnose_stuck_run(run_id):
    """Diagnose a stuck run."""
    print(f"🔍 Diagnosing Run: {run_id}")
    print("="*80)
    
    # Get run details
    try:
        response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}", timeout=10)
        if response.status_code == 200:
            run = response.json()
            print(f"\n📊 Run Status: {run.get('status')}")
            print(f"   Current Agent: {run.get('current_agent')}")
            print(f"   Task Type: {run.get('task_type')}")
            print(f"   Domain: {run.get('domain')}")
            print(f"   Problem Statement: {run.get('problem_statement')}")
            
            # Get agent logs
            print(f"\n📝 Agent Logs:")
            response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}/logs", timeout=10)
            if response.status_code == 200:
                logs = response.json()
                if logs:
                    for log in logs[-5:]:  # Last 5 logs
                        print(f"   [{log.get('agent_name')}] {log.get('status')}: {log.get('message', '')[:100]}")
                else:
                    print("   ⚠️  No logs found!")
            
            # Check if workflow is actually running
            print(f"\n🔧 Workflow State:")
            print(f"   Status: {run.get('status')}")
            print(f"   Started: {run.get('created_at')}")
            
            # Recommendations
            print(f"\n💡 Diagnosis:")
            if run.get('status') == 'running' and run.get('current_agent') == 'problem_statement':
                print("   ⚠️  Agent appears stuck at Problem Understanding")
                print("   Possible causes:")
                print("   1. LLM (Ollama) is not responding")
                print("   2. Agent execution loop has an error")
                print("   3. Workflow orchestrator is not triggering next agent")
                print("   4. Database connection issue")
                
        else:
            print(f"❌ Failed to get run details: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def check_ollama():
    """Check if Ollama is running."""
    print(f"\n🤖 Checking Ollama Status:")
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            print(f"   ✅ Ollama is running")
            print(f"   Available models: {[m['name'] for m in models]}")
        else:
            print(f"   ⚠️  Ollama responded with: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Ollama not accessible: {e}")

def check_backend():
    """Check if backend is running."""
    print(f"\n🔧 Checking Backend Status:")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print(f"   ✅ Backend is running")
        else:
            print(f"   ⚠️  Backend responded with: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Backend not accessible: {e}")

def main():
    """Main diagnostic function."""
    print("🔍 PLATFORM DIAGNOSTIC TOOL")
    print("="*80)
    
    # Check services
    check_backend()
    check_ollama()
    
    # Get the stuck run ID from user
    print(f"\n" + "="*80)
    run_id = input("Enter the stuck Run ID (from URL): ").strip()
    
    if run_id:
        diagnose_stuck_run(run_id)
    else:
        print("❌ No Run ID provided")
    
    print(f"\n" + "="*80)
    print("🔧 RECOMMENDED ACTIONS:")
    print("1. Check backend logs: docker-compose logs backend")
    print("2. Check Ollama logs: docker-compose logs ollama")
    print("3. Restart services: docker-compose restart")
    print("4. Check database: docker-compose logs postgres")

if __name__ == "__main__":
    main()
