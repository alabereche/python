#!/usr/bin/env python3
"""
Simple example application that demonstrates using the Sandbox SDK.
"""

import time
import json
from sandbox_sdk import get_profile, get_device_uuid, get_device_type, log_to_sandbox


def main():
    """Main application logic."""
    print("🚀 Starting Simple Sandbox App")
    log_to_sandbox("Application started", "INFO")
    
    # Get device profile information
    profile = get_profile()
    device_uuid = get_device_uuid()
    device_type = get_device_type()
    
    print(f"📱 Device UUID: {device_uuid}")
    print(f"🖥️  Device Type: {device_type}")
    print(f"📋 Full Profile:")
    print(json.dumps(profile, indent=2))
    
    log_to_sandbox(f"Running on device: {device_uuid} ({device_type})", "INFO")
    
    # Simulate some work
    for i in range(10):
        print(f"⏳ Working... Step {i+1}/10")
        log_to_sandbox(f"Processing step {i+1}", "DEBUG")
        time.sleep(2)
        
        # Log different types of messages
        if i == 3:
            log_to_sandbox("Reached checkpoint 1", "INFO")
        elif i == 7:
            log_to_sandbox("Reached checkpoint 2", "WARNING")
    
    print("✅ Application completed successfully")
    log_to_sandbox("Application completed successfully", "INFO")


if __name__ == "__main__":
    main()