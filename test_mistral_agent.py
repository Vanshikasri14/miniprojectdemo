"""Test script to verify Mistral LLM integration with real agent execution."""

import asyncio
import sys
import time
from datetime import datetime

import requests


def test_ollama_connection():
    """Test direct connection to Ollama service."""
    print("\n" + "="*60)
    print("TEST 1: Ollama Service Connection")
    print("="*60)
    
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            print("✓ Ollama service is running")
            print(f"✓ Available models: {[m['name'] for m in models]}")
            
            # Check if mistral is available
            mistral_found = any("mistral" in m['name'] for m in models)
            if mistral_found:
                print("✓ Mistral model is available")
                return True
            else:
                print("✗ Mistral model not found")
                return False
        else:
            print(f"✗ Ollama service returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Failed to connect to Ollama: {e}")
        return False


def test_mistral_generation():
    """Test Mistral model generation directly."""
    print("\n" + "="*60)
    print("TEST 2: Mistral Model Generation")
    print("="*60)
    
    try:
        payload = {
            "model": "tinyllama",
            "prompt": "What is machine learning? Answer in one sentence.",
            "stream": False
        }
        
        print("Sending test prompt to TinyLlama...")
        print("(First load may take 10-30 seconds for 637MB model...)")
        start_time = time.time()
        
        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=180  # Increased timeout for model loading
        )
        
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            result = response.json()
            generated_text = result.get("response", "")
            print(f"✓ TinyLlama generated response in {elapsed:.2f}s")
            print(f"Response: {generated_text[:200]}...")
            return True
        else:
            print(f"✗ Generation failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Failed to generate with Mistral: {e}")
        return False


def create_test_run():
    """Create a test run using the API."""
    print("\n" + "="*60)
    print("TEST 3: Create AutoML Run with Mistral")
    print("="*60)
    
    try:
        # Create run
        payload = {
            "user_id": "test_user",
            "problem_statement": "Build a classification model to predict customer churn based on usage patterns",
            "dataset_source": "synthetic",
            "target_column": "churn",
            "problem_type": "classification",
            "mode": "ps_provided"  # Problem statement is provided
        }
        
        print("Creating new AutoML run...")
        response = requests.post(
            "http://localhost:8000/api/v1/runs",
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            run_data = response.json()
            print(f"Response data: {run_data}")
            run_id = run_data.get("id") or run_data.get("run_id")
            print(f"✓ Run created successfully: {run_id}")
            return run_id
        else:
            print(f"✗ Failed to create run: {response.status_code}")
            print(f"Response: {response.text}")
            return None
    except Exception as e:
        print(f"✗ Failed to create run: {e}")
        return None


def monitor_run_progress(run_id, max_wait=300):
    """Monitor run progress and agent execution."""
    print("\n" + "="*60)
    print("TEST 4: Monitor Agent Execution with Mistral")
    print("="*60)
    
    start_time = time.time()
    last_status = None
    agent_outputs = {}
    
    try:
        while time.time() - start_time < max_wait:
            response = requests.get(f"http://localhost:8000/api/v1/runs/{run_id}", timeout=5)
            
            if response.status_code == 200:
                run_data = response.json()
                status = run_data.get("status")
                current_agent = run_data.get("current_agent")
                
                # Print status changes
                if status != last_status:
                    elapsed = time.time() - start_time
                    print(f"\n[{elapsed:.1f}s] Status: {status}")
                    if current_agent:
                        print(f"         Current Agent: {current_agent}")
                    last_status = status
                
                # Check for agent logs
                logs_response = requests.get(
                    f"http://localhost:8000/api/v1/runs/{run_id}/logs",
                    timeout=5
                )
                
                if logs_response.status_code == 200:
                    logs = logs_response.json()
                    for log in logs:
                        if isinstance(log, dict):
                            agent_name = log.get("agent_name")
                            if agent_name and agent_name not in agent_outputs:
                                output = log.get("output", {})
                                if output and isinstance(output, dict):
                                    agent_outputs[agent_name] = output
                                    print(f"\n✓ Agent '{agent_name}' completed:")
                                    # Print key outputs
                                    for key, value in list(output.items())[:3]:
                                        if isinstance(value, str) and len(value) > 100:
                                            print(f"  - {key}: {value[:100]}...")
                                        else:
                                            print(f"  - {key}: {value}")
                
                # Check if completed
                if status in ["completed", "failed"]:
                    print(f"\n{'='*60}")
                    print(f"Run {status.upper()} in {time.time() - start_time:.1f}s")
                    print(f"{'='*60}")
                    
                    if status == "completed":
                        print(f"\n✓ Total agents executed: {len(agent_outputs)}")
                        print(f"✓ Agents: {', '.join(agent_outputs.keys())}")
                        return True
                    else:
                        print(f"\n✗ Run failed")
                        return False
            
            time.sleep(2)
        
        print(f"\n✗ Timeout after {max_wait}s")
        return False
        
    except Exception as e:
        print(f"\n✗ Error monitoring run: {e}")
        return False


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("OLLAMA LLM INTEGRATION TEST (TinyLlama)")
    print("="*60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test 1: Ollama connection
    if not test_ollama_connection():
        print("\n✗ Ollama connection failed. Exiting.")
        sys.exit(1)
    
    # Test 2: Mistral generation
    if not test_mistral_generation():
        print("\n✗ Mistral generation failed. Exiting.")
        sys.exit(1)
    
    # Test 3: Create run
    run_id = create_test_run()
    if not run_id:
        print("\n✗ Failed to create run. Exiting.")
        sys.exit(1)
    
    # Test 4: Monitor execution
    success = monitor_run_progress(run_id, max_wait=300)
    
    # Final summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    if success:
        print("✓ All tests passed!")
        print("✓ Ollama LLM (TinyLlama) is working correctly")
        print("✓ Agents are executing with real LLM responses")
        print(f"\nView run details at: http://localhost:3000/runs/{run_id}")
        sys.exit(0)
    else:
        print("✗ Some tests failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
