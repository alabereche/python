"""
Utility functions for the Python App Sandbox.
"""

import json
import logging
import os
import platform
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any


logger = logging.getLogger(__name__)


def check_docker_availability() -> bool:
    """Check if Docker is available and running."""
    try:
        import docker
        client = docker.from_env()
        client.ping()
        return True
    except Exception as e:
        logger.error(f"Docker not available: {e}")
        return False


def get_system_info() -> Dict[str, Any]:
    """Get system information for debugging."""
    return {
        "platform": platform.platform(),
        "python_version": sys.version,
        "architecture": platform.architecture(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "system": platform.system(),
        "release": platform.release(),
    }


def ensure_directories():
    """Ensure all required directories exist."""
    directories = [
        "/workspace/profiles",
        "/workspace/logs", 
        "/workspace/uploads",
        "/workspace/logs/apps"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)


def export_logs_to_json(logs: list, output_file: str) -> bool:
    """Export logs to a JSON file."""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(logs, f, indent=2, ensure_ascii=False, default=str)
        return True
    except Exception as e:
        logger.error(f"Error exporting logs: {e}")
        return False


def validate_app_file(file_path: str) -> tuple[bool, str]:
    """Validate that an application file is suitable for sandbox execution."""
    path = Path(file_path)
    
    if not path.exists():
        return False, "File does not exist"
    
    if path.is_dir():
        # Directory - check for main.py or __main__.py
        main_files = ["main.py", "__main__.py", "app.py"]
        has_main = any((path / main_file).exists() for main_file in main_files)
        if not has_main:
            return False, "Directory must contain main.py, __main__.py, or app.py"
    else:
        # Single file - check extension
        if path.suffix not in ['.py']:
            return False, "File must be a Python script (.py)"
    
    return True, "Valid application file"


def get_container_logs_formatted(container_logs: str) -> list:
    """Parse and format Docker container logs."""
    log_entries = []
    
    for line in container_logs.split('\n'):
        if line.strip():
            # Basic log parsing - in production, this would be more sophisticated
            log_entries.append({
                "timestamp": "unknown",
                "level": "INFO",
                "message": line.strip(),
                "source": "container"
            })
    
    return log_entries


def create_app_dockerfile(app_path: str, profile_data: dict) -> str:
    """Generate Dockerfile content for an application."""
    return f"""
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    curl wget procps net-tools \\
    && rm -rf /var/lib/apt/lists/*

# Set timezone
ENV TZ={profile_data.get('timezone', 'UTC')}

# Set locale
ENV LANG={profile_data.get('locale', 'en_US')}.UTF-8
ENV LC_ALL={profile_data.get('locale', 'en_US')}.UTF-8

# Install Python packages
RUN pip install requests aiohttp psutil

# Create app directory
WORKDIR /app

# Copy app files
COPY . /app/

# Create user
RUN useradd -m testuser
USER testuser

# Run the application
CMD ["python", "-u", "main.py"]
"""


def check_port_availability(port: int) -> bool:
    """Check if a port is available."""
    import socket
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(('localhost', port))
            return True
        except OSError:
            return False