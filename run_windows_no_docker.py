#!/usr/bin/env python3
"""
Windows runner without Docker - للاختبار فقط
"""

import os
import sys
import subprocess
from pathlib import Path


def check_requirements():
    """Check if requirements are installed."""
    required_packages = [
        'fastapi',
        'uvicorn',
        'pydantic'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing.append(package)
    
    return len(missing) == 0


def run_without_docker():
    """Run sandbox without Docker (limited functionality)."""
    print("🔧 تشغيل الساندبوكس بدون Docker (وظائف محدودة)")
    print("⚠️  ملاحظة: بعض الوظائف لن تعمل بدون Docker")
    
    # Set environment variable to disable Docker
    os.environ['SANDBOX_NO_DOCKER'] = 'true'
    
    # Create necessary directories
    Path('profiles').mkdir(exist_ok=True)
    Path('logs').mkdir(exist_ok=True)
    Path('uploads').mkdir(exist_ok=True)
    
    # Start the API server
    try:
        subprocess.run([
            sys.executable, '-m', 'uvicorn', 
            'sandbox.api:app', 
            '--host', '0.0.0.0', 
            '--port', '8000',
            '--reload'
        ])
    except KeyboardInterrupt:
        print("\n👋 تم إيقاف الخادم")


def main():
    """Main function."""
    print("🐍 Python App Sandbox - Windows Runner")
    print("=" * 50)
    
    if not check_requirements():
        print("\n❌ المتطلبات غير مكتملة")
        print("جرب: pip install fastapi uvicorn pydantic")
        return
    
    print("\n✅ المتطلبات الأساسية متوفرة")
    
    # Check Docker
    try:
        subprocess.run(['docker', '--version'], 
                      capture_output=True, check=True)
        print("✅ Docker متوفر - يمكن استخدام python main.py")
        print("أو استكمل بدون Docker...")
    except:
        print("⚠️  Docker غير متوفر - سيتم التشغيل بوضع محدود")
    
    print("\n🚀 بدء الخادم...")
    print("سيكون متاح على: http://localhost:8000")
    
    run_without_docker()


if __name__ == "__main__":
    main()