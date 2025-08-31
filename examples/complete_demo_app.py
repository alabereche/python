#!/usr/bin/env python3
"""
Complete Demo Application - Showcases all sandbox features.

This application demonstrates:
- Device profile access
- Locale-aware behavior  
- Network condition adaptation
- Sensor data usage (mobile)
- Resource monitoring
- Comprehensive logging
"""

import json
import time
import math
import platform
import psutil
from datetime import datetime
from sandbox_sdk import SandboxProfile, get_profile, log_to_sandbox


class SandboxDemoApp:
    """Complete demo application for the Python App Sandbox."""
    
    def __init__(self):
        self.sandbox = SandboxProfile()
        self.start_time = datetime.now()
        
    def show_welcome_message(self):
        """Display welcome message based on locale."""
        locale_info = self.sandbox.get_locale_info()
        locale = locale_info.get('locale', 'en_US')
        
        messages = {
            'en_US': "🇺🇸 Welcome to the Sandbox Demo!",
            'fr_FR': "🇫🇷 Bienvenue dans la démo Sandbox!",
            'ar_DZ': "🇩🇿 مرحباً بكم في عرض الساندبوكس!",
            'es_ES': "🇪🇸 ¡Bienvenido a la demo de Sandbox!",
            'de_DE': "🇩🇪 Willkommen zur Sandbox-Demo!",
            'ja_JP': "🇯🇵 サンドボックスデモへようこそ！",
            'zh_CN': "🇨🇳 欢迎使用沙盒演示！"
        }
        
        message = messages.get(locale, messages['en_US'])
        print(f"\n{message}")
        log_to_sandbox(f"Welcome message displayed for locale: {locale}", "INFO")
    
    def analyze_device_profile(self):
        """Analyze and display device profile information."""
        print("\n" + "="*50)
        print("📱 DEVICE PROFILE ANALYSIS")
        print("="*50)
        
        profile = self.sandbox.get_profile()
        
        # Basic device info
        print(f"🏷️  Profile: {profile.get('display_name', 'Unknown')}")
        print(f"🆔 Device UUID: {profile.get('device_uuid', 'Unknown')}")
        print(f"📱 Device Type: {profile.get('device_type', 'Unknown')}")
        
        # OS Information
        os_info = self.sandbox.get_os_info()
        print(f"💻 OS: {os_info.get('os', 'Unknown')} {os_info.get('version', '')}")
        
        # Hardware specs
        hw_info = self.sandbox.get_hardware_info()
        print(f"⚡ CPU: {hw_info.get('cpu', 'Unknown')}")
        print(f"💾 RAM: {hw_info.get('ram', 'Unknown')}")
        if hw_info.get('screen'):
            print(f"🖼️  Screen: {hw_info['screen']}")
        
        # Locale and timezone
        locale_info = self.sandbox.get_locale_info()
        print(f"🌍 Locale: {locale_info.get('locale', 'Unknown')}")
        print(f"🕐 Timezone: {locale_info.get('timezone', 'Unknown')}")
        
        log_to_sandbox("Device profile analysis completed", "INFO")
    
    def test_network_conditions(self):
        """Test and adapt to network conditions."""
        print("\n" + "="*50)
        print("🌐 NETWORK CONDITION TESTING")
        print("="*50)
        
        network_info = self.sandbox.get_network_info()
        
        print(f"🔗 Connection Type: {network_info.get('type', 'unknown')}")
        
        bandwidth = network_info.get('bandwidth_limit')
        if bandwidth:
            print(f"📊 Bandwidth Limit: {bandwidth}")
            
            # Simulate bandwidth-aware behavior
            if 'Kbps' in bandwidth or (bandwidth.endswith('Mbps') and int(bandwidth[:-4]) < 10):
                print("🐌 Low bandwidth detected - enabling optimization")
                self.enable_data_saving_mode()
            else:
                print("🚀 Good bandwidth - full quality mode")
        
        latency = network_info.get('latency_ms')
        if latency:
            print(f"⏱️  Latency: {latency}ms")
            if int(latency) > 100:
                print("🐌 High latency detected - optimizing for delay")
        
        log_to_sandbox(f"Network analysis: {network_info}", "INFO")
    
    def enable_data_saving_mode(self):
        """Simulate data-saving optimizations."""
        print("  📉 Reducing data usage:")
        print("    • Compressing images")
        print("    • Limiting background sync")
        print("    • Using lower quality streams")
        log_to_sandbox("Data saving mode enabled", "INFO")
    
    def test_mobile_sensors(self):
        """Test mobile sensor simulation."""
        if not self.sandbox.is_mobile():
            print("\n⚠️  Mobile sensors not available on this device type")
            return
        
        print("\n" + "="*50)
        print("📡 MOBILE SENSOR TESTING")
        print("="*50)
        
        sensors = self.sandbox.get_sensors()
        
        for sensor in sensors:
            if sensor['enabled']:
                print(f"\n🔍 Testing {sensor['type']} sensor:")
                
                if sensor['type'] == 'gps':
                    self.test_gps_sensor(sensor)
                elif sensor['type'] == 'accelerometer':
                    self.test_accelerometer_sensor(sensor)
                elif sensor['type'] == 'gyroscope':
                    self.test_gyroscope_sensor(sensor)
                else:
                    print(f"  📊 Data: {sensor['data']}")
        
        log_to_sandbox(f"Mobile sensor testing completed: {len(sensors)} sensors", "INFO")
    
    def test_gps_sensor(self, sensor):
        """Test GPS sensor functionality."""
        data = sensor['data']
        lat, lng = data.get('lat', 0), data.get('lng', 0)
        
        print(f"  📍 Current location: {lat}, {lng}")
        
        # Simulate location-based features
        if lat != 0 and lng != 0:
            print(f"  🗺️  Location services active")
            print(f"  🌡️  Fetching weather for coordinates...")
            print(f"  🏪 Finding nearby services...")
        
        log_to_sandbox(f"GPS sensor: {lat}, {lng}", "DEBUG")
    
    def test_accelerometer_sensor(self, sensor):
        """Test accelerometer sensor."""
        data = sensor['data']
        x, y, z = data.get('x', 0), data.get('y', 0), data.get('z', 9.8)
        
        print(f"  📱 Acceleration: X={x} Y={y} Z={z} m/s²")
        
        # Calculate orientation
        magnitude = math.sqrt(x*x + y*y + z*z)
        print(f"  📏 Magnitude: {magnitude:.2f} m/s²")
        
        # Detect device orientation
        if abs(z) > 8:
            orientation = "flat" if z > 0 else "upside_down"
        elif abs(x) > abs(y):
            orientation = "landscape"
        else:
            orientation = "portrait"
        
        print(f"  🔄 Orientation: {orientation}")
        log_to_sandbox(f"Device orientation: {orientation}", "DEBUG")
    
    def test_gyroscope_sensor(self, sensor):
        """Test gyroscope sensor."""
        data = sensor['data']
        x, y, z = data.get('x', 0), data.get('y', 0), data.get('z', 0)
        
        print(f"  🌀 Rotation: X={x} Y={y} Z={z} rad/s")
        
        # Detect if device is rotating
        total_rotation = abs(x) + abs(y) + abs(z)
        if total_rotation > 0.1:
            print("  🔄 Device rotation detected")
        else:
            print("  📱 Device is stationary")
        
        log_to_sandbox(f"Gyroscope reading: {x}, {y}, {z}", "DEBUG")
    
    def monitor_resources(self):
        """Monitor and report resource usage."""
        print("\n" + "="*50)
        print("📊 RESOURCE MONITORING")
        print("="*50)
        
        try:
            # Get system resource info
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            print(f"⚡ CPU Usage: {cpu_percent:.1f}%")
            print(f"💾 Memory: {memory.percent:.1f}% ({memory.used // 1024**2} MB used)")
            print(f"💿 Disk: {disk.percent:.1f}% ({disk.used // 1024**3} GB used)")
            
            # Get network stats
            network = psutil.net_io_counters()
            print(f"🌐 Network: ↓{network.bytes_recv // 1024**2} MB ↑{network.bytes_sent // 1024**2} MB")
            
            log_to_sandbox(f"Resource usage: CPU={cpu_percent:.1f}% MEM={memory.percent:.1f}%", "DEBUG")
            
        except Exception as e:
            print(f"❌ Resource monitoring failed: {e}")
            log_to_sandbox(f"Resource monitoring error: {e}", "ERROR")
    
    def simulate_workload(self):
        """Simulate various types of workloads."""
        print("\n" + "="*50)
        print("⚙️  WORKLOAD SIMULATION")
        print("="*50)
        
        device_type = self.sandbox.get_device_type()
        
        if device_type == 'server':
            self.simulate_server_workload()
        elif device_type == 'android':
            self.simulate_mobile_workload()
        else:
            self.simulate_desktop_workload()
    
    def simulate_server_workload(self):
        """Simulate server-type workload."""
        print("🖧 Server workload simulation:")
        
        tasks = [
            "Processing batch data",
            "Running database queries", 
            "Handling API requests",
            "Generating reports",
            "Backing up data"
        ]
        
        for i, task in enumerate(tasks):
            print(f"  {i+1}. {task}...")
            log_to_sandbox(f"Server task: {task}", "INFO")
            time.sleep(2)
    
    def simulate_mobile_workload(self):
        """Simulate mobile app workload."""
        print("📱 Mobile workload simulation:")
        
        tasks = [
            "Loading user interface",
            "Syncing data",
            "Processing sensor data",
            "Updating location",
            "Optimizing battery usage"
        ]
        
        for i, task in enumerate(tasks):
            print(f"  {i+1}. {task}...")
            log_to_sandbox(f"Mobile task: {task}", "INFO")
            time.sleep(1.5)
    
    def simulate_desktop_workload(self):
        """Simulate desktop application workload."""
        print("🖥️  Desktop workload simulation:")
        
        tasks = [
            "Initializing GUI components",
            "Loading configuration",
            "Processing user data",
            "Rendering graphics",
            "Saving results"
        ]
        
        for i, task in enumerate(tasks):
            print(f"  {i+1}. {task}...")
            log_to_sandbox(f"Desktop task: {task}", "INFO")
            time.sleep(1)
    
    def generate_summary_report(self):
        """Generate a summary report of the demo."""
        print("\n" + "="*50)
        print("📄 DEMO SUMMARY REPORT")
        print("="*50)
        
        profile = self.sandbox.get_profile()
        runtime = datetime.now() - self.start_time
        
        report = {
            "demo_info": {
                "start_time": self.start_time.isoformat(),
                "runtime_seconds": runtime.total_seconds(),
                "completion_status": "success"
            },
            "device_profile": {
                "name": profile.get('display_name'),
                "type": profile.get('device_type'),
                "os": f"{profile.get('os')} {profile.get('os_version')}",
                "locale": profile.get('locale'),
                "timezone": profile.get('timezone')
            },
            "features_tested": [
                "Profile access",
                "Locale adaptation",
                "Network condition detection",
                "Resource monitoring",
                "Logging integration"
            ]
        }
        
        if self.sandbox.is_mobile():
            sensors = self.sandbox.get_sensors()
            report["mobile_features"] = {
                "sensors_available": len(sensors),
                "sensors_tested": [s['type'] for s in sensors if s['enabled']]
            }
        
        print(json.dumps(report, indent=2))
        
        # Save report to file
        report_file = f"/tmp/demo_report_{profile.get('device_uuid', 'unknown')}.json"
        try:
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            print(f"\n💾 Report saved to: {report_file}")
        except Exception as e:
            print(f"⚠️  Could not save report: {e}")
        
        log_to_sandbox("Demo summary report generated", "INFO")
    
    def run_complete_demo(self):
        """Run the complete demonstration."""
        print("🚀 COMPLETE SANDBOX DEMO APPLICATION")
        print("="*60)
        
        log_to_sandbox("Complete demo application started", "INFO")
        
        try:
            # Step 1: Welcome and profile analysis
            self.show_welcome_message()
            self.analyze_device_profile()
            
            # Step 2: Network testing
            self.test_network_conditions()
            
            # Step 3: Mobile sensor testing (if applicable)
            self.test_mobile_sensors()
            
            # Step 4: Resource monitoring
            self.monitor_resources()
            
            # Step 5: Workload simulation
            self.simulate_workload()
            
            # Step 6: Generate report
            self.generate_summary_report()
            
            print("\n🎉 Demo completed successfully!")
            log_to_sandbox("Complete demo finished successfully", "INFO")
            
        except Exception as e:
            print(f"\n❌ Demo failed: {e}")
            log_to_sandbox(f"Demo failed with error: {e}", "ERROR")
            raise


def main():
    """Main entry point."""
    demo_app = SandboxDemoApp()
    demo_app.run_complete_demo()


if __name__ == "__main__":
    main()