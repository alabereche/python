"""
Python App Sandbox SDK

This SDK allows applications running inside the sandbox to access
device profile information and interact with the sandbox environment.
"""

import json
import os
import requests
from typing import Dict, Any, Optional


__version__ = "1.0.0"


class SandboxProfile:
    """Access device profile information from within the sandbox."""
    
    def __init__(self):
        self._profile_data = None
        self._load_profile()
    
    def _load_profile(self):
        """Load profile data from environment variables or API."""
        # First try to load from environment variables
        self._profile_data = {
            "profile_id": os.getenv("SANDBOX_PROFILE_ID"),
            "device_uuid": os.getenv("SANDBOX_DEVICE_UUID"),
            "device_type": os.getenv("SANDBOX_DEVICE_TYPE"),
            "os": os.getenv("SANDBOX_OS"),
            "os_version": os.getenv("SANDBOX_OS_VERSION"),
            "cpu": os.getenv("SANDBOX_CPU"),
            "ram": os.getenv("SANDBOX_RAM"),
            "screen": os.getenv("SANDBOX_SCREEN"),
            "locale": os.getenv("SANDBOX_LOCALE"),
            "timezone": os.getenv("SANDBOX_TIMEZONE"),
            "network_type": os.getenv("SANDBOX_NETWORK_TYPE"),
            "bandwidth_limit": os.getenv("SANDBOX_BANDWIDTH_LIMIT"),
            "latency_ms": os.getenv("SANDBOX_LATENCY_MS"),
        }
        
        # Load sensors data if available
        sensors_json = os.getenv("SANDBOX_SENSORS")
        if sensors_json:
            try:
                self._profile_data["sensors"] = json.loads(sensors_json)
            except json.JSONDecodeError:
                self._profile_data["sensors"] = []
        else:
            self._profile_data["sensors"] = []
        
        # Try to load from local API if available
        try:
            response = requests.get("http://localhost:8000/api/profile", timeout=1)
            if response.status_code == 200:
                api_data = response.json()
                if api_data.get("success"):
                    self._profile_data.update(api_data.get("data", {}))
        except:
            pass  # API not available, use environment variables
    
    def get_profile(self) -> Dict[str, Any]:
        """Get the complete device profile."""
        return self._profile_data.copy() if self._profile_data else {}
    
    def get_device_uuid(self) -> Optional[str]:
        """Get the simulated device UUID."""
        return self._profile_data.get("device_uuid") if self._profile_data else None
    
    def get_device_type(self) -> Optional[str]:
        """Get the device type (desktop, android, server)."""
        return self._profile_data.get("device_type") if self._profile_data else None
    
    def get_os_info(self) -> Dict[str, str]:
        """Get OS information."""
        if not self._profile_data:
            return {}
        return {
            "os": self._profile_data.get("os", ""),
            "version": self._profile_data.get("os_version", "")
        }
    
    def get_hardware_info(self) -> Dict[str, str]:
        """Get hardware specifications."""
        if not self._profile_data:
            return {}
        return {
            "cpu": self._profile_data.get("cpu", ""),
            "ram": self._profile_data.get("ram", ""),
            "screen": self._profile_data.get("screen", "")
        }
    
    def get_locale_info(self) -> Dict[str, str]:
        """Get locale and timezone information."""
        if not self._profile_data:
            return {}
        return {
            "locale": self._profile_data.get("locale", "en_US"),
            "timezone": self._profile_data.get("timezone", "UTC")
        }
    
    def get_network_info(self) -> Dict[str, Any]:
        """Get network configuration."""
        if not self._profile_data:
            return {}
        return {
            "type": self._profile_data.get("network_type", "ethernet"),
            "bandwidth_limit": self._profile_data.get("bandwidth_limit"),
            "latency_ms": self._profile_data.get("latency_ms")
        }
    
    def get_sensors(self) -> list:
        """Get sensor data (for mobile device simulation)."""
        return self._profile_data.get("sensors", []) if self._profile_data else []
    
    def is_mobile(self) -> bool:
        """Check if the current profile simulates a mobile device."""
        return self.get_device_type() == "android"
    
    def is_desktop(self) -> bool:
        """Check if the current profile simulates a desktop."""
        return self.get_device_type() == "desktop"
    
    def is_server(self) -> bool:
        """Check if the current profile simulates a server."""
        return self.get_device_type() == "server"


# Global instance for easy access
_sandbox_profile = None


def get_profile() -> Dict[str, Any]:
    """
    Get the current device profile.
    
    Returns:
        Dict containing device profile information
    
    Example:
        >>> from sandbox_sdk import get_profile
        >>> profile = get_profile()
        >>> print(profile['device_uuid'], profile['os'])
    """
    global _sandbox_profile
    if _sandbox_profile is None:
        _sandbox_profile = SandboxProfile()
    return _sandbox_profile.get_profile()


def get_device_uuid() -> Optional[str]:
    """Get the simulated device UUID."""
    global _sandbox_profile
    if _sandbox_profile is None:
        _sandbox_profile = SandboxProfile()
    return _sandbox_profile.get_device_uuid()


def get_device_type() -> Optional[str]:
    """Get the device type."""
    global _sandbox_profile
    if _sandbox_profile is None:
        _sandbox_profile = SandboxProfile()
    return _sandbox_profile.get_device_type()


def get_sensors() -> list:
    """Get sensor data for mobile simulation."""
    global _sandbox_profile
    if _sandbox_profile is None:
        _sandbox_profile = SandboxProfile()
    return _sandbox_profile.get_sensors()


def log_to_sandbox(message: str, level: str = "INFO"):
    """
    Send a log message to the sandbox system.
    
    Args:
        message: Log message
        level: Log level (INFO, WARNING, ERROR, DEBUG)
    """
    try:
        requests.post(
            "http://localhost:8000/api/log",
            json={"message": message, "level": level},
            timeout=1
        )
    except:
        # Fallback to stdout if API not available
        print(f"[{level}] {message}")