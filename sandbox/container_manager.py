"""
Docker Container Manager for the Python App Sandbox.
"""

import asyncio
import json
import logging
import os
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import docker
import psutil
from docker.errors import DockerException, NotFound

from .models import AppConfig, AppStatus, DeviceProfile, LogEntry, ResourceUsage


logger = logging.getLogger(__name__)


class ContainerManager:
    """Manages Docker containers for isolated app execution."""
    
    def __init__(self):
        try:
            self.client = docker.from_env()
            # Test connection
            self.client.ping()
        except DockerException as e:
            logger.error(f"Failed to connect to Docker: {e}")
            raise
    
    def _create_profile_env(self, profile: DeviceProfile) -> Dict[str, str]:
        """Create environment variables from device profile."""
        env = {
            "SANDBOX_PROFILE_ID": profile.profile_id,
            "SANDBOX_DEVICE_UUID": profile.device_uuid,
            "SANDBOX_DEVICE_TYPE": profile.device_type.value,
            "SANDBOX_OS": profile.os,
            "SANDBOX_OS_VERSION": profile.os_version,
            "SANDBOX_CPU": profile.cpu,
            "SANDBOX_RAM": profile.ram,
            "SANDBOX_LOCALE": profile.locale,
            "SANDBOX_TIMEZONE": profile.timezone,
            "SANDBOX_NETWORK_TYPE": profile.network.type.value,
        }
        
        if profile.screen:
            env["SANDBOX_SCREEN"] = profile.screen
        
        if profile.network.bandwidth_limit:
            env["SANDBOX_BANDWIDTH_LIMIT"] = profile.network.bandwidth_limit
        
        if profile.network.latency_ms:
            env["SANDBOX_LATENCY_MS"] = str(profile.network.latency_ms)
        
        # Add custom environment variables
        env.update(profile.custom_env)
        
        # Add sensor data as JSON
        if profile.sensors:
            env["SANDBOX_SENSORS"] = json.dumps([sensor.dict() for sensor in profile.sensors])
        
        return env
    
    def _create_dockerfile_content(self, app_config: AppConfig, profile: DeviceProfile) -> str:
        """Create Dockerfile content for the app container."""
        base_image = "python:3.11-slim"
        
        if profile.device_type == "server":
            base_image = "python:3.11-alpine"
        elif profile.device_type == "android":
            # For Android simulation, we'll use a base image with Android tools
            base_image = "python:3.11-slim"
        
        dockerfile_content = f"""
FROM {base_image}

# Set timezone
ENV TZ={profile.timezone}
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    curl \\
    wget \\
    procps \\
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Install sandbox SDK
COPY sandbox_sdk /opt/sandbox_sdk
RUN pip install -e /opt/sandbox_sdk

# Create app directory
WORKDIR /app

# Copy application files
COPY app_files /app

# Set locale
ENV LANG={profile.locale}.UTF-8
ENV LC_ALL={profile.locale}.UTF-8

# Create non-root user
RUN useradd -m -s /bin/bash testuser
USER testuser

# Default command
CMD ["python", "-u", "main.py"]
"""
        return dockerfile_content.strip()
    
    async def start_app(self, app_config: AppConfig, profile: DeviceProfile) -> Tuple[bool, str]:
        """Start an application in a Docker container."""
        try:
            # Create temporary directory for build context
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                
                # Copy application files
                app_files_dir = temp_path / "app_files"
                app_files_dir.mkdir()
                
                # Copy the main application file
                app_source = Path(app_config.file_path)
                if app_source.exists():
                    if app_source.is_file():
                        # Single file - copy as main.py
                        with open(app_source, 'r') as src, open(app_files_dir / "main.py", 'w') as dst:
                            dst.write(src.read())
                    else:
                        # Directory - copy all contents
                        import shutil
                        shutil.copytree(app_source, app_files_dir, dirs_exist_ok=True)
                else:
                    return False, f"Application file not found: {app_config.file_path}"
                
                # Create requirements.txt for the container
                with open(temp_path / "requirements.txt", 'w') as f:
                    f.write("requests>=2.31.0\naiohttp>=3.8.0\n")
                
                # Copy sandbox SDK
                sdk_source = Path("/workspace/sandbox_sdk")
                sdk_dest = temp_path / "sandbox_sdk"
                if sdk_source.exists():
                    import shutil
                    shutil.copytree(sdk_source, sdk_dest)
                else:
                    # Create minimal SDK if it doesn't exist yet
                    sdk_dest.mkdir()
                    with open(sdk_dest / "__init__.py", 'w') as f:
                        f.write('# Sandbox SDK placeholder\n')
                
                # Create Dockerfile
                dockerfile_content = self._create_dockerfile_content(app_config, profile)
                with open(temp_path / "Dockerfile", 'w') as f:
                    f.write(dockerfile_content)
                
                # Prepare environment variables
                env_vars = self._create_profile_env(profile)
                
                # Build image
                image_tag = f"sandbox-app-{app_config.app_id}"
                self.client.images.build(
                    path=str(temp_path),
                    tag=image_tag,
                    rm=True
                )
                
                # Parse resource limits
                cpu_limit = float(app_config.resource_limits.get("cpu_limit", "1.0"))
                memory_limit = app_config.resource_limits.get("memory_limit", "512m")
                
                # Start container
                container = self.client.containers.run(
                    image_tag,
                    detach=True,
                    environment=env_vars,
                    cpu_quota=int(cpu_limit * 100000),  # Docker CPU quota
                    mem_limit=memory_limit,
                    network_mode="bridge",
                    name=f"sandbox-{app_config.app_id}",
                    remove=False,  # Keep container for log collection
                    stdout=True,
                    stderr=True
                )
                
                app_config.container_id = container.id
                app_config.status = AppStatus.RUNNING
                app_config.last_run = datetime.utcnow()
                
                return True, f"Application started successfully in container {container.short_id}"
                
        except DockerException as e:
            logger.error(f"Docker error starting app {app_config.app_id}: {e}")
            return False, f"Docker error: {str(e)}"
        except Exception as e:
            logger.error(f"Error starting app {app_config.app_id}: {e}")
            return False, f"Error: {str(e)}"
    
    async def stop_app(self, app_config: AppConfig) -> Tuple[bool, str]:
        """Stop a running application container."""
        if not app_config.container_id:
            return False, "No container ID found"
        
        try:
            container = self.client.containers.get(app_config.container_id)
            container.stop(timeout=10)
            app_config.status = AppStatus.STOPPED
            return True, "Application stopped successfully"
        except NotFound:
            app_config.status = AppStatus.STOPPED
            return True, "Container not found (already stopped)"
        except DockerException as e:
            logger.error(f"Error stopping container {app_config.container_id}: {e}")
            return False, f"Error stopping container: {str(e)}"
    
    async def get_app_logs(self, app_config: AppConfig, tail: int = 100) -> List[LogEntry]:
        """Get logs from application container."""
        if not app_config.container_id:
            return []
        
        try:
            container = self.client.containers.get(app_config.container_id)
            logs = container.logs(tail=tail, timestamps=True, stdout=True, stderr=True)
            
            log_entries = []
            for line in logs.decode('utf-8').split('\n'):
                if line.strip():
                    # Parse Docker log format: timestamp stdout/stderr content
                    parts = line.split(' ', 2)
                    if len(parts) >= 3:
                        timestamp_str = parts[0]
                        source = "stdout" if "stdout" in line else "stderr"
                        message = parts[2] if len(parts) > 2 else ""
                        
                        try:
                            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                        except:
                            timestamp = datetime.utcnow()
                        
                        log_entries.append(LogEntry(
                            timestamp=timestamp,
                            level="INFO" if source == "stdout" else "ERROR",
                            message=message,
                            source=source
                        ))
            
            return log_entries
        except Exception as e:
            logger.error(f"Error getting logs for {app_config.container_id}: {e}")
            return []
    
    async def get_resource_usage(self, app_config: AppConfig) -> Optional[ResourceUsage]:
        """Get current resource usage for application container."""
        if not app_config.container_id:
            return None
        
        try:
            container = self.client.containers.get(app_config.container_id)
            stats = container.stats(stream=False)
            
            # Calculate CPU percentage
            cpu_delta = stats['cpu_stats']['cpu_usage']['total_usage'] - \
                       stats['precpu_stats']['cpu_usage']['total_usage']
            system_delta = stats['cpu_stats']['system_cpu_usage'] - \
                          stats['precpu_stats']['system_cpu_usage']
            cpu_percent = (cpu_delta / system_delta) * len(stats['cpu_stats']['cpu_usage']['percpu_usage']) * 100.0
            
            # Memory usage
            memory_usage = stats['memory_stats']['usage']
            memory_limit = stats['memory_stats']['limit']
            memory_percent = (memory_usage / memory_limit) * 100.0
            
            # Network stats
            networks = stats.get('networks', {})
            rx_bytes = sum(net['rx_bytes'] for net in networks.values())
            tx_bytes = sum(net['tx_bytes'] for net in networks.values())
            
            return ResourceUsage(
                cpu_percent=round(cpu_percent, 2),
                memory_usage_mb=round(memory_usage / 1024 / 1024, 2),
                memory_percent=round(memory_percent, 2),
                disk_usage_mb=0,  # TODO: Implement disk usage calculation
                network_rx_mb=round(rx_bytes / 1024 / 1024, 2),
                network_tx_mb=round(tx_bytes / 1024 / 1024, 2)
            )
        except Exception as e:
            logger.error(f"Error getting resource usage for {app_config.container_id}: {e}")
            return None
    
    def cleanup_container(self, app_config: AppConfig) -> bool:
        """Remove container and associated resources."""
        if not app_config.container_id:
            return True
        
        try:
            container = self.client.containers.get(app_config.container_id)
            container.remove(force=True)
            
            # Remove associated image
            image_tag = f"sandbox-app-{app_config.app_id}"
            try:
                self.client.images.remove(image_tag, force=True)
            except:
                pass  # Image might not exist or be in use
            
            app_config.container_id = None
            return True
        except Exception as e:
            logger.error(f"Error cleaning up container {app_config.container_id}: {e}")
            return False