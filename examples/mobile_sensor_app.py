#!/usr/bin/env python3
"""
Mobile Sensor App - Demonstrates mobile device simulation with sensor data.
"""

import json
import time
import math
from sandbox_sdk import SandboxProfile, log_to_sandbox


def simulate_gps_movement():
    """Simulate GPS movement for mobile testing."""
    sandbox = SandboxProfile()
    
    if not sandbox.is_mobile():
        print("⚠️  This app is designed for mobile device profiles")
        log_to_sandbox("Non-mobile profile detected", "WARNING")
        return
    
    sensors = sandbox.get_sensors()
    gps_sensor = None
    
    for sensor in sensors:
        if sensor['type'] == 'gps' and sensor['enabled']:
            gps_sensor = sensor
            break
    
    if not gps_sensor:
        print("❌ GPS sensor not available or not enabled")
        log_to_sandbox("GPS sensor not available", "ERROR")
        return
    
    print("🛰️  GPS Movement Simulation")
    print("-" * 30)
    
    # Starting position from profile
    start_lat = gps_sensor['data'].get('lat', 40.7128)
    start_lng = gps_sensor['data'].get('lng', -74.0060)
    
    print(f"📍 Starting position: {start_lat}, {start_lng}")
    log_to_sandbox(f"GPS simulation started at {start_lat}, {start_lng}", "INFO")
    
    # Simulate movement in a circle (like walking around a block)
    radius = 0.001  # About 100 meters
    for i in range(20):
        angle = (i / 20) * 2 * math.pi
        lat = start_lat + radius * math.cos(angle)
        lng = start_lng + radius * math.sin(angle)
        
        print(f"📱 Step {i+1}/20: {lat:.6f}, {lng:.6f}")
        log_to_sandbox(f"GPS position: {lat:.6f}, {lng:.6f}", "DEBUG")
        
        # Simulate some processing time
        time.sleep(1)


def test_accelerometer():
    """Test accelerometer sensor data."""
    sandbox = SandboxProfile()
    sensors = sandbox.get_sensors()
    
    accelerometer = None
    for sensor in sensors:
        if sensor['type'] == 'accelerometer' and sensor['enabled']:
            accelerometer = sensor
            break
    
    if not accelerometer:
        print("⚠️  Accelerometer not available")
        return
    
    print("\n📱 Accelerometer Test")
    print("-" * 20)
    
    accel_data = accelerometer['data']
    x, y, z = accel_data.get('x', 0), accel_data.get('y', 0), accel_data.get('z', 9.8)
    
    print(f"X: {x} m/s²")
    print(f"Y: {y} m/s²") 
    print(f"Z: {z} m/s²")
    
    # Calculate magnitude
    magnitude = math.sqrt(x*x + y*y + z*z)
    print(f"Magnitude: {magnitude:.2f} m/s²")
    
    log_to_sandbox(f"Accelerometer reading: x={x}, y={y}, z={z}", "DEBUG")
    
    # Detect device orientation
    if abs(z) > 8:
        orientation = "flat" if z > 0 else "upside_down"
    elif abs(x) > abs(y):
        orientation = "landscape"
    else:
        orientation = "portrait"
    
    print(f"📱 Detected orientation: {orientation}")
    log_to_sandbox(f"Device orientation: {orientation}", "INFO")


def test_network_awareness():
    """Test network-aware behavior for mobile apps."""
    sandbox = SandboxProfile()
    network_info = sandbox.get_network_info()
    
    print("\n🌐 Network Awareness Test")
    print("-" * 25)
    
    network_type = network_info.get('type', 'unknown')
    bandwidth = network_info.get('bandwidth_limit', 'unlimited')
    
    print(f"Connection: {network_type}")
    print(f"Bandwidth: {bandwidth}")
    
    # Simulate different behaviors based on network
    if network_type in ['mobile_4g', 'mobile_5g']:
        print("📶 Mobile network detected - enabling data saving mode")
        log_to_sandbox("Mobile network optimization enabled", "INFO")
        
        # Simulate data-saving behavior
        print("  • Reducing image quality")
        print("  • Enabling compression")
        print("  • Limiting background sync")
        
    elif network_type == 'wifi':
        print("📶 WiFi detected - full quality mode")
        log_to_sandbox("WiFi network - full features enabled", "INFO")
        
    else:
        print("🌐 Ethernet connection - maximum performance")
        log_to_sandbox("Ethernet connection detected", "INFO")


def main():
    """Main mobile app simulation."""
    print("📱 Mobile Sensor Application")
    print("=" * 40)
    
    log_to_sandbox("Mobile sensor app started", "INFO")
    
    # Get device info
    sandbox = SandboxProfile()
    profile = sandbox.get_profile()
    
    print(f"Device: {profile.get('display_name', 'Unknown')}")
    print(f"OS: {profile.get('os', 'Unknown')} {profile.get('os_version', '')}")
    print(f"Type: {profile.get('device_type', 'Unknown')}")
    
    if sandbox.is_mobile():
        print("\n🎯 Running mobile-specific tests...")
        
        # Test GPS
        simulate_gps_movement()
        
        # Test accelerometer
        test_accelerometer()
        
        # Test network awareness
        test_network_awareness()
        
        print("\n✅ Mobile simulation completed!")
        log_to_sandbox("Mobile simulation completed successfully", "INFO")
        
    else:
        print("\n⚠️  This app is optimized for mobile device profiles")
        print("   Try running with an Android device profile for full functionality")
        log_to_sandbox("App run on non-mobile profile", "WARNING")


if __name__ == "__main__":
    main()