"""Fix stuck workflow by diagnosing and resolving common issues."""
import requests
import time
import sys

BASE_URL = "http://localhost:8000"
OLLAMA_URL = "http://localhost:11434"

def check_services():
    """Check if all required services are running."""
    print("🔍 Checking Services...")
    print("="*80)
    
    services_ok = True
    
    # Check Backend
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend API is running")
        else:
            print(f"⚠️  Backend responded with: {response.status_code}")
            services_ok = False
    except Exception as e:
        print(f"❌ Backend not accessible: {e}")
        services_ok = False
    
    # Check Ollama
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            model_names = [m['name'] for m in models]
            print(f"✅ Ollama is running with models: {model_names}")
            
            # Check if mistral is available
            if not any('mistral' in name for name in model_names):
                print("⚠️  WARNING: Mistral model not found!")
                print("   Run: ollama pull mistral")
                services_ok = False
        else:
            print(f"⚠️  Ollama responded with: {response.status_code}")
            services_ok = False
    except Exception as e:
        print(f"❌ Ollama not accessible: {e}")
        print("   Make sure Ollama is running: docker-compose up ollama")
        services_ok = False
    
    return services_ok

def diagnose_run(run_id):
    """Diagnose a specific run."""
    print(f"\n🔍 Diagnosing Run: {run_id}")
    print("="*80)
    
    try:
        # Get run details
        response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}", timeout=10)
        if response.status_code != 200:
            print(f"❌ Failed to get run details: {response.status_code}")
            return False
        
        run = response.json()
        print(f"\n📊 Run Status:")
        print(f"   Status: {run.get('status')}")
        print(f"   Current Agent: {run.get('current_agent')}")
        print(f"   Task Type: {run.get('task_type')}")
        print(f"   Domain: {run.get('domain')}")
        print(f"   Problem: {run.get('problem_statement', '')[:80]}...")
        
        # Get agent logs
        response = requests.get(f"{BASE_URL}/api/v1/runs/{run_id}/logs", timeout=10)
        if response.status_code == 200:
            logs = response.json()
            print(f"\n📝 Recent Agent Logs ({len(logs)} total):")
            if logs:
                for log in logs[-10:]:  # Last 10 logs
                    timestamp = log.get('created_at', '')[:19]
                    agent = log.get('agent_name', 'Unknown')
                    message = log.get('message', '')[:100]
                    print(f"   [{timestamp}] {agent}: {message}")
            else:
                print("   ⚠️  No logs found - workflow may not have started!")
                return False
        
        # Diagnosis
        print(f"\n💡 Diagnosis:")
        if run.get('status') == 'in_progress':
            if run.get('current_agent') == 'ProblemStatementAgent':
                print("   ⚠️  Stuck at Problem Understanding Agent")
                print("\n   Possible causes:")
                print("   1. Ollama LLM is not responding (check logs)")
                print("   2. Background task not executing")
                print("   3. Agent execution error (check backend logs)")
                print("   4. LangGraph workflow not progressing")
                return False
            else:
                print(f"   ✅ Workflow is progressing (currently at {run.get('current_agent')})")
                return True
        elif run.get('status') == 'completed':
            print("   ✅ Workflow completed successfully")
            return True
        elif run.get('status') == 'failed':
            print("   ❌ Workflow failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error diagnosing run: {e}")
        return False

def test_ollama_directly():
    """Test Ollama LLM directly."""
    print(f"\n🤖 Testing Ollama LLM...")
    print("="*80)
    
    try:
        # Test generation
        payload = {
            "model": "mistral",
            "prompt": "Say 'Hello, I am working!' in one sentence.",
            "stream": False
        }
        
        print("   Sending test prompt to Ollama...")
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('response', '')
            print(f"   ✅ Ollama responded: {response_text[:100]}")
            return True
        else:
            print(f"   ❌ Ollama error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Ollama test failed: {e}")
        return False

def create_test_run():
    """Create a test run to verify workflow."""
    print(f"\n🧪 Creating Test Run...")
    print("="*80)
    
    try:
        payload = {
            "user_id": "diagnostic_test",
            "problem_statement": "Predict customer churn for a telecom company",
            "mode": "ps_provided"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/v1/runs",
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            run = response.json()
            run_id = run['run_id']
            print(f"   ✅ Test run created: {run_id}")
            
            # Wait a bit for workflow to start
            print("   ⏳ Waiting 5 seconds for workflow to start...")
            time.sleep(5)
            
            # Check if it's progressing
            return diagnose_run(run_id)
        else:
            print(f"   ❌ Failed to create test run: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Test run failed: {e}")
        return False

def main():
    """Main diagnostic and fix routine."""
    print("🔧 WORKFLOW DIAGNOSTIC AND FIX TOOL")
    print("="*80)
    
    # Step 1: Check services
    if not check_services():
        print("\n❌ CRITICAL: Required services are not running!")
        print("\n🔧 ACTIONS NEEDED:")
        print("1. Start services: docker-compose up -d")
        print("2. Check Ollama: docker-compose logs ollama")
        print("3. Pull Mistral model: docker exec -it automl-ollama ollama pull mistral")
        sys.exit(1)
    
    # Step 2: Test Ollama directly
    if not test_ollama_directly():
        print("\n❌ CRITICAL: Ollama LLM is not working!")
        print("\n🔧 ACTIONS NEEDED:")
        print("1. Restart Ollama: docker-compose restart ollama")
        print("2. Check logs: docker-compose logs ollama")
        print("3. Pull model: docker exec -it automl-ollama ollama pull mistral")
        sys.exit(1)
    
    # Step 3: Check if user has a stuck run
    print("\n" + "="*80)
    run_id = input("Enter stuck Run ID (or press Enter to create test run): ").strip()
    
    if run_id:
        # Diagnose existing run
        if not diagnose_run(run_id):
            print("\n🔧 RECOMMENDED ACTIONS:")
            print("1. Check backend logs: docker-compose logs backend")
            print("2. Check for errors in workflow execution")
            print("3. Restart backend: docker-compose restart backend")
            print("4. Create a new run to test")
    else:
        # Create test run
        if create_test_run():
            print("\n✅ SUCCESS: Workflow is working correctly!")
        else:
            print("\n❌ ISSUE DETECTED: Workflow is not progressing")
            print("\n🔧 RECOMMENDED ACTIONS:")
            print("1. Check backend logs: docker-compose logs backend --tail=100")
            print("2. Check for Python errors in workflow execution")
            print("3. Verify LangGraph is installed: docker exec automl-backend pip list | grep langgraph")
            print("4. Restart all services: docker-compose restart")
    
    print("\n" + "="*80)
    print("📋 ADDITIONAL DEBUGGING:")
    print("- Backend logs: docker-compose logs backend -f")
    print("- Ollama logs: docker-compose logs ollama -f")
    print("- Database logs: docker-compose logs postgres -f")
    print("- Check all containers: docker-compose ps")

if __name__ == "__main__":
    main()
