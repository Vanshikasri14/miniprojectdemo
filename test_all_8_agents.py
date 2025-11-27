"""Test script to verify all 8 agents are executing properly."""

import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from src.orchestrator.workflow import orchestrator
from src.orchestrator.state import WorkflowState


async def test_all_agents():
    """Test that all 8 agents execute in sequence."""
    print("=" * 80)
    print("TESTING ALL 8 AGENTS EXECUTION")
    print("=" * 80)
    
    # Create initial state
    initial_state: WorkflowState = {
        "run_id": "test_run_all_agents",
        "mode": "ps_provided",
        "problem_statement": "Build a classification model to predict customer churn in a telecom company",
        "status": "in_progress",
        "current_agent": None,
        "metadata": {},
        "error": None,
    }
    
    print(f"\n📋 Initial State:")
    print(f"   Run ID: {initial_state['run_id']}")
    print(f"   Mode: {initial_state['mode']}")
    print(f"   Problem Statement: {initial_state['problem_statement']}")
    
    # Track which agents execute
    agents_executed = []
    
    # Execute workflow
    print(f"\n🚀 Starting workflow execution...\n")
    
    try:
        final_state = await orchestrator.execute(initial_state)
        
        print(f"\n" + "=" * 80)
        print("WORKFLOW EXECUTION COMPLETE")
        print("=" * 80)
        
        print(f"\n📊 Final State:")
        print(f"   Status: {final_state.get('status')}")
        print(f"   Current Agent: {final_state.get('current_agent')}")
        print(f"   Task Type: {final_state.get('task_type')}")
        print(f"   Domain: {final_state.get('domain')}")
        
        if final_state.get('error'):
            print(f"   ❌ Error: {final_state['error']}")
        
        # Check metadata for agent execution traces
        metadata = final_state.get('metadata', {})
        print(f"\n📦 Metadata Keys: {list(metadata.keys())}")
        
        # List expected agents
        expected_agents = [
            "ProblemStatementAgent",
            "DataCollectionAgent", 
            "PreprocessingAgent",
            "FeatureEngineeringAgent",
            "TrainingAgent",
            "EvaluationAgent",
            "DeploymentAgent",
            "ReportGenerationAgent"
        ]
        
        print(f"\n🔍 Agent Execution Analysis:")
        print(f"   Expected: {len(expected_agents)} agents")
        
        # Check which agents left traces in metadata
        for agent in expected_agents:
            agent_key = agent.replace("Agent", "").lower()
            has_data = any(agent_key in str(k).lower() for k in metadata.keys())
            status = "✅ EXECUTED" if has_data else "❌ NOT FOUND"
            print(f"   {agent}: {status}")
        
        return final_state
        
    except Exception as e:
        print(f"\n❌ Workflow execution failed: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    result = asyncio.run(test_all_agents())
    
    if result:
        print(f"\n✅ Test completed")
        sys.exit(0)
    else:
        print(f"\n❌ Test failed")
        sys.exit(1)
