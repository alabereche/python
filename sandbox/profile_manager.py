"""
Device Profile Manager for the Python App Sandbox.
"""

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from .models import DeviceProfile, DeviceType, NetworkConfig, SensorData


class ProfileManager:
    """Manages device profiles for sandbox testing."""
    
    def __init__(self, profiles_dir: str = "/workspace/profiles"):
        self.profiles_dir = Path(profiles_dir)
        self.profiles_dir.mkdir(exist_ok=True)
        self._profiles: Dict[str, DeviceProfile] = {}
        self._load_profiles()
        self._ensure_default_profiles()
    
    def _load_profiles(self) -> None:
        """Load all profiles from disk."""
        for profile_file in self.profiles_dir.glob("*.json"):
            try:
                with open(profile_file, 'r', encoding='utf-8') as f:
                    profile_data = json.load(f)
                    profile = DeviceProfile(**profile_data)
                    self._profiles[profile.profile_id] = profile
            except Exception as e:
                print(f"Error loading profile {profile_file}: {e}")
    
    def _save_profile(self, profile: DeviceProfile) -> None:
        """Save a profile to disk."""
        profile_file = self.profiles_dir / f"{profile.profile_id}.json"
        with open(profile_file, 'w', encoding='utf-8') as f:
            json.dump(profile.dict(), f, indent=2, ensure_ascii=False)
    
    def _ensure_default_profiles(self) -> None:
        """Create default profiles if none exist."""
        if not self._profiles:
            # Default Desktop Profile
            desktop_profile = DeviceProfile(
                display_name="Desktop Development (Ubuntu 22.04)",
                device_type=DeviceType.DESKTOP,
                os="Ubuntu",
                os_version="22.04",
                cpu="4 vCPU",
                ram="8GB",
                screen="1920x1080",
                locale="en_US",
                timezone="UTC",
                network=NetworkConfig(type="ethernet", bandwidth_limit="100Mbps"),
                custom_env={"DISPLAY": ":0", "HOME": "/home/testuser"}
            )
            
            # Android Simulation Profile
            android_profile = DeviceProfile(
                display_name="Android Device Simulation",
                device_type=DeviceType.ANDROID,
                os="Android",
                os_version="13",
                cpu="8 ARM64",
                ram="6GB",
                screen="1080x2400",
                locale="en_US",
                timezone="America/New_York",
                network=NetworkConfig(type="wifi", bandwidth_limit="50Mbps", latency_ms=20),
                sensors=[
                    SensorData(type="accelerometer", enabled=True, data={"x": 0, "y": 0, "z": 9.8}),
                    SensorData(type="gps", enabled=True, data={"lat": 40.7128, "lng": -74.0060}),
                    SensorData(type="gyroscope", enabled=True, data={"x": 0, "y": 0, "z": 0})
                ],
                custom_env={"ANDROID_HOME": "/opt/android", "JAVA_HOME": "/usr/lib/jvm/java-11"}
            )
            
            # Server Profile
            server_profile = DeviceProfile(
                display_name="Server Environment (CentOS 8)",
                device_type=DeviceType.SERVER,
                os="CentOS",
                os_version="8",
                cpu="2 vCPU",
                ram="4GB",
                locale="en_US",
                timezone="UTC",
                network=NetworkConfig(type="ethernet", bandwidth_limit="1Gbps"),
                custom_env={"PATH": "/usr/local/bin:/usr/bin:/bin"}
            )
            
            # French Desktop Profile
            french_profile = DeviceProfile(
                display_name="Desktop France (Ubuntu 22.04)",
                device_type=DeviceType.DESKTOP,
                os="Ubuntu",
                os_version="22.04",
                cpu="4 vCPU",
                ram="8GB",
                screen="1920x1080",
                locale="fr_FR",
                timezone="Europe/Paris",
                network=NetworkConfig(type="ethernet", bandwidth_limit="50Mbps"),
                custom_env={"LANG": "fr_FR.UTF-8", "HOME": "/home/testuser"}
            )
            
            for profile in [desktop_profile, android_profile, server_profile, french_profile]:
                self.create_profile(profile)
    
    def list_profiles(self) -> List[DeviceProfile]:
        """Get all available profiles."""
        return list(self._profiles.values())
    
    def get_profile(self, profile_id: str) -> Optional[DeviceProfile]:
        """Get a specific profile by ID."""
        return self._profiles.get(profile_id)
    
    def create_profile(self, profile: DeviceProfile) -> DeviceProfile:
        """Create a new profile."""
        profile.updated_at = datetime.utcnow()
        self._profiles[profile.profile_id] = profile
        self._save_profile(profile)
        return profile
    
    def update_profile(self, profile_id: str, updates: Dict) -> Optional[DeviceProfile]:
        """Update an existing profile."""
        if profile_id not in self._profiles:
            return None
        
        profile = self._profiles[profile_id]
        for key, value in updates.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        
        profile.updated_at = datetime.utcnow()
        self._save_profile(profile)
        return profile
    
    def delete_profile(self, profile_id: str) -> bool:
        """Delete a profile."""
        if profile_id not in self._profiles:
            return False
        
        # Remove from memory
        del self._profiles[profile_id]
        
        # Remove from disk
        profile_file = self.profiles_dir / f"{profile_id}.json"
        if profile_file.exists():
            profile_file.unlink()
        
        return True
    
    def clone_profile(self, profile_id: str, new_name: str) -> Optional[DeviceProfile]:
        """Clone an existing profile with a new name."""
        original = self.get_profile(profile_id)
        if not original:
            return None
        
        cloned_data = original.dict()
        cloned_data['profile_id'] = str(uuid.uuid4())
        cloned_data['device_uuid'] = str(uuid.uuid4())
        cloned_data['display_name'] = new_name
        cloned_data['created_at'] = datetime.utcnow()
        cloned_data['updated_at'] = datetime.utcnow()
        
        cloned_profile = DeviceProfile(**cloned_data)
        return self.create_profile(cloned_profile)