"""Quick fix for stuck runs - manually progress the workflow."""
import requests
import sys

BASE_URL = "http://localhost:8000"

def get_run_status(run_id):
    """Get current run status."""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}", timeout=10)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"Error getting run status: {e}")
        return None

def check_logs(run_id):
    """Check if there are any logs."""
    try:
        response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}/logs", timeout=10)
        if response.status_code == 200:
            logs = response.json()
            return logs
        return []
    except Exception as e:
        print(f"Error getting logs: {e}")
        return []

def main():
    """Main fix routine."""
    print("🔧 QUICK FIX FOR STUCK RUN")
    print("="*80)
    
    if len(sys.argv) < 2:
        run_id = input("Enter the stuck Run ID: ").strip()
    else:
        run_id = sys.argv[1]
    
    if not run_id:
        print("❌ No Run ID provided")
        sys.exit(1)
    
    print(f"\n🔍 Checking Run: {run_id}")
    
    # Get run status
    run = get_run_status(run_id)
    if not run:
        print("❌ Could not fetch run details")
        sys.exit(1)
    
    print(f"\n📊 Current Status:")
    print(f"   Status: {run.get('status')}")
    print(f"   Current Agent: {run.get('current_agent')}")
    print(f"   Task Type: {run.get('task_type')}")
    print(f"   Domain: {run.get('domain')}")
    
    # Check logs
    logs = check_logs(run_id)
    print(f"\n📝 Logs: {len(logs)} entries")
    if logs:
        print("   Last 5 logs:")
        for log in logs[-5:]:
            print(f"   - [{log.get('agent_name')}] {log.get('message', '')[:80]}")
    else:
        print("   ⚠️  No logs found!")
    
    # Diagnosis
    print(f"\n💡 Diagnosis:")
    
    if run.get('status') == 'in_progress' and run.get('current_agent') == 'ProblemStatementAgent':
        if not logs:
            print("   ❌ ISSUE: Workflow never started (no logs)")
            print("\n   LIKELY CAUSES:")
            print("   1. Background task failed to execute")
            print("   2. Ollama is not responding")
            print("   3. Python error in workflow execution")
            
            print("\n   🔧 FIXES TO TRY:")
            print("   1. Check backend logs:")
            print("      docker-compose logs backend --tail=50")
            print("\n   2. Check if Ollama is running:")
            print("      curl http://localhost:11434/api/tags")
            print("\n   3. Restart backend:")
            print("      docker-compose restart backend")
            print("\n   4. Create a new run (this one may be stuck permanently)")
            
        elif len(logs) > 0 and logs[-1].get('agent_name') == 'ProblemStatementAgent':
            print("   ⚠️  ISSUE: Agent started but didn't complete")
            print("\n   LIKELY CAUSES:")
            print("   1. Ollama LLM is slow or hanging")
            print("   2. Agent execution error")
            print("   3. Workflow not progressing to next agent")
            
            print("\n   🔧 FIXES TO TRY:")
            print("   1. Wait a bit longer (Ollama can be slow on first run)")
            print("   2. Check Ollama logs:")
            print("      docker-compose logs ollama --tail=50")
            print("\n   3. Test Ollama directly:")
            print("      curl http://localhost:11434/api/generate -d '{\"model\":\"mistral\",\"prompt\":\"test\",\"stream\":false}'")
            print("\n   4. Check backend logs for errors:")
            print("      docker-compose logs backend --tail=50 | grep -i error")
    
    elif run.get('status') == 'completed':
        print("   ✅ Run completed successfully!")
    
    elif run.get('status') == 'failed':
        print("   ❌ Run failed")
        if logs:
            error_logs = [l for l in logs if l.get('log_level') == 'ERROR']
            if error_logs:
                print("\n   Error logs:")
                for log in error_logs[-3:]:
                    print(f"   - {log.get('message')}")
    
    else:
        print(f"   ℹ️  Run is progressing (current agent: {run.get('current_agent')})")
    
    print("\n" + "="*80)
    print("📋 GENERAL DEBUGGING COMMANDS:")
    print("- View all logs: docker-compose logs -f")
    print("- Restart all: docker-compose restart")
    print("- Check containers: docker-compose ps")
    print("- Create new test run: python fix_stuck_workflow.py")

if __name__ == "__main__":
    main()
