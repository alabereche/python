"""
Tests for ProfileManager.
"""

import pytest
import tempfile
import shutil
from pathlib import Path

from sandbox.profile_manager import ProfileManager
from sandbox.models import DeviceProfile, DeviceType


@pytest.fixture
def temp_profiles_dir():
    """Create a temporary directory for profiles."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


def test_profile_manager_initialization(temp_profiles_dir):
    """Test ProfileManager initialization."""
    manager = ProfileManager(temp_profiles_dir)
    
    # Should create default profiles
    profiles = manager.list_profiles()
    assert len(profiles) > 0
    
    # Check that profiles were saved to disk
    profile_files = list(Path(temp_profiles_dir).glob("*.json"))
    assert len(profile_files) > 0


def test_create_and_get_profile(temp_profiles_dir):
    """Test creating and retrieving profiles."""
    manager = ProfileManager(temp_profiles_dir)
    
    # Clear existing profiles for clean test
    for profile in manager.list_profiles():
        manager.delete_profile(profile.profile_id)
    
    profile = DeviceProfile(
        display_name="Test Profile",
        device_type=DeviceType.DESKTOP,
        os="Ubuntu",
        os_version="22.04",
        cpu="4 vCPU",
        ram="8GB"
    )
    
    created = manager.create_profile(profile)
    assert created.profile_id == profile.profile_id
    
    retrieved = manager.get_profile(profile.profile_id)
    assert retrieved is not None
    assert retrieved.display_name == "Test Profile"


def test_update_profile(temp_profiles_dir):
    """Test updating a profile."""
    manager = ProfileManager(temp_profiles_dir)
    
    # Create a profile
    profile = DeviceProfile(
        display_name="Original Name",
        device_type=DeviceType.DESKTOP,
        os="Ubuntu",
        os_version="22.04",
        cpu="4 vCPU",
        ram="8GB"
    )
    
    created = manager.create_profile(profile)
    
    # Update the profile
    updates = {"display_name": "Updated Name", "ram": "16GB"}
    updated = manager.update_profile(created.profile_id, updates)
    
    assert updated is not None
    assert updated.display_name == "Updated Name"
    assert updated.ram == "16GB"
    assert updated.cpu == "4 vCPU"  # Unchanged


def test_delete_profile(temp_profiles_dir):
    """Test deleting a profile."""
    manager = ProfileManager(temp_profiles_dir)
    
    profile = DeviceProfile(
        display_name="To Delete",
        device_type=DeviceType.DESKTOP,
        os="Ubuntu",
        os_version="22.04",
        cpu="4 vCPU",
        ram="8GB"
    )
    
    created = manager.create_profile(profile)
    assert manager.get_profile(created.profile_id) is not None
    
    success = manager.delete_profile(created.profile_id)
    assert success is True
    assert manager.get_profile(created.profile_id) is None


def test_clone_profile(temp_profiles_dir):
    """Test cloning a profile."""
    manager = ProfileManager(temp_profiles_dir)
    
    original = DeviceProfile(
        display_name="Original",
        device_type=DeviceType.ANDROID,
        os="Android",
        os_version="13",
        cpu="8 ARM64",
        ram="6GB"
    )
    
    created = manager.create_profile(original)
    cloned = manager.clone_profile(created.profile_id, "Cloned Profile")
    
    assert cloned is not None
    assert cloned.display_name == "Cloned Profile"
    assert cloned.profile_id != created.profile_id
    assert cloned.device_uuid != created.device_uuid
    assert cloned.device_type == created.device_type
    assert cloned.os == created.os