#!/usr/bin/env python3
"""
Diagnostic script to check system compatibility for the voice agent.
"""
import sys
import platform
import os

def check_python():
    """Check Python version"""
    print("=" * 60)
    print("PYTHON VERSION CHECK")
    print("=" * 60)
    version = sys.version_info
    print(f"Python: {version.major}.{version.minor}.{version.micro}")
    if version.major == 3 and version.minor >= 9:
        print("[OK] Python version is compatible")
        return True
    else:
        print("[FAIL] Python 3.9+ required")
        return False

def check_platform():
    """Check platform information"""
    print("\n" + "=" * 60)
    print("PLATFORM INFORMATION")
    print("=" * 60)
    print(f"Platform: {platform.platform()}")
    print(f"System: {platform.system()}")
    print(f"Machine: {platform.machine()}")
    print(f"Processor: {platform.processor()}")
    return True

def check_torch():
    """Check if PyTorch can be imported"""
    print("\n" + "=" * 60)
    print("PYTORCH IMPORT CHECK")
    print("=" * 60)
    try:
        import torch
        print(f"[OK] PyTorch {torch.__version__} imported successfully")
        print(f"CUDA Available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"CUDA Version: {torch.version.cuda}")
            print(f"GPU Device: {torch.cuda.get_device_name(0)}")
        return True
    except ImportError as e:
        print(f"[FAIL] PyTorch import failed: {e}")
        return False
    except Exception as e:
        print(f"[FAIL] PyTorch error: {e}")
        return False

def check_dependencies():
    """Check key dependencies"""
    print("\n" + "=" * 60)
    print("DEPENDENCY CHECK")
    print("=" * 60)
    
    dependencies = [
        ("fastapi", "FastAPI"),
        ("transformers", "Transformers"),
        ("whisper", "Whisper"),
        ("soundfile", "SoundFile"),
        ("numpy", "NumPy"),
    ]
    
    all_ok = True
    for module, name in dependencies:
        try:
            __import__(module)
            print(f"[OK] {name}")
        except ImportError:
            print(f"[MISSING] {name}")
            all_ok = False
    
    return all_ok

def check_dll_issue():
    """Check for common Windows DLL issues"""
    print("\n" + "=" * 60)
    print("WINDOWS DLL CHECK")
    print("=" * 60)
    
    if platform.system() != "Windows":
        print("[SKIP] Not Windows system")
        return True
    
    # Check for Visual C++ Redistributable
    print("Checking for Visual C++ Redistributable...")
    
    # Common paths for VC++ Redistributable
    vc_paths = [
        r"C:\Windows\System32\msvcp140.dll",
        r"C:\Windows\System32\vcruntime140.dll",
        r"C:\Windows\System32\msvcp140_1.dll",
    ]
    
    all_found = True
    for path in vc_paths:
        if os.path.exists(path):
            print(f"[OK] Found: {os.path.basename(path)}")
        else:
            print(f"[MISSING] {os.path.basename(path)}")
            all_found = False
    
    if not all_found:
        print("\n[WARNING] Some Visual C++ libraries are missing.")
        print("Please install Visual C++ Redistributable:")
        print("https://aka.ms/vs/17/release/vc_redist.x64.exe")
    
    return all_found

def main():
    """Run all diagnostic checks"""
    print("\n")
    print("=" * 60)
    print("THRILLOPHILIA AI VOICE AGENT - SYSTEM DIAGNOSTICS")
    print("=" * 60)
    
    results = {
        "Python": check_python(),
        "Platform": check_platform(),
        "PyTorch": check_torch(),
        "Dependencies": check_dependencies(),
        "DLL": check_dll_issue(),
    }
    
    print("\n" + "=" * 60)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 60)
    
    for check, result in results.items():
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} {check}")
    
    print("\n")
    
    if all(results.values()):
        print("[SUCCESS] All checks passed! System is ready.")
        print("\nYou can now run: python backend/main.py")
        return 0
    else:
        print("[FAILURE] Some checks failed.")
        print("\nPlease address the issues above before running the application.")
        
        if not results["PyTorch"]:
            print("\nPyTorch Issue Solutions:")
            print("1. Install Visual C++ Redistributable: https://aka.ms/vs/17/release/vc_redist.x64.exe")
            print("2. Reinstall PyTorch: pip uninstall torch && pip install torch")
            print("3. Try CPU-only PyTorch: pip install torch --index-url https://download.pytorch.org/whl/cpu")
        
        return 1

if __name__ == "__main__":
    sys.exit(main())
