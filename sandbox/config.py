"""
Configuration settings for the Python App Sandbox.
"""

import os
from pathlib import Path


# Base directories
WORKSPACE_DIR = Path(os.getenv("WORKSPACE_DIR", "/workspace"))
PROFILES_DIR = WORKSPACE_DIR / "profiles"
LOGS_DIR = WORKSPACE_DIR / "logs"
UPLOADS_DIR = WORKSPACE_DIR / "uploads"
APPS_LOG_DIR = LOGS_DIR / "apps"

# API settings
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
DEBUG_MODE = os.getenv("DEBUG", "false").lower() == "true"

# Docker settings
DOCKER_NETWORK_NAME = "sandbox-network"
DOCKER_IMAGE_PREFIX = "sandbox-app"

# Resource limits (defaults)
DEFAULT_CPU_LIMIT = "1.0"  # CPU cores
DEFAULT_MEMORY_LIMIT = "512m"  # Memory limit
DEFAULT_DISK_LIMIT = "1g"  # Disk space limit

# Container settings
CONTAINER_TIMEOUT = 300  # 5 minutes default timeout
CONTAINER_START_TIMEOUT = 30  # 30 seconds to start

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Security settings
ALLOWED_FILE_EXTENSIONS = [".py", ".zip", ".tar.gz"]
MAX_FILE_SIZE_MB = 100  # Maximum upload size
MAX_APPS_PER_USER = 10  # Maximum apps per user (future feature)

# Network simulation
DEFAULT_BANDWIDTH_LIMITS = {
    "ethernet": "1Gbps",
    "wifi": "100Mbps", 
    "mobile_4g": "50Mbps",
    "mobile_5g": "500Mbps"
}

DEFAULT_LATENCIES = {
    "ethernet": 1,
    "wifi": 5,
    "mobile_4g": 50,
    "mobile_5g": 20
}