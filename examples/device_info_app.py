#!/usr/bin/env python3
"""
Device Information App - Demonstrates accessing all profile data.
"""

import json
import platform
import os
from sandbox_sdk import SandboxProfile, log_to_sandbox


def display_system_info():
    """Display actual system information vs simulated profile."""
    print("=" * 60)
    print("🖥️  SYSTEM INFORMATION COMPARISON")
    print("=" * 60)
    
    # Get sandbox profile
    sandbox = SandboxProfile()
    profile = sandbox.get_profile()
    
    print("\n📱 SIMULATED DEVICE PROFILE:")
    print("-" * 30)
    print(f"Device UUID: {sandbox.get_device_uuid()}")
    print(f"Device Type: {sandbox.get_device_type()}")
    
    os_info = sandbox.get_os_info()
    print(f"OS: {os_info.get('os')} {os_info.get('version')}")
    
    hw_info = sandbox.get_hardware_info()
    print(f"CPU: {hw_info.get('cpu')}")
    print(f"RAM: {hw_info.get('ram')}")
    print(f"Screen: {hw_info.get('screen', 'N/A')}")
    
    locale_info = sandbox.get_locale_info()
    print(f"Locale: {locale_info.get('locale')}")
    print(f"Timezone: {locale_info.get('timezone')}")
    
    network_info = sandbox.get_network_info()
    print(f"Network: {network_info.get('type')} ({network_info.get('bandwidth_limit', 'unlimited')})")
    
    # Show sensors for mobile devices
    if sandbox.is_mobile():
        sensors = sandbox.get_sensors()
        print(f"\n📡 SENSORS ({len(sensors)} available):")
        for sensor in sensors:
            print(f"  - {sensor['type']}: {'enabled' if sensor['enabled'] else 'disabled'}")
            if sensor.get('data'):
                print(f"    Data: {sensor['data']}")
    
    print("\n🖥️  ACTUAL HOST SYSTEM:")
    print("-" * 30)
    print(f"Platform: {platform.platform()}")
    print(f"Machine: {platform.machine()}")
    print(f"Processor: {platform.processor()}")
    print(f"Python: {platform.python_version()}")
    
    print("\n🌍 ENVIRONMENT VARIABLES:")
    print("-" * 30)
    sandbox_vars = {k: v for k, v in os.environ.items() if k.startswith('SANDBOX_')}
    for key, value in sandbox_vars.items():
        print(f"{key}: {value}")
    
    print("\n📄 COMPLETE PROFILE JSON:")
    print("-" * 30)
    print(json.dumps(profile, indent=2))


def simulate_device_behavior():
    """Simulate behavior based on device type."""
    sandbox = SandboxProfile()
    
    print(f"\n🎭 SIMULATING {sandbox.get_device_type().upper()} BEHAVIOR:")
    print("-" * 40)
    
    if sandbox.is_mobile():
        print("📱 Mobile device detected - simulating mobile behavior")
        log_to_sandbox("Mobile simulation started", "INFO")
        
        sensors = sandbox.get_sensors()
        for sensor in sensors:
            if sensor['enabled']:
                print(f"📡 Reading {sensor['type']} sensor: {sensor.get('data', {})}")
                log_to_sandbox(f"Sensor reading: {sensor['type']}", "DEBUG")
        
        # Simulate network-aware behavior
        network = sandbox.get_network_info()
        if network.get('type') in ['mobile_4g', 'mobile_5g']:
            print("📶 Mobile network detected - optimizing for limited bandwidth")
            log_to_sandbox("Optimizing for mobile network", "INFO")
    
    elif sandbox.is_desktop():
        print("🖥️  Desktop environment detected")
        log_to_sandbox("Desktop simulation started", "INFO")
        
        hw_info = sandbox.get_hardware_info()
        if hw_info.get('screen'):
            print(f"🖼️  Screen resolution: {hw_info['screen']}")
            log_to_sandbox(f"Screen resolution: {hw_info['screen']}", "DEBUG")
    
    elif sandbox.is_server():
        print("🖧 Server environment detected")
        log_to_sandbox("Server simulation started", "INFO")
        print("⚡ Optimizing for server workload")


def main():
    """Main application logic."""
    print("🔍 Device Information App")
    log_to_sandbox("Device Information App started", "INFO")
    
    try:
        display_system_info()
        simulate_device_behavior()
        
        print("\n✅ Analysis complete!")
        log_to_sandbox("Device analysis completed successfully", "INFO")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        log_to_sandbox(f"Error in device analysis: {e}", "ERROR")
        raise


if __name__ == "__main__":
    main()