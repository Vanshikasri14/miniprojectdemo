"""Test direct agent execution to see if they're working."""

import asyncio
import uuid
from datetime import datetime

from backend.src.services.llm import llm_service
from backend.src.agents.problem_statement import ProblemStatementAgent
from backend.src.orchestrator.state import create_initial_state


async def test_agent():
    """Test a single agent directly."""
    print("="*60)
    print("Testing Direct Agent Execution")
    print("="*60)
    
    # Create initial state
    state = create_initial_state(
        user_id="test_user",
        mode="ps_provided",
        problem_statement="Build a classification model to predict customer churn",
        domain="business",
        goal=None,
        preferences={},
        user_dataset_uri=None
    )
    
    print(f"\nInitial State:")
    print(f"  Run ID: {state['run_id']}")
    print(f"  Problem Statement: {state['problem_statement']}")
    print(f"  Mode: {state['mode']}")
    
    # Create agent
    agent = ProblemStatementAgent(llm_service)
    
    print(f"\nExecuting {agent.name}...")
    
    try:
        # Execute agent
        result_state = await agent.execute(state)
        
        print(f"\n✓ Agent executed successfully!")
        print(f"\nResult State:")
        print(f"  Status: {result_state.get('status')}")
        print(f"  Task Type: {result_state.get('task_type')}")
        print(f"  Domain: {result_state.get('domain')}")
        print(f"  Metadata keys: {list(result_state.get('metadata', {}).keys())}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Agent execution failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test_agent())
    exit(0 if success else 1)
