"""
Tests for sandbox models.
"""

import pytest
from datetime import datetime

from sandbox.models import DeviceProfile, DeviceType, NetworkConfig, AppConfig, AppStatus


def test_device_profile_creation():
    """Test creating a device profile."""
    profile = DeviceProfile(
        display_name="Test Device",
        device_type=DeviceType.DESKTOP,
        os="Ubuntu",
        os_version="22.04",
        cpu="4 vCPU",
        ram="8GB"
    )
    
    assert profile.display_name == "Test Device"
    assert profile.device_type == DeviceType.DESKTOP
    assert profile.os == "Ubuntu"
    assert profile.device_uuid is not None
    assert profile.profile_id is not None


def test_device_profile_with_network():
    """Test device profile with network configuration."""
    network = NetworkConfig(
        type="wifi",
        bandwidth_limit="50Mbps",
        latency_ms=20
    )
    
    profile = DeviceProfile(
        display_name="Test Mobile",
        device_type=DeviceType.ANDROID,
        os="Android",
        os_version="13",
        cpu="8 ARM64",
        ram="6GB",
        network=network
    )
    
    assert profile.network.type == "wifi"
    assert profile.network.bandwidth_limit == "50Mbps"
    assert profile.network.latency_ms == 20


def test_app_config_creation():
    """Test creating an app configuration."""
    app = AppConfig(
        name="Test App",
        file_path="/path/to/app.py",
        profile_id="test-profile-id"
    )
    
    assert app.name == "Test App"
    assert app.status == AppStatus.STOPPED
    assert app.app_id is not None
    assert app.created_at is not None


def test_device_profile_json_serialization():
    """Test JSON serialization of device profile."""
    profile = DeviceProfile(
        display_name="Test Device",
        device_type=DeviceType.DESKTOP,
        os="Ubuntu",
        os_version="22.04",
        cpu="4 vCPU",
        ram="8GB"
    )
    
    profile_dict = profile.dict()
    assert "profile_id" in profile_dict
    assert "device_uuid" in profile_dict
    assert profile_dict["display_name"] == "Test Device"
    
    # Test that we can recreate from dict
    new_profile = DeviceProfile(**profile_dict)
    assert new_profile.display_name == profile.display_name
    assert new_profile.profile_id == profile.profile_id