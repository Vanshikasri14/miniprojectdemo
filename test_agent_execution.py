"""Test script to verify agent execution works."""

import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from src.orchestrator.state import create_initial_state
from src.orchestrator.workflow import orchestrator


async def test_workflow():
    """Test workflow execution."""
    print("Creating initial state...")
    initial_state = create_initial_state(
        user_id="test-user",
        mode="auto",
        problem_statement="Predict house prices based on features like number of rooms, area, and location",
        domain="real-estate",
        goal="regression",
        preferences={"auto_select_dataset": True, "training_budget_minutes": 1}
    )
    
    print(f"Run ID: {initial_state['run_id']}")
    print(f"Problem: {initial_state['problem_statement']}")
    print("\nStarting workflow execution...")
    
    try:
        final_state = await orchestrator.execute_with_retry(initial_state)
        print(f"\n✅ Workflow completed!")
        print(f"Status: {final_state.get('status')}")
        print(f"Current agent: {final_state.get('current_agent')}")
        return final_state
    except Exception as e:
        print(f"\n❌ Workflow failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    print("=" * 60)
    print("Testing Agent Execution")
    print("=" * 60)
    result = asyncio.run(test_workflow())
    if result:
        print("\n✅ Test passed!")
    else:
        print("\n❌ Test failed!")
