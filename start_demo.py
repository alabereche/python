#!/usr/bin/env python3
"""
Quick start demo script for the Python App Sandbox.
"""

import asyncio
import subprocess
import sys
import time
from pathlib import Path


def check_requirements():
    """Check if all requirements are met."""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 10):
        print("❌ Python 3.10+ required")
        return False
    
    # Check if Docker is available
    try:
        result = subprocess.run(["docker", "--version"], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Docker not found")
            return False
        print(f"✅ {result.stdout.strip()}")
    except FileNotFoundError:
        print("❌ Docker not installed")
        return False
    
    # Check if Docker is running
    try:
        result = subprocess.run(["docker", "info"], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Docker is not running")
            return False
        print("✅ Docker is running")
    except:
        print("❌ Cannot connect to Docker")
        return False
    
    return True


def install_dependencies():
    """Install Python dependencies."""
    print("📦 Installing dependencies...")
    
    try:
        subprocess.run(["python3", "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True)
        print("✅ Dependencies installed")
        
        # Install SDK
        subprocess.run(["python3", "-m", "pip", "install", "-e", "./sandbox_sdk/"], 
                      check=True)
        print("✅ Sandbox SDK installed")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False


def start_sandbox():
    """Start the sandbox server."""
    print("🚀 Starting Python App Sandbox...")
    
    # Create necessary directories
    Path("profiles").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    Path("uploads").mkdir(exist_ok=True)
    
    try:
        # Start the server
        subprocess.run(["python3", "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Sandbox stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting sandbox: {e}")


def main():
    """Main demo startup function."""
    print("🐍 Python App Sandbox - Quick Start")
    print("=" * 50)
    
    if not check_requirements():
        print("\n❌ Requirements not met. Please install Docker and Python 3.10+")
        return
    
    if not install_dependencies():
        print("\n❌ Failed to install dependencies")
        return
    
    print("\n✅ All requirements satisfied!")
    print("\n🎯 Starting sandbox server...")
    print("   Open http://localhost:8000 in your browser when ready")
    print("   Press Ctrl+C to stop\n")
    
    start_sandbox()


if __name__ == "__main__":
    main()