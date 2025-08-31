# 📚 Usage Examples - Python App Sandbox

## Quick Start Examples

### 1. Basic Application Testing

```python
# examples/basic_test.py
from sandbox_sdk import get_profile, log_to_sandbox

def main():
    profile = get_profile()
    print(f"Testing on: {profile['display_name']}")
    
    # Your application logic here
    log_to_sandbox("Test completed", "INFO")

if __name__ == "__main__":
    main()
```

### 2. Locale-Aware Application

```python
# examples/locale_test.py
from sandbox_sdk import SandboxProfile
import locale

def main():
    sandbox = SandboxProfile()
    locale_info = sandbox.get_locale_info()
    
    # Adapt behavior based on locale
    if locale_info['locale'].startswith('fr'):
        print("Bonjour! Application en français")
    elif locale_info['locale'].startswith('ar'):
        print("مرحبا! التطبيق باللغة العربية")
    else:
        print("Hello! Application in English")

if __name__ == "__main__":
    main()
```

### 3. Network-Aware Application

```python
# examples/network_aware_app.py
from sandbox_sdk import SandboxProfile
import requests

def main():
    sandbox = SandboxProfile()
    network = sandbox.get_network_info()
    
    # Adapt behavior based on network conditions
    if network['type'] in ['mobile_4g', 'mobile_5g']:
        print("📱 Mobile network - using data-saving mode")
        # Implement data-saving logic
    elif 'bandwidth_limit' in network:
        print(f"🌐 Limited bandwidth: {network['bandwidth_limit']}")
        # Implement bandwidth-aware logic
    
    # Test network request
    try:
        response = requests.get("https://httpbin.org/json", timeout=5)
        print(f"✅ Network test successful: {response.status_code}")
    except Exception as e:
        print(f"❌ Network test failed: {e}")

if __name__ == "__main__":
    main()
```

### 4. Mobile Sensor Simulation

```python
# examples/sensor_app.py
from sandbox_sdk import SandboxProfile
import json

def main():
    sandbox = SandboxProfile()
    
    if not sandbox.is_mobile():
        print("⚠️ This app requires a mobile device profile")
        return
    
    sensors = sandbox.get_sensors()
    
    for sensor in sensors:
        if sensor['enabled']:
            print(f"📡 {sensor['type']}: {sensor['data']}")
            
            # Handle specific sensors
            if sensor['type'] == 'gps':
                lat, lng = sensor['data']['lat'], sensor['data']['lng']
                print(f"📍 Location: {lat}, {lng}")
            
            elif sensor['type'] == 'accelerometer':
                x, y, z = sensor['data']['x'], sensor['data']['y'], sensor['data']['z']
                print(f"📱 Acceleration: x={x}, y={y}, z={z}")

if __name__ == "__main__":
    main()
```

## API Usage Examples

### Creating a Profile via API

```python
import requests

# Create a new device profile
profile_data = {
    "display_name": "Test Device Algeria",
    "device_type": "desktop",
    "os": "Ubuntu",
    "os_version": "22.04",
    "cpu": "4 vCPU",
    "ram": "8GB",
    "locale": "ar_DZ",
    "timezone": "Africa/Algiers",
    "custom_env": {
        "LANG": "ar_DZ.UTF-8",
        "COUNTRY": "Algeria"
    }
}

response = requests.post("http://localhost:8000/api/profiles", json=profile_data)
if response.status_code == 200:
    profile = response.json()["data"]
    print(f"✅ Created profile: {profile['profile_id']}")
```

### Managing Applications via API

```python
import requests

# List all applications
response = requests.get("http://localhost:8000/api/apps")
apps = response.json()["data"]

for app in apps:
    print(f"App: {app['name']} - Status: {app['status']}")
    
    # Start app if stopped
    if app['status'] == 'stopped':
        start_response = requests.post(f"http://localhost:8000/api/apps/{app['app_id']}/start")
        print(f"Start result: {start_response.json()['message']}")
```

## Command Line Usage

### Starting the Sandbox

```bash
# Basic start
python main.py

# With custom settings
python main.py --host 0.0.0.0 --port 8080 --log-level DEBUG

# With auto-reload for development
python main.py --reload
```

### Using Docker Compose

```bash
# Start full stack
docker-compose -f docker/docker-compose.yml up -d

# View logs
docker-compose -f docker/docker-compose.yml logs -f

# Stop everything
docker-compose -f docker/docker-compose.yml down
```

## Testing Scenarios

### Scenario 1: Multi-Region Testing

```python
# Test app behavior in different regions
regions = [
    {"locale": "en_US", "timezone": "America/New_York"},
    {"locale": "fr_FR", "timezone": "Europe/Paris"},
    {"locale": "ar_DZ", "timezone": "Africa/Algiers"},
    {"locale": "ja_JP", "timezone": "Asia/Tokyo"}
]

for region in regions:
    # Create profile for region
    # Run app with profile
    # Verify locale-specific behavior
```

### Scenario 2: Network Condition Testing

```python
# Test app under different network conditions
network_conditions = [
    {"type": "ethernet", "bandwidth": "1Gbps"},
    {"type": "wifi", "bandwidth": "50Mbps", "latency": 20},
    {"type": "mobile_4g", "bandwidth": "10Mbps", "latency": 100},
    {"type": "mobile_5g", "bandwidth": "100Mbps", "latency": 30}
]

for condition in network_conditions:
    # Create profile with network condition
    # Run network-intensive app
    # Measure performance and behavior
```

### Scenario 3: Resource Constraint Testing

```python
# Test app with different resource constraints
resource_configs = [
    {"cpu": "0.5", "memory": "256m"},  # Low-end device
    {"cpu": "2.0", "memory": "2g"},    # Mid-range device  
    {"cpu": "4.0", "memory": "8g"}     # High-end device
]

for config in resource_configs:
    # Create profile with resource limits
    # Run resource-intensive app
    # Monitor performance and stability
```

## Best Practices

### 1. Application Design

- **Use the SDK**: Always use `sandbox_sdk` to access profile data
- **Handle Missing Data**: Check if profile data exists before using it
- **Log Appropriately**: Use `log_to_sandbox()` for important events
- **Be Network-Aware**: Adapt behavior based on network conditions

### 2. Profile Configuration

- **Realistic Specs**: Use realistic hardware specifications
- **Consistent Settings**: Ensure locale, timezone, and environment variables are consistent
- **Test Coverage**: Create profiles that cover your target user base
- **Resource Limits**: Set appropriate CPU and memory limits

### 3. Testing Strategy

- **Incremental Testing**: Start with basic profiles, then add complexity
- **Automated Testing**: Use the API to automate profile and app management
- **Log Analysis**: Regularly review application logs for issues
- **Performance Monitoring**: Monitor resource usage during tests

## Troubleshooting

### Common Issues

1. **Docker Connection Failed**
   ```bash
   # Check Docker status
   docker info
   
   # Restart Docker service (Linux)
   sudo systemctl restart docker
   ```

2. **Container Won't Start**
   ```bash
   # Check Docker logs
   docker logs sandbox-app-{app_id}
   
   # Check available resources
   docker system df
   ```

3. **Profile Not Loading**
   - Verify profile JSON syntax
   - Check file permissions
   - Review API logs for errors

4. **SDK Import Errors**
   ```bash
   # Reinstall SDK
   pip install -e ./sandbox_sdk/
   ```

### Debug Mode

Enable debug mode for detailed logging:

```bash
python main.py --log-level DEBUG
```

Or set environment variable:
```bash
export LOG_LEVEL=DEBUG
python main.py
```