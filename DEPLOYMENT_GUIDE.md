# 🚀 Deployment Guide - Python App Sandbox

## 📋 Pre-deployment Checklist

### System Requirements
- **Operating System**: Linux, macOS, or Windows with WSL2
- **Python**: 3.10 or higher
- **Docker**: Latest version with Docker Compose
- **Memory**: Minimum 4GB RAM (8GB recommended)
- **Storage**: 5GB free space minimum

### Required Software
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip docker.io docker-compose

# CentOS/RHEL
sudo yum install python3 python3-pip docker docker-compose

# macOS (with Homebrew)
brew install python3 docker docker-compose

# Windows (with Chocolatey)
choco install python3 docker-desktop
```

## 🔧 Installation Methods

### Method 1: Quick Start (Recommended)
```bash
# Clone the repository
git clone <repository-url>
cd python-app-sandbox

# Run quick start
./run.sh
```

### Method 2: Manual Installation
```bash
# 1. Install Python dependencies
python3 -m pip install -r requirements.txt

# 2. Install Sandbox SDK
python3 -m pip install -e ./sandbox_sdk/

# 3. Verify installation
python3 verify_installation.py

# 4. Start the server
python3 main.py
```

### Method 3: Docker Compose (Production)
```bash
# Build and start all services
docker-compose -f docker/docker-compose.yml up -d

# Check status
docker-compose -f docker/docker-compose.yml ps

# View logs
docker-compose -f docker/docker-compose.yml logs -f sandbox-api
```

### Method 4: Development Setup
```bash
# Install with development dependencies
python3 -m pip install -r requirements.txt
python3 -m pip install pytest pytest-asyncio httpx black isort

# Start in development mode
python3 main.py --reload --log-level DEBUG
```

## 🌐 Network Configuration

### Firewall Settings
```bash
# Allow API port (if using firewall)
sudo ufw allow 8000/tcp

# For Docker Compose (additional ports)
sudo ufw allow 6379/tcp  # Redis
```

### Reverse Proxy (Optional)
```nginx
# Nginx configuration for production
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

## 📊 Monitoring & Maintenance

### Health Checks
```bash
# Check API health
curl http://localhost:8000/api/profiles

# Check Docker containers
docker ps | grep sandbox

# Check system resources
docker system df
```

### Log Management
```bash
# View API logs
tail -f /workspace/logs/sandbox.log

# View container logs
docker logs sandbox-{app-id}

# Cleanup old logs (add to crontab)
find /workspace/logs -name "*.log" -mtime +7 -delete
```

### Backup Strategy
```bash
# Backup profiles
tar -czf profiles_backup_$(date +%Y%m%d).tar.gz profiles/

# Backup application data
tar -czf apps_backup_$(date +%Y%m%d).tar.gz uploads/ logs/apps/
```

## 🔧 Configuration Options

### Environment Variables
```bash
# API Configuration
export API_HOST=0.0.0.0
export API_PORT=8000
export DEBUG=false

# Directory Configuration  
export WORKSPACE_DIR=/workspace
export PROFILES_DIR=/workspace/profiles
export LOGS_DIR=/workspace/logs

# Docker Configuration
export DOCKER_NETWORK_NAME=sandbox-network

# Resource Limits
export DEFAULT_CPU_LIMIT=1.0
export DEFAULT_MEMORY_LIMIT=512m
```

### Configuration File
```python
# sandbox/config.py - Modify as needed
API_HOST = "0.0.0.0"
API_PORT = 8000
CONTAINER_TIMEOUT = 300
MAX_FILE_SIZE_MB = 100
```

## 🚨 Troubleshooting

### Common Issues

#### 1. Docker Connection Failed
```bash
# Check Docker service
sudo systemctl status docker

# Start Docker service
sudo systemctl start docker

# Add user to docker group
sudo usermod -aG docker $USER
# Log out and back in
```

#### 2. Port Already in Use
```bash
# Find process using port 8000
sudo lsof -i :8000

# Kill process or use different port
python3 main.py --port 8080
```

#### 3. Permission Denied
```bash
# Fix file permissions
chmod +x run.sh start_demo.py verify_installation.py

# Fix directory permissions
chmod -R 755 profiles/ logs/ uploads/
```

#### 4. Container Build Fails
```bash
# Clean Docker system
docker system prune -f

# Remove old images
docker image prune -f

# Check Docker space
docker system df
```

#### 5. SDK Import Errors
```bash
# Reinstall SDK
python3 -m pip uninstall sandbox-sdk
python3 -m pip install -e ./sandbox_sdk/

# Check Python path
python3 -c "import sys; print(sys.path)"
```

## 🔐 Security Considerations

### Production Deployment
1. **Change Default Ports**: Use non-standard ports
2. **Enable Authentication**: Add user authentication (future feature)
3. **Restrict Network Access**: Limit container internet access
4. **Monitor Resources**: Set up resource monitoring
5. **Regular Updates**: Keep Docker and Python dependencies updated

### Container Security
```bash
# Run containers with security options
docker run --security-opt=no-new-privileges \
           --cap-drop=ALL \
           --read-only \
           sandbox-app
```

## 📈 Performance Tuning

### Docker Optimization
```bash
# Increase Docker resources (Docker Desktop)
# - CPU: 4+ cores
# - Memory: 8GB+
# - Disk: 20GB+

# Optimize Docker daemon
echo '{"log-driver": "json-file", "log-opts": {"max-size": "10m", "max-file": "3"}}' | sudo tee /etc/docker/daemon.json
sudo systemctl restart docker
```

### Application Optimization
```python
# Optimize container resource limits
resource_limits = {
    "cpu_limit": "2.0",      # Increase for CPU-intensive apps
    "memory_limit": "1g",    # Increase for memory-intensive apps
    "disk_limit": "2g"       # Increase for storage-intensive apps
}
```

## 🆘 Support & Maintenance

### Regular Maintenance Tasks
1. **Clean up old containers**: `docker container prune`
2. **Clean up old images**: `docker image prune`
3. **Rotate logs**: Configure log rotation
4. **Update dependencies**: Regular security updates
5. **Backup profiles**: Regular profile backups

### Monitoring Commands
```bash
# System resource usage
htop

# Docker resource usage
docker stats

# Disk usage
df -h

# Network connections
netstat -tulpn | grep :8000
```

This deployment guide ensures successful installation and operation of the Python App Sandbox in various environments.