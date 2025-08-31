#!/usr/bin/env python3
"""
Demo script for the Python App Sandbox.

This script demonstrates:
1. Creating a device profile
2. Registering and running a simple app in the sandbox
3. Reading profile data from within the app
4. Exporting logs

Usage: python demo.py
"""

import asyncio
import json
import logging
import time
from pathlib import Path

from sandbox.profile_manager import ProfileManager
from sandbox.app_manager import AppManager
from sandbox.models import DeviceProfile, DeviceType, NetworkConfig


async def demo():
    """Run the complete demo."""
    print("🚀 Python App Sandbox Demo")
    print("=" * 50)
    
    # Initialize managers
    profile_manager = ProfileManager()
    app_manager = AppManager()
    
    # Step 1: Create a custom device profile
    print("\n📱 Step 1: Creating custom device profile...")
    
    custom_profile = DeviceProfile(
        display_name="Demo Device (Algeria)",
        device_type=DeviceType.DESKTOP,
        os="Ubuntu",
        os_version="22.04",
        cpu="4 vCPU",
        ram="8GB",
        screen="1920x1080",
        locale="fr_FR",
        timezone="Africa/Algiers",
        network=NetworkConfig(
            type="ethernet",
            bandwidth_limit="5Mbps",
            latency_ms=50
        ),
        custom_env={
            "DEMO_MODE": "true",
            "LANG": "fr_FR.UTF-8",
            "DEMO_LOCATION": "Algeria"
        }
    )
    
    created_profile = profile_manager.create_profile(custom_profile)
    print(f"✅ Created profile: {created_profile.display_name}")
    print(f"   Profile ID: {created_profile.profile_id}")
    print(f"   Device UUID: {created_profile.device_uuid}")
    
    # Step 2: Register a demo application
    print("\n📦 Step 2: Registering demo application...")
    
    demo_app_path = Path("/workspace/examples/simple_app.py")
    if not demo_app_path.exists():
        print("❌ Demo app not found, creating it...")
        # The app should already exist from previous steps
    
    try:
        app_config = app_manager.register_app(
            name="Demo Simple App",
            file_path=str(demo_app_path),
            profile_id=created_profile.profile_id,
            description="Simple demo application for testing the sandbox"
        )
        
        print(f"✅ Registered app: {app_config.name}")
        print(f"   App ID: {app_config.app_id}")
        
        # Step 3: Start the application
        print(f"\n🚀 Step 3: Starting application in sandbox...")
        
        success, message = await app_manager.start_app(app_config.app_id)
        if success:
            print(f"✅ {message}")
            
            # Wait a bit for the app to run
            print("⏳ Waiting for app to execute...")
            await asyncio.sleep(30)
            
            # Step 4: Get logs
            print("\n📋 Step 4: Retrieving application logs...")
            logs = await app_manager.get_app_logs(app_config.app_id)
            
            print(f"📄 Retrieved {len(logs)} log entries:")
            for log in logs[-10:]:  # Show last 10 logs
                print(f"   [{log.timestamp.strftime('%H:%M:%S')}] {log.level}: {log.message}")
            
            # Step 5: Get resource usage
            print("\n📊 Step 5: Checking resource usage...")
            stats = await app_manager.get_app_stats(app_config.app_id)
            if stats:
                print(f"💾 Memory: {stats.memory_usage_mb:.2f} MB ({stats.memory_percent:.1f}%)")
                print(f"⚡ CPU: {stats.cpu_percent:.1f}%")
                print(f"🌐 Network: ↓{stats.network_rx_mb:.2f} MB ↑{stats.network_tx_mb:.2f} MB")
            
            # Step 6: Export logs to file
            print("\n💾 Step 6: Exporting logs...")
            logs_dir = Path("/workspace/logs")
            logs_dir.mkdir(exist_ok=True)
            
            log_file = logs_dir / f"demo_app_{app_config.app_id}_logs.json"
            with open(log_file, 'w') as f:
                json.dump([log.dict() for log in logs], f, indent=2, default=str)
            
            print(f"✅ Logs exported to: {log_file}")
            
            # Step 7: Stop the application
            print("\n🛑 Step 7: Stopping application...")
            success, message = await app_manager.stop_app(app_config.app_id)
            print(f"✅ {message}")
            
        else:
            print(f"❌ Failed to start app: {message}")
    
    except Exception as e:
        print(f"❌ Error in demo: {e}")
        logging.exception("Demo error")
    
    print("\n🎉 Demo completed!")
    print("\nNext steps:")
    print("1. Start the API server: python main.py")
    print("2. Open http://localhost:8000 in your browser")
    print("3. Upload and test your own applications")


if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Run the demo
    asyncio.run(demo())