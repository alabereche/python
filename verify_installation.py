#!/usr/bin/env python3
"""
Installation verification script for Python App Sandbox.
"""

import sys
import importlib
import subprocess
from pathlib import Path


def check_python_version():
    """Check Python version."""
    print("🐍 Checking Python version...")
    if sys.version_info >= (3, 10):
        print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
        return True
    else:
        print(f"❌ Python 3.10+ required, found {sys.version_info.major}.{sys.version_info.minor}")
        return False


def check_dependencies():
    """Check if all required dependencies are available."""
    print("\n📦 Checking dependencies...")
    
    required_packages = [
        "fastapi",
        "uvicorn", 
        "pydantic",
        "docker",
        "psutil",
        "aiofiles"
    ]
    
    missing = []
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing.append(package)
    
    return len(missing) == 0


def check_docker():
    """Check Docker availability."""
    print("\n🐳 Checking Docker...")
    
    try:
        result = subprocess.run(["docker", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {result.stdout.strip()}")
            
            # Check if Docker daemon is running
            result = subprocess.run(["docker", "info"], capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Docker daemon is running")
                return True
            else:
                print("❌ Docker daemon is not running")
                return False
        else:
            print("❌ Docker not found")
            return False
    except FileNotFoundError:
        print("❌ Docker not installed")
        return False


def check_project_structure():
    """Check project structure."""
    print("\n📁 Checking project structure...")
    
    required_files = [
        "main.py",
        "requirements.txt",
        "sandbox/__init__.py",
        "sandbox/api.py",
        "sandbox/models.py",
        "sandbox_sdk/__init__.py",
        "examples/simple_app.py"
    ]
    
    missing = []
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            missing.append(file_path)
    
    return len(missing) == 0


def test_sdk_import():
    """Test SDK import."""
    print("\n🔧 Testing SDK import...")
    
    try:
        from sandbox_sdk import get_profile, SandboxProfile
        print("✅ SDK imports successfully")
        
        # Test basic functionality
        profile = SandboxProfile()
        print("✅ SandboxProfile can be instantiated")
        
        return True
    except Exception as e:
        print(f"❌ SDK import failed: {e}")
        return False


def test_sandbox_modules():
    """Test sandbox module imports."""
    print("\n⚙️  Testing sandbox modules...")
    
    try:
        from sandbox.models import DeviceProfile, AppConfig
        print("✅ Models import successfully")
        
        from sandbox.profile_manager import ProfileManager
        print("✅ ProfileManager imports successfully")
        
        # Test creating a profile manager (without Docker dependency)
        return True
    except Exception as e:
        print(f"❌ Sandbox module import failed: {e}")
        return False


def main():
    """Run all verification checks."""
    print("🔍 Python App Sandbox - Installation Verification")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Docker", check_docker),
        ("Project Structure", check_project_structure),
        ("SDK Import", test_sdk_import),
        ("Sandbox Modules", test_sandbox_modules)
    ]
    
    results = []
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"❌ {check_name} check failed with error: {e}")
            results.append((check_name, False))
    
    print("\n" + "=" * 60)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 60)
    
    passed = 0
    for check_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {check_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 {passed}/{len(results)} checks passed")
    
    if passed == len(results):
        print("\n🎉 All checks passed! The sandbox is ready to use.")
        print("\nNext steps:")
        print("1. Run: python3 main.py")
        print("2. Open: http://localhost:8000")
        print("3. Or try: python3 demo.py")
    else:
        print("\n⚠️  Some checks failed. Please review the errors above.")
        print("\nCommon fixes:")
        print("• Install missing dependencies: python3 -m pip install -r requirements.txt")
        print("• Install Docker: https://docs.docker.com/get-docker/")
        print("• Start Docker service")
    
    return passed == len(results)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)