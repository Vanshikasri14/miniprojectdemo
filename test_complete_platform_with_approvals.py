"""
Comprehensive test to verify all 8 agents work with approval workflow integration.
Tests both FULL_AUTO mode (no approvals) and the new approval infrastructure.
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from src.orchestrator.workflow import orchestrator
from src.orchestrator.state import create_initial_state
from src.models.schemas import ApprovalConfig


async def test_all_agents_full_auto():
    """Test all 8 agents in FULL_AUTO mode (no approvals)."""
    print("=" * 80)
    print("TEST 1: All 8 Agents in FULL_AUTO Mode (No Approvals)")
    print("=" * 80)
    
    # Create initial state
    initial_state = create_initial_state(
        user_id="test_user",
        mode="ps_provided",
        problem_statement="Predict customer churn based on usage patterns",
        domain="business",
        goal="classification",
        preferences={"training_budget_minutes": 5},
        user_dataset_uri=None
    )
    
    print(f"\n✓ Created initial state for run: {initial_state['run_id']}")
    print(f"  Problem: {initial_state['problem_statement']}")
    print(f"  Task Type: {initial_state['task_type']}")
    print(f"  Domain: {initial_state['domain']}")
    
    # Set FULL_AUTO mode (no approvals)
    orchestrator.set_approval_config(None)  # No approval config = FULL_AUTO
    
    print("\n" + "-" * 80)
    print("Executing workflow with all 8 agents...")
    print("-" * 80)
    
    try:
        # Execute workflow
        final_state = await orchestrator.execute(initial_state)
        
        print("\n" + "=" * 80)
        print("WORKFLOW EXECUTION COMPLETE")
        print("=" * 80)
        
        # Check final status
        print(f"\nFinal Status: {final_state['status']}")
        print(f"Current Agent: {final_state.get('current_agent', 'N/A')}")
        
        # Verify all agents executed
        agents_to_check = [
            "ProblemStatementAgent",
            "DataCollectionAgent",
            "PreprocessingAgent",
            "FeatureEngineeringAgent",
            "TrainingAgent",
            "EvaluationAgent",
            "DeploymentAgent",
            "ReportGenerationAgent"
        ]
        
        print("\n" + "-" * 80)
        print("Agent Execution Verification:")
        print("-" * 80)
        
        all_passed = True
        for agent in agents_to_check:
            # Check if agent data exists in state
            agent_key = agent.replace("Agent", "").lower()
            has_data = False
            
            # Check various state keys
            if "metadata" in final_state:
                if agent_key in str(final_state["metadata"]):
                    has_data = True
            
            # Check for specific outputs
            if agent == "DataCollectionAgent" and "dataset_uri" in final_state:
                has_data = True
            elif agent == "PreprocessingAgent" and "train_uri" in final_state:
                has_data = True
            elif agent == "TrainingAgent" and "model_uri" in final_state:
                has_data = True
            elif agent == "EvaluationAgent" and "test_metrics" in final_state:
                has_data = True
            elif agent == "DeploymentAgent" and "deployment" in final_state:
                has_data = True
            
            status = "✓ PASSED" if has_data else "✗ FAILED"
            if not has_data:
                all_passed = False
            
            print(f"  {agent:30s} {status}")
        
        print("\n" + "=" * 80)
        if all_passed:
            print("✓ TEST 1 PASSED: All 8 agents executed successfully")
        else:
            print("✗ TEST 1 FAILED: Some agents did not execute")
        print("=" * 80)
        
        return all_passed, final_state
        
    except Exception as e:
        print(f"\n✗ TEST 1 FAILED with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False, None


async def test_approval_infrastructure():
    """Test approval infrastructure without executing full workflow."""
    print("\n\n" + "=" * 80)
    print("TEST 2: Approval Infrastructure Verification")
    print("=" * 80)
    
    try:
        # Test 1: ApprovalManager import
        print("\n1. Testing ApprovalManager import...")
        from src.services.approval_manager import approval_manager
        print("   ✓ ApprovalManager imported successfully")
        
        # Test 2: ApprovalConfig
        print("\n2. Testing ApprovalConfig...")
        config = ApprovalConfig(
            automation_level="SEMI_AUTO",
            required_approvals=["DataCollectionAgent", "TrainingAgent"],
            timeout_seconds=300,
            auto_approve_on_timeout=False
        )
        print(f"   ✓ ApprovalConfig created: {config.automation_level}")
        
        # Test 3: Set approval config on orchestrator
        print("\n3. Testing orchestrator approval config...")
        orchestrator.set_approval_config(config)
        print("   ✓ Approval config set on orchestrator")
        
        # Test 4: Check _requires_approval method
        print("\n4. Testing _requires_approval logic...")
        requires_data = orchestrator._requires_approval("DataCollectionAgent")
        requires_prep = orchestrator._requires_approval("PreprocessingAgent")
        requires_train = orchestrator._requires_approval("TrainingAgent")
        
        print(f"   DataCollectionAgent requires approval: {requires_data} (expected: True)")
        print(f"   PreprocessingAgent requires approval: {requires_prep} (expected: False)")
        print(f"   TrainingAgent requires approval: {requires_train} (expected: True)")
        
        if requires_data and not requires_prep and requires_train:
            print("   ✓ Approval logic working correctly")
        else:
            print("   ✗ Approval logic not working as expected")
            return False
        
        # Test 5: Check agent approval methods
        print("\n5. Testing agent approval methods...")
        agents_with_methods = []
        
        for agent_name, agent in [
            ("DataCollectionAgent", orchestrator.data_agent),
            ("PreprocessingAgent", orchestrator.prep_agent),
            ("FeatureEngineeringAgent", orchestrator.fe_agent),
            ("TrainingAgent", orchestrator.train_agent),
            ("DeploymentAgent", orchestrator.deploy_agent)
        ]:
            has_prepare = hasattr(agent, 'prepare_approval_data')
            has_apply = hasattr(agent, 'apply_user_modifications')
            
            if has_prepare and has_apply:
                agents_with_methods.append(agent_name)
                print(f"   ✓ {agent_name}: Has approval methods")
            else:
                print(f"   ✗ {agent_name}: Missing approval methods")
        
        if len(agents_with_methods) == 5:
            print(f"   ✓ All 5 agents have approval methods")
        else:
            print(f"   ✗ Only {len(agents_with_methods)}/5 agents have approval methods")
            return False
        
        # Test 6: API routes
        print("\n6. Testing API routes...")
        try:
            from src.api.routes import approvals
            print("   ✓ Approval routes module imported")
            
            # Check router exists
            if hasattr(approvals, 'router'):
                print("   ✓ Approval router exists")
            else:
                print("   ✗ Approval router not found")
                return False
                
        except ImportError as e:
            print(f"   ✗ Failed to import approval routes: {e}")
            return False
        
        # Test 7: Database models
        print("\n7. Testing database models...")
        try:
            from src.models.database import ApprovalRequest, ApprovalDecision
            print("   ✓ ApprovalRequest model imported")
            print("   ✓ ApprovalDecision model imported")
        except ImportError as e:
            print(f"   ✗ Failed to import approval models: {e}")
            return False
        
        # Test 8: Schemas
        print("\n8. Testing Pydantic schemas...")
        try:
            from src.models.schemas import (
                ApprovalRequestResponse,
                ApprovalDecisionResponse,
                ApprovalHistoryResponse
            )
            print("   ✓ ApprovalRequestResponse schema imported")
            print("   ✓ ApprovalDecisionResponse schema imported")
            print("   ✓ ApprovalHistoryResponse schema imported")
        except ImportError as e:
            print(f"   ✗ Failed to import approval schemas: {e}")
            return False
        
        print("\n" + "=" * 80)
        print("✓ TEST 2 PASSED: Approval infrastructure is properly integrated")
        print("=" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n✗ TEST 2 FAILED with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def test_agent_approval_data():
    """Test that agents can generate approval data."""
    print("\n\n" + "=" * 80)
    print("TEST 3: Agent Approval Data Generation")
    print("=" * 80)
    
    try:
        # Create a mock state
        mock_state = {
            "run_id": "test-run-123",
            "task_type": "classification",
            "domain": "business",
            "metadata": {
                "n_samples": 1000,
                "n_features": 10,
                "training": {
                    "algorithms": ["GBM", "XGB", "RF"]
                },
                "evaluation": {
                    "metrics": {"accuracy": 0.85}
                }
            },
            "preferences": {
                "training_budget_minutes": 20,
                "primary_metric": "accuracy"
            }
        }
        
        print("\nTesting approval data generation for each agent...")
        
        # Test TrainingAgent
        print("\n1. TrainingAgent approval data...")
        try:
            approval_data = await orchestrator.train_agent.prepare_approval_data(mock_state)
            print(f"   ✓ Generated approval data")
            print(f"   - Type: {approval_data['type']}")
            print(f"   - Options: {len(approval_data['options'])} options")
            print(f"   - Algorithms: {len(approval_data['data']['selected_algorithms'])} algorithms")
        except Exception as e:
            print(f"   ✗ Failed: {e}")
            return False
        
        # Test DeploymentAgent
        print("\n2. DeploymentAgent approval data...")
        try:
            approval_data = await orchestrator.deploy_agent.prepare_approval_data(mock_state)
            print(f"   ✓ Generated approval data")
            print(f"   - Type: {approval_data['type']}")
            print(f"   - Options: {len(approval_data['options'])} options")
            print(f"   - Deployment options: {len(approval_data['data']['deployment_options'])} options")
        except Exception as e:
            print(f"   ✗ Failed: {e}")
            return False
        
        print("\n" + "=" * 80)
        print("✓ TEST 3 PASSED: Agents can generate approval data")
        print("=" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n✗ TEST 3 FAILED with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("AGENTIC AUTOML PLATFORM - COMPREHENSIVE TEST SUITE")
    print("Testing: All 8 Agents + Approval Workflow Integration")
    print("=" * 80)
    
    results = {}
    
    # Test 1: All agents in FULL_AUTO mode
    test1_passed, final_state = await test_all_agents_full_auto()
    results["Test 1: All 8 Agents (FULL_AUTO)"] = test1_passed
    
    # Test 2: Approval infrastructure
    test2_passed = await test_approval_infrastructure()
    results["Test 2: Approval Infrastructure"] = test2_passed
    
    # Test 3: Agent approval data generation
    test3_passed = await test_agent_approval_data()
    results["Test 3: Approval Data Generation"] = test3_passed
    
    # Final summary
    print("\n\n" + "=" * 80)
    print("FINAL TEST SUMMARY")
    print("=" * 80)
    
    for test_name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name:45s} {status}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 80)
    if all_passed:
        print("✓✓✓ ALL TESTS PASSED ✓✓✓")
        print("\nThe platform is working correctly:")
        print("  • All 8 agents execute successfully")
        print("  • Approval infrastructure is integrated")
        print("  • Agents can generate approval data")
        print("  • Ready for production use!")
    else:
        print("✗✗✗ SOME TESTS FAILED ✗✗✗")
        print("\nPlease review the failures above.")
    print("=" * 80)
    
    return all_passed


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
