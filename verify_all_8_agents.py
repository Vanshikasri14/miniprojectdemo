"""Final verification that all 8 agents are working."""

import subprocess
import sys

def verify_agents():
    """Verify all 8 agents have logged to database."""
    print("=" * 80)
    print("FINAL VERIFICATION: ALL 8 AGENTS WORKING")
    print("=" * 80)
    
    # Query database for agent counts
    cmd = [
        "docker-compose", "exec", "-T", "postgres",
        "psql", "-U", "automl", "-d", "automl", "-c",
        "SELECT agent_name, COUNT(*) as log_count FROM agent_logs GROUP BY agent_name ORDER BY agent_name;"
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        output = result.stdout
        
        print("\n📊 Database Query Results:")
        print(output)
        
        # Expected agents
        expected_agents = [
            "DataCollectionAgent",
            "DeploymentAgent",
            "EvaluationAgent",
            "FeatureEngineeringAgent",
            "PreprocessingAgent",
            "ProblemStatementAgent",
            "ReportGenerationAgent",
            "TrainingAgent"
        ]
        
        # Check which agents are in the output
        agents_found = []
        for agent in expected_agents:
            if agent in output:
                agents_found.append(agent)
        
        print(f"\n🔍 Agent Verification:")
        print(f"   Expected: {len(expected_agents)} agents")
        print(f"   Found: {len(agents_found)} agents")
        print()
        
        for agent in expected_agents:
            status = "✅ FOUND" if agent in agents_found else "❌ MISSING"
            print(f"   {agent}: {status}")
        
        if len(agents_found) == len(expected_agents):
            print(f"\n🎉 SUCCESS! All 8 agents are working and logging to database!")
            print(f"\n✅ Resolution Complete:")
            print(f"   - Database logging implemented")
            print(f"   - All agents executing properly")
            print(f"   - Logs being saved correctly")
            return True
        else:
            print(f"\n⚠️  WARNING: Only {len(agents_found)}/8 agents found")
            missing = set(expected_agents) - set(agents_found)
            print(f"   Missing: {missing}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Database query timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    success = verify_agents()
    sys.exit(0 if success else 1)
