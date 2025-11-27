"""Verify that the full platform is running correctly."""

import requests
import subprocess
import sys

def check_service(name, url, expected_status=200):
    """Check if a service is responding."""
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == expected_status:
            print(f"✅ {name}: Running (Status {response.status_code})")
            return True
        else:
            print(f"⚠️  {name}: Unexpected status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ {name}: Not accessible at {url}")
        return False
    except Exception as e:
        print(f"❌ {name}: Error - {e}")
        return False

def check_docker_services():
    """Check Docker services status."""
    try:
        result = subprocess.run(
            ["docker-compose", "ps", "--format", "json"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("✅ Docker Compose: Running")
            return True
        else:
            print("❌ Docker Compose: Not running")
            return False
    except Exception as e:
        print(f"❌ Docker Compose: Error - {e}")
        return False

def main():
    """Main verification function."""
    print("=" * 80)
    print("🚀 AGENTIC AUTOML PLATFORM - VERIFICATION")
    print("=" * 80)
    
    print("\n📦 Checking Docker Services...")
    docker_ok = check_docker_services()
    
    print("\n🌐 Checking Web Services...")
    services = {
        "Frontend": "http://localhost:3000",
        "Backend API": "http://localhost:8000/health",
        "API Docs": "http://localhost:8000/docs",
        "MinIO": "http://localhost:9000/minio/health/live",
        "Prometheus": "http://localhost:9090/-/healthy",
        "Grafana": "http://localhost:3001/api/health",
    }
    
    results = {}
    for name, url in services.items():
        results[name] = check_service(name, url)
    
    print("\n🤖 Checking Agent Status...")
    try:
        result = subprocess.run(
            ["python", "verify_all_8_agents.py"],
            capture_output=True,
            text=True,
            timeout=15
        )
        
        if "SUCCESS" in result.stdout:
            print("✅ All 8 Agents: Working")
            agents_ok = True
        else:
            print("⚠️  Agents: Some issues detected")
            agents_ok = False
    except Exception as e:
        print(f"❌ Agents: Could not verify - {e}")
        agents_ok = False
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 80)
    
    total_checks = len(results) + 2  # services + docker + agents
    passed_checks = sum(results.values()) + (1 if docker_ok else 0) + (1 if agents_ok else 0)
    
    print(f"\nPassed: {passed_checks}/{total_checks} checks")
    
    if passed_checks == total_checks:
        print("\n🎉 SUCCESS! Platform is fully operational!")
        print("\n🌐 Access Points:")
        print("   Frontend:  http://localhost:3000")
        print("   Backend:   http://localhost:8000")
        print("   API Docs:  http://localhost:8000/docs")
        print("\n💡 Next Steps:")
        print("   1. Open http://localhost:3000 in your browser")
        print("   2. Click 'New Run' to create your first ML workflow")
        print("   3. Watch all 8 agents execute in real-time!")
        return True
    else:
        print("\n⚠️  Some services are not running properly.")
        print("\n🔧 Troubleshooting:")
        print("   1. Run: docker-compose ps")
        print("   2. Check logs: docker-compose logs --tail=50")
        print("   3. Restart: docker-compose restart")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
