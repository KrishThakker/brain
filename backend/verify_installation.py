#!/usr/bin/env python3
"""
Installation Verification Script
Checks that all components are properly installed and configured
"""

import sys
import os
from pathlib import Path


def check_file_exists(filepath, description):
    """Check if a file exists"""
    if Path(filepath).exists():
        print(f"✅ {description}")
        return True
    else:
        print(f"❌ {description} - NOT FOUND")
        return False


def check_directory_structure():
    """Verify the complete directory structure"""
    print("\n📁 Checking Directory Structure...")
    print("=" * 60)
    
    checks = [
        ("app/main.py", "FastAPI main application"),
        ("app/core/orchestrator.py", "Orchestrator (Central Router)"),
        ("app/agents/base.py", "BaseAgent class"),
        ("app/agents/executive.py", "ExecutiveAgent"),
        ("app/agents/librarian.py", "LibrarianAgent"),
        ("app/agents/verifier.py", "VerifierAgent"),
        ("app/agents/social.py", "SocialAgent"),
        ("app/agents/linguistic.py", "LinguisticAgent"),
        ("app/agents/sensory.py", "SensoryAgent"),
        ("app/agents/motor.py", "MotorAgent"),
        ("app/services/memory.py", "Memory Service (Pinecone)"),
        ("app/schemas/state.py", "Pydantic State Models"),
        ("requirements.txt", "Dependencies file"),
        (".env", "Environment configuration"),
        ("README.md", "Documentation"),
        ("QUICKSTART.md", "Quick start guide"),
        ("PROJECT_SUMMARY.md", "Project summary"),
        ("test_system.py", "Test suite"),
        ("start.sh", "Startup script"),
    ]
    
    all_good = True
    for filepath, description in checks:
        if not check_file_exists(filepath, description):
            all_good = False
    
    return all_good


def check_python_version():
    """Check Python version"""
    print("\n🐍 Checking Python Version...")
    print("=" * 60)
    
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✅ Python version is compatible (3.8+)")
        return True
    else:
        print("❌ Python 3.8+ required")
        return False


def check_env_configuration():
    """Check environment configuration"""
    print("\n🔑 Checking Environment Configuration...")
    print("=" * 60)
    
    if not Path(".env").exists():
        print("❌ .env file not found")
        return False
    
    with open(".env", "r") as f:
        env_content = f.read()
    
    checks = {
        "GOOGLE_API_KEY": "your_google_api_key_here" in env_content,
        "PINECONE_API_KEY": "your_pinecone_api_key_here" in env_content,
        "GEMINI_MODEL": "gemini-3-flash" in env_content,
    }
    
    configured = True
    for key, is_placeholder in checks.items():
        if is_placeholder:
            print(f"⚠️  {key} - Using placeholder (needs configuration)")
            if key == "GOOGLE_API_KEY":
                configured = False
        else:
            print(f"✅ {key} - Configured")
    
    return configured


def check_imports():
    """Check if key modules can be imported"""
    print("\n📦 Checking Module Imports...")
    print("=" * 60)
    
    # Add app to path
    sys.path.insert(0, str(Path.cwd()))
    
    modules_to_check = [
        ("app.main", "FastAPI Application"),
        ("app.core.orchestrator", "Orchestrator"),
        ("app.agents.base", "BaseAgent"),
        ("app.agents.executive", "ExecutiveAgent"),
        ("app.schemas.state", "State Models"),
        ("app.services.memory", "Memory Service"),
    ]
    
    all_good = True
    for module_name, description in modules_to_check:
        try:
            __import__(module_name)
            print(f"✅ {description}")
        except ImportError as e:
            print(f"❌ {description} - Import Error: {e}")
            all_good = False
        except Exception as e:
            print(f"⚠️  {description} - Warning: {e}")
    
    return all_good


def count_agents():
    """Count the number of agent files"""
    print("\n🤖 Counting Brain Agents...")
    print("=" * 60)
    
    agent_files = list(Path("app/agents").glob("*.py"))
    # Exclude __init__.py and base.py
    agent_files = [f for f in agent_files if f.name not in ["__init__.py", "base.py"]]
    
    print(f"Found {len(agent_files)} specialized agents:")
    for agent_file in sorted(agent_files):
        agent_name = agent_file.stem.capitalize() + "Agent"
        print(f"  • {agent_name}")
    
    if len(agent_files) == 7:
        print("✅ All 7 brain agents present")
        return True
    else:
        print(f"❌ Expected 7 agents, found {len(agent_files)}")
        return False


def main():
    """Run all verification checks"""
    print("=" * 60)
    print("🧠 MULTI-AGENT BRAIN SYSTEM - INSTALLATION VERIFICATION")
    print("=" * 60)
    
    results = {
        "Python Version": check_python_version(),
        "Directory Structure": check_directory_structure(),
        "Agent Count": count_agents(),
        "Environment Config": check_env_configuration(),
        "Module Imports": check_imports(),
    }
    
    print("\n" + "=" * 60)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 60)
    
    for check_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{check_name:.<40} {status}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 ALL CHECKS PASSED - SYSTEM READY!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Configure your .env file with actual API keys")
        print("2. Run: ./start.sh")
        print("3. Test: python3 test_system.py")
        return 0
    else:
        print("⚠️  SOME CHECKS FAILED - REVIEW ABOVE")
        print("=" * 60)
        
        # Check if it's just env config
        if not results["Environment Config"] and all(v for k, v in results.items() if k != "Environment Config"):
            print("\n💡 Only environment configuration needs attention.")
            print("   Add your GOOGLE_API_KEY to .env and you're ready!")
        
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
