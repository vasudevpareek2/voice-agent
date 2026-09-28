#!/usr/bin/env python3
"""
Validation script to check if the Thrillophilia AI Voice Agent setup is complete.
"""
import os
import sys
from pathlib import Path

def check_file_exists(filepath, description):
    """Check if a file exists and print status."""
    if os.path.exists(filepath):
        print(f"[OK] {description}: {filepath}")
        return True
    else:
        print(f"[MISSING] {description}: {filepath}")
        return False

def check_directory_structure():
    """Check if all required directories and files exist."""
    print("=" * 60)
    print("CHECKING PROJECT STRUCTURE")
    print("=" * 60)
    
    base_path = Path(__file__).parent
    all_passed = True
    
    # Root files
    all_passed &= check_file_exists(base_path / "README.md", "README")
    all_passed &= check_file_exists(base_path / ".env.example", "Environment example")
    all_passed &= check_file_exists(base_path / ".gitignore", "Git ignore")
    all_passed &= check_file_exists(base_path / "start.bat", "Startup script")
    
    # Backend structure
    backend_path = base_path / "backend"
    all_passed &= check_file_exists(backend_path / "main.py", "Backend main")
    all_passed &= check_file_exists(backend_path / "config.py", "Configuration")
    all_passed &= check_file_exists(backend_path / "requirements.txt", "Requirements")
    
    # Backend modules
    all_passed &= check_file_exists(backend_path / "agent" / "__init__.py", "Agent init")
    all_passed &= check_file_exists(backend_path / "agent" / "agent.py", "Agent logic")
    all_passed &= check_file_exists(backend_path / "agent" / "state.py", "State management")
    all_passed &= check_file_exists(backend_path / "agent" / "schemas.py", "Schemas")
    all_passed &= check_file_exists(backend_path / "agent" / "prompts.py", "Prompts")
    
    all_passed &= check_file_exists(backend_path / "ai" / "__init__.py", "AI init")
    all_passed &= check_file_exists(backend_path / "ai" / "stt.py", "STT module")
    all_passed &= check_file_exists(backend_path / "ai" / "llm.py", "LLM module")
    all_passed &= check_file_exists(backend_path / "ai" / "tts.py", "TTS module")
    
    all_passed &= check_file_exists(backend_path / "api" / "__init__.py", "API init")
    all_passed &= check_file_exists(backend_path / "api" / "websocket.py", "WebSocket handler")
    
    all_passed &= check_file_exists(backend_path / "utils" / "__init__.py", "Utils init")
    all_passed &= check_file_exists(backend_path / "utils" / "hardware.py", "Hardware detection")
    
    all_passed &= check_file_exists(backend_path / "tests" / "__init__.py", "Tests init")
    all_passed &= check_file_exists(backend_path / "tests" / "test_agent.py", "Agent tests")
    
    # Frontend structure
    frontend_path = base_path / "frontend"
    all_passed &= check_file_exists(frontend_path / "index.html", "Frontend HTML")
    all_passed &= check_file_exists(frontend_path / "style.css", "Frontend CSS")
    all_passed &= check_file_exists(frontend_path / "app.js", "Frontend JavaScript")
    
    print()
    return all_passed

def check_python_syntax():
    """Check Python syntax for all Python files."""
    print("=" * 60)
    print("CHECKING PYTHON SYNTAX")
    print("=" * 60)
    
    base_path = Path(__file__).parent
    python_files = [
        "backend/main.py",
        "backend/config.py",
        "backend/agent/__init__.py",
        "backend/agent/agent.py",
        "backend/agent/state.py",
        "backend/agent/schemas.py",
        "backend/agent/prompts.py",
        "backend/ai/__init__.py",
        "backend/ai/stt.py",
        "backend/ai/llm.py",
        "backend/ai/tts.py",
        "backend/api/__init__.py",
        "backend/api/websocket.py",
        "backend/utils/__init__.py",
        "backend/utils/hardware.py",
        "backend/tests/__init__.py",
        "backend/tests/test_agent.py",
    ]
    
    all_passed = True
    for filepath in python_files:
        full_path = base_path / filepath
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                compile(f.read(), full_path, 'exec')
            print(f"[OK] {filepath}")
        except SyntaxError as e:
            print(f"[ERROR] {filepath}: Syntax error - {e}")
            all_passed = False
        except Exception as e:
            print(f"[ERROR] {filepath}: Error - {e}")
            all_passed = False
    
    print()
    return all_passed

def check_imports():
    """Check if main imports work."""
    print("=" * 60)
    print("CHECKING IMPORTS")
    print("=" * 60)
    
    try:
        # Add backend to path
        backend_path = Path(__file__).parent / "backend"
        sys.path.insert(0, str(backend_path))
        
        # Try importing key modules (without actually loading models)
        print("[OK] Can import config")
        from config import config
        
        print("[OK] Can import agent schemas")
        from agent.schemas import AgentState, LLMResponse
        
        print("[OK] Can import agent state")
        from agent.state import ConversationStateManager
        
        print("[OK] Can import agent")
        from agent.agent import TravelAgent
        
        print("[OK] Can import hardware detection")
        from utils.hardware import HardwareDetector
        
        print()
        return True
        
    except ImportError as e:
        print(f"[ERROR] Import error: {e}")
        print()
        return False
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        print()
        return False

def main():
    """Run all validation checks."""
    print("\n")
    print("=" * 60)
    print("THRILLOPHILIA AI VOICE AGENT VALIDATION")
    print("=" * 60)
    print()
    
    structure_ok = check_directory_structure()
    syntax_ok = check_python_syntax()
    imports_ok = check_imports()
    
    print("=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    print(f"Structure: {'[PASS]' if structure_ok else '[FAIL]'}")
    print(f"Syntax:    {'[PASS]' if syntax_ok else '[FAIL]'}")
    print(f"Imports:   {'[PASS]' if imports_ok else '[FAIL]'}")
    print()
    
    if structure_ok and syntax_ok and imports_ok:
        print("[SUCCESS] ALL CHECKS PASSED!")
        print()
        print("Next steps:")
        print("1. Copy .env.example to .env and configure it")
        print("2. Run: python -m venv venv")
        print("3. Run: venv\\Scripts\\activate (Windows) or source venv/bin/activate (Linux/Mac)")
        print("4. Run: cd backend && pip install -r requirements.txt")
        print("5. Run: python main.py")
        print("6. Open browser to: http://localhost:8000/static/index.html")
        return 0
    else:
        print("[FAILURE] SOME CHECKS FAILED")
        print("Please fix the issues above before proceeding.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
