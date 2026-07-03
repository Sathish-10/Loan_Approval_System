#!/usr/bin/env python3
"""
Comprehensive Setup Verification Script

This script verifies that all dependencies are installed and
the environment is correctly configured for the LLM agents.
"""

import os
import sys
from pathlib import Path

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    """Print a formatted header."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")

def print_success(text):
    """Print success message."""
    print(f"{Colors.GREEN}✅ {text}{Colors.END}")

def print_error(text):
    """Print error message."""
    print(f"{Colors.RED}❌ {text}{Colors.END}")

def print_warning(text):
    """Print warning message."""
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.END}")

def print_info(text):
    """Print info message."""
    print(f"{Colors.BLUE}ℹ️  {text}{Colors.END}")

def check_python_version():
    """Check Python version."""
    print_header("1. Python Version Check")

    version = sys.version_info
    print(f"Python: {version.major}.{version.minor}.{version.micro}")

    if version.major >= 3 and version.minor >= 8:
        print_success(f"Python {version.major}.{version.minor} is supported")
        return True
    else:
        print_error(f"Python 3.8+ required, but got {version.major}.{version.minor}")
        return False

def check_project_structure():
    """Check if essential files exist."""
    print_header("2. Project Structure Check")

    essential_files = {
        ".env": "Environment configuration",
        "backend/llm_config.py": "LLM configuration",
        "backend/agents/state.py": "State management",
        "backend/agents/prompts.py": "Prompt templates",
        "backend/agents/applicant_profile_agent_v2.py": "Profile agent",
        "backend/agents/financial_risk_agent_v2.py": "Risk agent",
        "backend/agents/loan_decision_agent_v2.py": "Decision agent",
        "backend/agents/compliance_orchestrator_v2.py": "Orchestrator",
        "backend/requirements.txt": "Dependencies",
        "backend/api_v2.py": "API server",
    }

    all_exist = True
    for file_path, description in essential_files.items():
        full_path = Path(file_path)
        if full_path.exists():
            print_success(f"{description:<30} - {file_path}")
        else:
            print_error(f"{description:<30} - {file_path} (MISSING)")
            all_exist = False

    return all_exist

def check_dependencies():
    """Check if required packages are installed."""
    print_header("3. Dependencies Check")

    required_packages = {
        "langchain": "LangChain framework",
        "langchain_anthropic": "Anthropic integration",
        "langgraph": "Graph orchestration",
        "fastapi": "API framework",
        "uvicorn": "ASGI server",
        "pydantic": "Data validation",
        "dotenv": "Environment loading",
    }

    missing_packages = []

    for package, description in required_packages.items():
        try:
            __import__(package)
            print_success(f"{description:<30} - {package}")
        except ImportError:
            print_error(f"{description:<30} - {package} (NOT INSTALLED)")
            missing_packages.append(package)

    if missing_packages:
        print_warning(f"\nMissing packages: {', '.join(missing_packages)}")
        print_info("Install them with:")
        print(f"  pip install {' '.join(missing_packages)}")
        return False

    return True

def check_env_file():
    """Check .env file configuration."""
    print_header("4. Environment File Check")

    env_file = Path(".env")

    # Check if file exists
    if not env_file.exists():
        print_error(".env file not found")
        return False

    print_success(".env file found")

    # Read and check content
    with open(env_file, 'r') as f:
        content = f.read()

    if "ANTHROPIC_API_KEY" in content:
        print_success("ANTHROPIC_API_KEY is defined")
    else:
        print_error("ANTHROPIC_API_KEY is not defined in .env")
        return False

    # Check if it's the placeholder
    if "sk-ant-your-api-key-here" in content:
        print_warning("ANTHROPIC_API_KEY is still the placeholder!")
        print_info("Replace 'sk-ant-your-api-key-here' with your actual API key from:")
        print("   https://console.anthropic.com")
        return False

    # Check if it starts with sk-ant-
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if api_key and api_key.startswith("sk-ant-"):
        print_success(f"ANTHROPIC_API_KEY format is correct (starts with sk-ant-)")
        print_success(f"API Key (first 20 chars): {api_key[:20]}...")
        return True
    else:
        print_error("ANTHROPIC_API_KEY format is incorrect")
        return False

def check_llm_initialization():
    """Try to initialize the LLM."""
    print_header("5. LLM Initialization Test")

    try:
        from dotenv import load_dotenv
        load_dotenv()

        print_info("Loading .env file...")

        from backend.llm_config import get_llm
        print_info("Importing LLM config...")

        llm = get_llm()
        print_success("LLM initialized successfully!")

        # Check model
        print_info(f"Model: {llm.model}")
        print_info(f"Temperature: {llm.temperature}")
        print_info(f"Max tokens: {llm.max_tokens}")

        return True
    except ValueError as e:
        print_error(f"API Key Error: {e}")
        return False
    except ImportError as e:
        print_error(f"Import Error: {e}")
        print_info("Install dependencies: pip install langchain langchain-anthropic")
        return False
    except Exception as e:
        print_error(f"Initialization Error: {e}")
        return False

def check_agents_import():
    """Try to import agents."""
    print_header("6. Agent Import Test")

    try:
        print_info("Importing agents...")

        from backend.agents import (
            ApplicantProfileAgentV2,
            FinancialRiskAnalysisAgentV2,
            LoanDecisionAgentV2,
            ComplianceOrchestratorV2,
        )

        print_success("ApplicantProfileAgentV2")
        print_success("FinancialRiskAnalysisAgentV2")
        print_success("LoanDecisionAgentV2")
        print_success("ComplianceOrchestratorV2")

        return True
    except ImportError as e:
        print_error(f"Import Error: {e}")
        return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def check_gitignore():
    """Check if .env is in .gitignore."""
    print_header("7. Git Security Check")

    gitignore_file = Path(".gitignore")

    if not gitignore_file.exists():
        print_warning(".gitignore file not found")
        return False

    with open(gitignore_file, 'r') as f:
        content = f.read()

    if ".env" in content:
        print_success(".env is in .gitignore (secure)")
        return True
    else:
        print_warning(".env is NOT in .gitignore")
        print_info("Add '.env' to .gitignore to prevent accidental commits")
        return False

def run_final_test():
    """Run a quick test with a sample applicant."""
    print_header("8. Quick Functional Test")

    try:
        from dotenv import load_dotenv
        load_dotenv()

        from backend.agents import LoanDecisionAgentV2

        print_info("Creating LoanDecisionAgentV2...")
        agent = LoanDecisionAgentV2()

        print_info("Testing with sample applicant...")
        result = agent.make_lending_decision({
            "applicant_id": "TEST001",
            "age": 35,
            "monthly_income": 50000,
            "employment_type": "Salaried",
            "credit_score": 720,
            "location": "Urban",
            "loan_amount": 300000,
            "tenure_months": 60,
            "interest_rate": 8.5,
            "existing_liabilities": 50000,
        })

        print_success(f"Decision: {result['decision']}")
        print_success(f"Risk Score: {result['risk_score']}/100")
        print_success(f"Confidence: {result['confidence_level']:.2%}")

        return True
    except Exception as e:
        print_error(f"Test failed: {e}")
        return False

def main():
    """Run all checks."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}")
    print("╔" + "═"*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "  Intelligent Loan Approval System - Setup Verification  ".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "═"*58 + "╝")
    print(Colors.END)

    results = {
        "Python Version": check_python_version(),
        "Project Structure": check_project_structure(),
        "Dependencies": check_dependencies(),
        "Environment File": check_env_file(),
        "LLM Initialization": check_llm_initialization(),
        "Agent Imports": check_agents_import(),
        "Git Security": check_gitignore(),
        "Functional Test": run_final_test(),
    }

    # Summary
    print_header("VERIFICATION SUMMARY")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for check, result in results.items():
        status = f"{Colors.GREEN}✅ PASS{Colors.END}" if result else f"{Colors.RED}❌ FAIL{Colors.END}"
        print(f"{check:<30} {status}")

    print(f"\n{Colors.BOLD}Result: {passed}/{total} checks passed{Colors.END}\n")

    if passed == total:
        print_success("✨ All checks passed! Your setup is ready to go!")
        print_info("Next steps:")
        print("  1. Replace API key placeholder in .env with your actual key")
        print("  2. Run: python -c \"from backend.agents import LoanDecisionAgentV2; print('Ready!')\"")
        print("  3. Start using the LLM agents!")
        return 0
    else:
        print_error("❌ Some checks failed. Please review the errors above.")
        print_info("Common issues:")
        print("  - API Key not set: Add your key from console.anthropic.com to .env")
        print("  - Dependencies missing: Run: pip install -r backend/requirements.txt")
        print("  - .env not found: Create it with: touch .env")
        return 1

if __name__ == "__main__":
    sys.exit(main())
