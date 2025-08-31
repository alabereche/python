"""
Data models for the Python App Sandbox.
"""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
import uuid


class DeviceType(str, Enum):
    """Supported device types for simulation."""
    DESKTOP = "desktop"
    ANDROID = "android"
    SERVER = "server"


class NetworkType(str, Enum):
    """Network connection types."""
    ETHERNET = "ethernet"
    WIFI = "wifi"
    MOBILE_4G = "mobile_4g"
    MOBILE_5G = "mobile_5g"


class AppStatus(str, Enum):
    """Application execution status."""
    STOPPED = "stopped"
    RUNNING = "running"
    STARTING = "starting"
    STOPPING = "stopping"
    ERROR = "error"


class NetworkConfig(BaseModel):
    """Network configuration for the simulated device."""
    type: NetworkType = NetworkType.ETHERNET
    bandwidth_limit: Optional[str] = None  # e.g., "5Mbps", "100Kbps"
    latency_ms: Optional[int] = None
    packet_loss_percent: Optional[float] = None


class SensorData(BaseModel):
    """Sensor data for mobile device simulation."""
    type: str  # "accelerometer", "gyroscope", "gps", etc.
    enabled: bool = True
    data: Dict[str, Any] = Field(default_factory=dict)


class DeviceProfile(BaseModel):
    """Device profile configuration for sandbox testing."""
    profile_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    display_name: str
    device_uuid: str = Field(default_factory=lambda: str(uuid.uuid4()))
    device_type: DeviceType
    os: str
    os_version: str
    cpu: str
    ram: str
    screen: Optional[str] = None
    locale: str = "en_US"
    timezone: str = "UTC"
    network: NetworkConfig = Field(default_factory=NetworkConfig)
    sensors: List[SensorData] = Field(default_factory=list)
    custom_env: Dict[str, str] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AppConfig(BaseModel):
    """Application configuration for sandbox execution."""
    app_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    file_path: str
    profile_id: str
    status: AppStatus = AppStatus.STOPPED
    container_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_run: Optional[datetime] = None
    resource_limits: Dict[str, Any] = Field(default_factory=lambda: {
        "cpu_limit": "1.0",  # CPU cores
        "memory_limit": "512m",  # Memory limit
        "disk_limit": "1g"  # Disk space limit
    })

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class LogEntry(BaseModel):
    """Log entry for application execution."""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    level: str
    message: str
    source: str  # "stdout", "stderr", "system"

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ResourceUsage(BaseModel):
    """Resource usage statistics."""
    cpu_percent: float
    memory_usage_mb: float
    memory_percent: float
    disk_usage_mb: float
    network_rx_mb: float
    network_tx_mb: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ApiResponse(BaseModel):
    """Standard API response format."""
    success: bool
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None