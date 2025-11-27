"""
Comprehensive test script to verify all 8 agents are working correctly.
Tests different problem statements and shows progress through the workflow.
"""

import asyncio
import time
from datetime import datetime
import requests
import json
from typing import Dict, List

# API Configuration
BASE_URL = "http://localhost:8000/api/v1"

# Test problem statements covering different domains and task types
TEST_PROBLEMS = [
    {
        "name": "Credit Card Fraud Detection",
        "user_id": "test-fraud-detection",
        "problem_statement": "Detect fraudulent credit card transactions based on transaction amount, location, time, merchant category, and user behavior patterns",
        "expected_task": "classification",
        "expected_domain": "finance"
    },
    {
        "name": "House Price Prediction",
        "user_id": "test-house-prices",
        "problem_statement": "Predict house prices based on square footage, number of bedrooms, bathrooms, location, year built, and neighborhood amenities",
        "expected_task": "regression",
        "expected_domain": "real estate"
    },
    {
        "name": "Customer Churn Prediction",
        "user_id": "test-churn",
        "problem_statement": "Predict customer churn for a telecom company based on usage patterns, demographics, service history, and customer support interactions",
        "expected_task": "classification",
        "expected_domain": "telecom"
    },
    {
        "name": "Medical Diagnosis",
        "user_id": "test-medical",
        "problem_statement": "Classify disease diagnosis based on patient symptoms, medical history, lab test results, and vital signs",
        "expected_task": "classification",
        "expected_domain": "healthcare"
    },
    {
        "name": "Sales Forecasting",
        "user_id": "test-sales",
        "problem_statement": "Forecast monthly sales revenue based on historical sales data, marketing spend, seasonality, and economic indicators",
        "expected_task": "regression",
        "expected_domain": "business"
    }
]

# Agent sequence for progress tracking
AGENT_SEQUENCE = [
    "ProblemStatementAgent",
    "DataCollectionAgent",
    "PreprocessingAgent",
    "FeatureEngineeringAgent",
    "TrainingAgent",
    "EvaluationAgent",
    "DeploymentAgent",
    "ReportGenerationAgent"
]


class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text: str):
    """Print a formatted header."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}\n")


def print_section(text: str):
    """Print a formatted section."""
    print(f"\n{Colors.CYAN}{Colors.BOLD}{text}{Colors.ENDC}")
    print(f"{Colors.CYAN}{'-'*len(text)}{Colors.ENDC}")


def print_success(text: str):
    """Print success message."""
    print(f"{Colors.GREEN}✓ {text}{Colors.ENDC}")


def print_error(text: str):
    """Print error message."""
    print(f"{Colors.RED}✗ {text}{Colors.ENDC}")


def print_info(text: str):
    """Print info message."""
    print(f"{Colors.BLUE}ℹ {text}{Colors.ENDC}")


def print_warning(text: str):
    """Print warning message."""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.ENDC}")


def create_run(problem: Dict) -> str:
    """Create a new ML run."""
    try:
        response = requests.post(
            f"{BASE_URL}/runs",
            json={
                "user_id": problem["user_id"],
                "mode": "ps_provided",
                "problem_statement": problem["problem_statement"],
                "preferences": {
                    "auto_select_dataset": True,
                    "training_budget_minutes": 5
                }
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        return data["run_id"]
    except Exception as e:
        print_error(f"Failed to create run: {str(e)}")
        return None


def get_run_status(run_id: str) -> Dict:
    """Get the current status of a run."""
    try:
        response = requests.get(f"{BASE_URL}/runs/{run_id}/status", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}


def get_run_logs(run_id: str, limit: int = 50) -> List[Dict]:
    """Get logs for a run."""
    try:
        response = requests.get(f"{BASE_URL}/runs/{run_id}/logs?limit={limit}", timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get("logs", [])
    except Exception as e:
        return []


def get_run_results(run_id: str) -> Dict:
    """Get final results for a completed run."""
    try:
        response = requests.get(f"{BASE_URL}/runs/{run_id}/results", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}


def print_progress_bar(current: int, total: int, width: int = 50):
    """Print a progress bar."""
    filled = int(width * current / total)
    bar = '█' * filled + '░' * (width - filled)
    percent = 100 * current / total
    print(f"  [{bar}] {percent:.1f}% ({current}/{total} agents)")


def print_agent_status(agent_name: str, status: str):
    """Print agent status with color coding."""
    if status == "completed":
        print(f"  {Colors.GREEN}✓{Colors.ENDC} {agent_name:<30} {Colors.GREEN}COMPLETED{Colors.ENDC}")
    elif status == "in_progress":
        print(f"  {Colors.YELLOW}⟳{Colors.ENDC} {agent_name:<30} {Colors.YELLOW}IN PROGRESS{Colors.ENDC}")
    elif status == "pending":
        print(f"  {Colors.BLUE}○{Colors.ENDC} {agent_name:<30} {Colors.BLUE}PENDING{Colors.ENDC}")
    elif status == "failed":
        print(f"  {Colors.RED}✗{Colors.ENDC} {agent_name:<30} {Colors.RED}FAILED{Colors.ENDC}")


def monitor_run_progress(run_id: str, problem_name: str, max_wait: int = 60):
    """Monitor a run's progress through all agents."""
    print_section(f"Monitoring: {problem_name}")
    print_info(f"Run ID: {run_id}")
    
    start_time = time.time()
    last_status = None
    completed_agents = set()
    
    while time.time() - start_time < max_wait:
        status = get_run_status(run_id)
        
        if "error" in status:
            print_error(f"Error getting status: {status['error']}")
            break
        
        current_status = status.get("status")
        current_agent = status.get("current_agent")
        completed = status.get("completed_agents", [])
        progress = status.get("progress_percentage", 0)
        
        # Check if status changed
        if current_status != last_status or set(completed) != completed_agents:
            print(f"\n  Status: {Colors.BOLD}{current_status.upper()}{Colors.ENDC}")
            print(f"  Current Agent: {Colors.CYAN}{current_agent or 'None'}{Colors.ENDC}")
            print_progress_bar(len(completed), len(AGENT_SEQUENCE))
            
            # Show agent status
            for agent in AGENT_SEQUENCE:
                if agent in completed:
                    print_agent_status(agent, "completed")
                elif agent == current_agent:
                    print_agent_status(agent, "in_progress")
                else:
                    print_agent_status(agent, "pending")
            
            last_status = current_status
            completed_agents = set(completed)
        
        # Check if completed or failed
        if current_status in ["completed", "failed"]:
            elapsed = time.time() - start_time
            print(f"\n  {Colors.BOLD}Duration:{Colors.ENDC} {elapsed:.2f} seconds")
            
            if current_status == "completed":
                print_success(f"Run completed successfully!")
                return True
            else:
                print_error(f"Run failed!")
                return False
        
        # Wait before next check
        time.sleep(2)
    
    print_warning(f"Timeout after {max_wait} seconds")
    return False


def display_run_results(run_id: str, problem_name: str):
    """Display final results for a completed run."""
    print_section(f"Results: {problem_name}")
    
    results = get_run_results(run_id)
    
    if "error" in results:
        print_error(f"Could not retrieve results: {results['error']}")
        return
    
    # Display model information
    model = results.get("model")
    if model:
        print(f"\n  {Colors.BOLD}Model Information:{Colors.ENDC}")
        print(f"    Name: {model.get('name', 'N/A')}")
        print(f"    Algorithm: {model.get('algorithm', 'N/A')}")
        
        metrics = model.get("metrics", {})
        if metrics:
            print(f"\n  {Colors.BOLD}Performance Metrics:{Colors.ENDC}")
            for key, value in metrics.items():
                if isinstance(value, (int, float)):
                    print(f"    {key}: {value:.4f}")
                else:
                    print(f"    {key}: {value}")
    
    # Display artifacts
    artifacts = results.get("artifacts", [])
    if artifacts:
        print(f"\n  {Colors.BOLD}Generated Artifacts:{Colors.ENDC}")
        for artifact in artifacts:
            print(f"    • {artifact.get('name', 'Unknown')} ({artifact.get('type', 'unknown')})")
    
    # Display report summary
    report = results.get("report", {})
    if report:
        print(f"\n  {Colors.BOLD}Report Summary:{Colors.ENDC}")
        for key, value in list(report.items())[:5]:  # Show first 5 items
            print(f"    {key}: {value}")


def display_recent_logs(run_id: str, problem_name: str, limit: int = 10):
    """Display recent logs for a run."""
    print_section(f"Recent Logs: {problem_name}")
    
    logs = get_run_logs(run_id, limit)
    
    if not logs:
        print_info("No logs available")
        return
    
    for log in logs[-limit:]:  # Show last N logs
        timestamp = log.get("timestamp", "")
        agent = log.get("agent_name", "Unknown")
        level = log.get("level", "INFO")
        message = log.get("message", "")
        
        # Color code by level
        if level == "ERROR":
            color = Colors.RED
        elif level == "WARNING":
            color = Colors.YELLOW
        elif level == "INFO":
            color = Colors.GREEN
        else:
            color = Colors.ENDC
        
        print(f"  {color}[{level}]{Colors.ENDC} {agent:<25} {message[:80]}")


def test_single_problem(problem: Dict, show_logs: bool = True, show_results: bool = True):
    """Test a single problem statement."""
    print_header(f"Testing: {problem['name']}")
    
    print_info(f"Problem Statement: {problem['problem_statement'][:100]}...")
    print_info(f"Expected Task Type: {problem['expected_task']}")
    print_info(f"Expected Domain: {problem['expected_domain']}")
    
    # Create run
    print_section("Creating Run")
    run_id = create_run(problem)
    
    if not run_id:
        print_error("Failed to create run")
        return False
    
    print_success(f"Run created: {run_id}")
    
    # Monitor progress
    success = monitor_run_progress(run_id, problem['name'], max_wait=120)
    
    if not success:
        return False
    
    # Show logs
    if show_logs:
        time.sleep(1)  # Wait for logs to be written
        display_recent_logs(run_id, problem['name'], limit=15)
    
    # Show results
    if show_results:
        time.sleep(1)  # Wait for results to be finalized
        display_run_results(run_id, problem['name'])
    
    return True


def test_all_problems():
    """Test all problem statements."""
    print_header("Comprehensive Agent Testing")
    print_info(f"Testing {len(TEST_PROBLEMS)} different problem statements")
    print_info(f"Each run will go through all {len(AGENT_SEQUENCE)} agents")
    print_info("This will take several minutes...")
    
    results = []
    
    for i, problem in enumerate(TEST_PROBLEMS, 1):
        print(f"\n{Colors.BOLD}Test {i}/{len(TEST_PROBLEMS)}{Colors.ENDC}")
        success = test_single_problem(problem, show_logs=True, show_results=True)
        results.append({
            "name": problem["name"],
            "success": success
        })
        
        # Wait between tests
        if i < len(TEST_PROBLEMS):
            print_info("Waiting 5 seconds before next test...")
            time.sleep(5)
    
    # Summary
    print_header("Test Summary")
    
    successful = sum(1 for r in results if r["success"])
    failed = len(results) - successful
    
    print(f"\n  {Colors.BOLD}Total Tests:{Colors.ENDC} {len(results)}")
    print(f"  {Colors.GREEN}Successful:{Colors.ENDC} {successful}")
    print(f"  {Colors.RED}Failed:{Colors.ENDC} {failed}")
    print(f"  {Colors.CYAN}Success Rate:{Colors.ENDC} {100*successful/len(results):.1f}%")
    
    print("\n  {Colors.BOLD}Individual Results:{Colors.ENDC}")
    for result in results:
        if result["success"]:
            print_success(result["name"])
        else:
            print_error(result["name"])
    
    return successful == len(results)


def test_quick_demo():
    """Quick demo with just 2 problems."""
    print_header("Quick Agent Demo")
    print_info("Testing 2 problem statements to demonstrate agent workflow")
    
    quick_tests = TEST_PROBLEMS[:2]  # Just first 2
    
    for i, problem in enumerate(quick_tests, 1):
        print(f"\n{Colors.BOLD}Demo {i}/{len(quick_tests)}{Colors.ENDC}")
        test_single_problem(problem, show_logs=True, show_results=True)
        
        if i < len(quick_tests):
            print_info("Waiting 3 seconds before next demo...")
            time.sleep(3)


if __name__ == "__main__":
    import sys
    
    print_header("Agentic AutoML Platform - Agent Testing")
    print_info("This script tests all 8 agents with different problem statements")
    print_info("Backend must be running at http://localhost:8000")
    
    # Check if backend is accessible
    try:
        response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/health", timeout=5)
        if response.status_code == 200:
            print_success("Backend is accessible")
        else:
            print_error("Backend returned non-200 status")
            sys.exit(1)
    except Exception as e:
        print_error(f"Cannot connect to backend: {str(e)}")
        print_info("Make sure the backend is running: docker-compose up -d")
        sys.exit(1)
    
    # Choose test mode
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        test_quick_demo()
    elif len(sys.argv) > 1 and sys.argv[1] == "--single":
        # Test just one problem
        test_single_problem(TEST_PROBLEMS[0], show_logs=True, show_results=True)
    else:
        # Full test suite
        success = test_all_problems()
        sys.exit(0 if success else 1)
