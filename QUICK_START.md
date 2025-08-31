# ⚡ Quick Start Guide - Python App Sandbox

## 🚀 5-Minute Setup

### 1. Prerequisites Check
```bash
# Check Python version (3.10+ required)
python3 --version

# Check if Docker is available
docker --version
docker info
```

### 2. Installation
```bash
# Method A: Automatic setup
./run.sh

# Method B: Manual setup
python3 -m pip install -r requirements.txt
python3 -m pip install -e ./sandbox_sdk/
python3 main.py
```

### 3. Verification
```bash
# Test installation
python3 verify_installation.py

# Run demo
python3 demo.py
```

### 4. Access the Interface
Open your browser and go to: **http://localhost:8000**

## 🎯 First Steps

### Create Your First Profile
1. Click "Create New Profile" in the web interface
2. Fill in the device details:
   ```
   Name: My Test Device
   Type: Desktop
   OS: Ubuntu 22.04
   CPU: 4 vCPU
   RAM: 8GB
   Locale: en_US
   Timezone: UTC
   ```
3. Click "Create Profile"

### Test Your First App
1. Create a simple test app:
   ```python
   # test_app.py
   from sandbox_sdk import get_profile
   
   profile = get_profile()
   print(f"Hello from {profile['display_name']}!")
   print(f"Device UUID: {profile['device_uuid']}")
   ```

2. Upload via web interface or use API:
   ```bash
   curl -X POST "http://localhost:8000/api/apps/upload" \
        -F "file=@test_app.py" \
        -F "name=My Test App" \
        -F "profile_id=your-profile-id"
   ```

3. Start the app and view logs in real-time

## 📱 Example Profiles

### Desktop Development (Default)
```json
{
  "display_name": "Desktop Development",
  "device_type": "desktop", 
  "os": "Ubuntu",
  "os_version": "22.04",
  "cpu": "4 vCPU",
  "ram": "8GB",
  "screen": "1920x1080",
  "locale": "en_US",
  "timezone": "UTC"
}
```

### Mobile Simulation
```json
{
  "display_name": "Android Device",
  "device_type": "android",
  "os": "Android", 
  "os_version": "13",
  "cpu": "8 ARM64",
  "ram": "6GB",
  "screen": "1080x2400",
  "locale": "en_US",
  "timezone": "America/New_York",
  "network": {
    "type": "wifi",
    "bandwidth_limit": "50Mbps"
  },
  "sensors": [
    {
      "type": "gps",
      "enabled": true,
      "data": {"lat": 40.7128, "lng": -74.0060}
    }
  ]
}
```

### International Testing
```json
{
  "display_name": "France Desktop",
  "device_type": "desktop",
  "os": "Ubuntu",
  "os_version": "22.04", 
  "cpu": "4 vCPU",
  "ram": "8GB",
  "locale": "fr_FR",
  "timezone": "Europe/Paris",
  "custom_env": {
    "LANG": "fr_FR.UTF-8"
  }
}
```

## 🧪 Quick Test Examples

### Test 1: Basic Profile Access
```python
from sandbox_sdk import get_profile

profile = get_profile()
print(f"Running on: {profile['display_name']}")
print(f"OS: {profile['os']} {profile['os_version']}")
print(f"Locale: {profile['locale']}")
```

### Test 2: Device Type Detection
```python
from sandbox_sdk import SandboxProfile

sandbox = SandboxProfile()

if sandbox.is_mobile():
    print("📱 Mobile device - enabling touch interface")
elif sandbox.is_desktop():
    print("🖥️  Desktop device - enabling full interface")
elif sandbox.is_server():
    print("🖧 Server environment - enabling headless mode")
```

### Test 3: Network Awareness
```python
from sandbox_sdk import SandboxProfile

sandbox = SandboxProfile()
network = sandbox.get_network_info()

if network['type'] in ['mobile_4g', 'mobile_5g']:
    print("📱 Mobile network - reducing data usage")
elif 'bandwidth_limit' in network:
    print(f"🌐 Bandwidth limit: {network['bandwidth_limit']}")
```

## 🐳 Docker Quick Start

### Using Docker Compose
```bash
# Start everything
docker-compose -f docker/docker-compose.yml up -d

# Check status
docker-compose -f docker/docker-compose.yml ps

# View logs
docker-compose -f docker/docker-compose.yml logs -f

# Stop everything
docker-compose -f docker/docker-compose.yml down
```

### Manual Docker
```bash
# Build API image
docker build -f docker/Dockerfile.api -t sandbox-api .

# Run API container
docker run -p 8000:8000 \
           -v $(pwd)/profiles:/app/profiles \
           -v $(pwd)/logs:/app/logs \
           -v /var/run/docker.sock:/var/run/docker.sock \
           sandbox-api
```

## 🔧 Common Commands

### Development
```bash
# Start with auto-reload
python3 main.py --reload --log-level DEBUG

# Run tests
pytest tests/

# Format code
black sandbox/ sandbox_sdk/ tests/
```

### Production
```bash
# Start production server
python3 main.py --host 0.0.0.0 --port 8000

# Check logs
tail -f logs/sandbox.log

# Monitor containers
docker ps | grep sandbox
```

## 🆘 Troubleshooting

### Installation Issues
```bash
# If pip install fails
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt --force-reinstall

# If Docker connection fails
sudo systemctl start docker
sudo usermod -aG docker $USER
# Log out and back in
```

### Runtime Issues
```bash
# If port 8000 is in use
python3 main.py --port 8080

# If containers won't start
docker system prune -f
docker image prune -f

# Check available resources
docker system df
free -h
```

## 📞 Need Help?

1. **Check logs**: `tail -f logs/sandbox.log`
2. **Run verification**: `python3 verify_installation.py`
3. **View API docs**: http://localhost:8000/docs
4. **Check examples**: Review files in `examples/` directory

---

**🎉 You're ready to start testing!** The sandbox provides a safe, isolated environment for comprehensive application testing with realistic device simulation.