"""
Tests for the FastAPI application.
"""

import pytest
from fastapi.testclient import TestClient
import tempfile
import shutil

from sandbox.api import app, get_managers


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


@pytest.fixture
def temp_workspace():
    """Create temporary workspace for testing."""
    temp_dir = tempfile.mkdtemp()
    
    # Mock the managers to use temp directory
    import sandbox.api
    original_get_managers = sandbox.api.get_managers
    
    def mock_get_managers():
        from sandbox.app_manager import AppManager
        from sandbox.profile_manager import ProfileManager
        
        app_mgr = AppManager(f"{temp_dir}/apps")
        profile_mgr = ProfileManager(f"{temp_dir}/profiles")
        return app_mgr, profile_mgr
    
    sandbox.api.get_managers = mock_get_managers
    
    yield temp_dir
    
    # Restore original function
    sandbox.api.get_managers = original_get_managers
    shutil.rmtree(temp_dir)


def test_root_endpoint(client):
    """Test the root endpoint returns HTML."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Python App Sandbox" in response.text


def test_list_profiles(client, temp_workspace):
    """Test listing profiles."""
    response = client.get("/api/profiles")
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "data" in data
    assert isinstance(data["data"], list)


def test_create_profile(client, temp_workspace):
    """Test creating a new profile."""
    profile_data = {
        "display_name": "Test Profile",
        "device_type": "desktop",
        "os": "Ubuntu",
        "os_version": "22.04",
        "cpu": "4 vCPU",
        "ram": "8GB",
        "locale": "en_US",
        "timezone": "UTC",
        "custom_env": {"TEST": "true"}
    }
    
    response = client.post("/api/profiles", json=profile_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert data["data"]["display_name"] == "Test Profile"
    assert "profile_id" in data["data"]


def test_get_profile(client, temp_workspace):
    """Test getting a specific profile."""
    # First create a profile
    profile_data = {
        "display_name": "Test Profile",
        "device_type": "desktop",
        "os": "Ubuntu",
        "os_version": "22.04",
        "cpu": "4 vCPU",
        "ram": "8GB"
    }
    
    create_response = client.post("/api/profiles", json=profile_data)
    created_profile = create_response.json()["data"]
    profile_id = created_profile["profile_id"]
    
    # Get the profile
    response = client.get(f"/api/profiles/{profile_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert data["data"]["profile_id"] == profile_id


def test_delete_profile(client, temp_workspace):
    """Test deleting a profile."""
    # First create a profile
    profile_data = {
        "display_name": "To Delete",
        "device_type": "desktop",
        "os": "Ubuntu",
        "os_version": "22.04",
        "cpu": "4 vCPU",
        "ram": "8GB"
    }
    
    create_response = client.post("/api/profiles", json=profile_data)
    created_profile = create_response.json()["data"]
    profile_id = created_profile["profile_id"]
    
    # Delete the profile
    response = client.delete(f"/api/profiles/{profile_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    
    # Verify it's deleted
    get_response = client.get(f"/api/profiles/{profile_id}")
    assert get_response.status_code == 404


def test_list_apps(client, temp_workspace):
    """Test listing applications."""
    response = client.get("/api/apps")
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "data" in data
    assert isinstance(data["data"], list)


def test_get_current_profile(client, temp_workspace):
    """Test getting current profile for container apps."""
    response = client.get("/api/profile")
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert "data" in data