"""
Application Manager for the Python App Sandbox.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from .models import AppConfig, AppStatus
from .container_manager import ContainerManager
from .profile_manager import ProfileManager


logger = logging.getLogger(__name__)


class AppManager:
    """Manages applications in the sandbox environment."""
    
    def __init__(self, apps_dir: str = "/workspace/logs/apps"):
        self.apps_dir = Path(apps_dir)
        self.apps_dir.mkdir(parents=True, exist_ok=True)
        self._apps: Dict[str, AppConfig] = {}
        self.container_manager = ContainerManager()
        self.profile_manager = ProfileManager()
        self._load_apps()
    
    def _load_apps(self) -> None:
        """Load all app configurations from disk."""
        for app_file in self.apps_dir.glob("*.json"):
            try:
                with open(app_file, 'r', encoding='utf-8') as f:
                    app_data = json.load(f)
                    app_config = AppConfig(**app_data)
                    self._apps[app_config.app_id] = app_config
            except Exception as e:
                logger.error(f"Error loading app {app_file}: {e}")
    
    def _save_app(self, app_config: AppConfig) -> None:
        """Save an app configuration to disk."""
        app_file = self.apps_dir / f"{app_config.app_id}.json"
        with open(app_file, 'w', encoding='utf-8') as f:
            json.dump(app_config.dict(), f, indent=2, ensure_ascii=False)
    
    def list_apps(self) -> List[AppConfig]:
        """Get all registered applications."""
        return list(self._apps.values())
    
    def get_app(self, app_id: str) -> Optional[AppConfig]:
        """Get a specific application by ID."""
        return self._apps.get(app_id)
    
    def register_app(self, name: str, file_path: str, profile_id: str, 
                    description: Optional[str] = None) -> AppConfig:
        """Register a new application."""
        # Validate that the profile exists
        profile = self.profile_manager.get_profile(profile_id)
        if not profile:
            raise ValueError(f"Profile {profile_id} not found")
        
        # Validate that the file exists
        if not Path(file_path).exists():
            raise ValueError(f"Application file not found: {file_path}")
        
        app_config = AppConfig(
            name=name,
            description=description,
            file_path=file_path,
            profile_id=profile_id
        )
        
        self._apps[app_config.app_id] = app_config
        self._save_app(app_config)
        
        logger.info(f"Registered app {name} with ID {app_config.app_id}")
        return app_config
    
    async def start_app(self, app_id: str) -> tuple[bool, str]:
        """Start an application."""
        app_config = self.get_app(app_id)
        if not app_config:
            return False, f"App {app_id} not found"
        
        if app_config.status == AppStatus.RUNNING:
            return False, "App is already running"
        
        # Get the device profile
        profile = self.profile_manager.get_profile(app_config.profile_id)
        if not profile:
            return False, f"Profile {app_config.profile_id} not found"
        
        app_config.status = AppStatus.STARTING
        self._save_app(app_config)
        
        try:
            success, message = await self.container_manager.start_app(app_config, profile)
            if success:
                app_config.status = AppStatus.RUNNING
            else:
                app_config.status = AppStatus.ERROR
            
            self._save_app(app_config)
            return success, message
        except Exception as e:
            app_config.status = AppStatus.ERROR
            self._save_app(app_config)
            logger.error(f"Error starting app {app_id}: {e}")
            return False, f"Error starting app: {str(e)}"
    
    async def stop_app(self, app_id: str) -> tuple[bool, str]:
        """Stop an application."""
        app_config = self.get_app(app_id)
        if not app_config:
            return False, f"App {app_id} not found"
        
        if app_config.status != AppStatus.RUNNING:
            return False, "App is not running"
        
        app_config.status = AppStatus.STOPPING
        self._save_app(app_config)
        
        try:
            success, message = await self.container_manager.stop_app(app_config)
            if success:
                app_config.status = AppStatus.STOPPED
            else:
                app_config.status = AppStatus.ERROR
            
            self._save_app(app_config)
            return success, message
        except Exception as e:
            app_config.status = AppStatus.ERROR
            self._save_app(app_config)
            logger.error(f"Error stopping app {app_id}: {e}")
            return False, f"Error stopping app: {str(e)}"
    
    def remove_app(self, app_id: str) -> bool:
        """Remove an application and cleanup resources."""
        app_config = self.get_app(app_id)
        if not app_config:
            return False
        
        # Stop the app if running
        if app_config.status == AppStatus.RUNNING:
            try:
                import asyncio
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    # If we're in an async context, create a task
                    asyncio.create_task(self.stop_app(app_id))
                else:
                    # If not in async context, run synchronously
                    asyncio.run(self.stop_app(app_id))
            except Exception as e:
                logger.warning(f"Could not stop app during removal: {e}")
        
        # Cleanup container resources
        self.container_manager.cleanup_container(app_config)
        
        # Remove from memory and disk
        del self._apps[app_id]
        app_file = self.apps_dir / f"{app_id}.json"
        if app_file.exists():
            app_file.unlink()
        
        logger.info(f"Removed app {app_id}")
        return True
    
    async def get_app_logs(self, app_id: str, tail: int = 100):
        """Get logs for an application."""
        app_config = self.get_app(app_id)
        if not app_config:
            return []
        
        return await self.container_manager.get_app_logs(app_config, tail)
    
    async def get_app_stats(self, app_id: str):
        """Get resource usage statistics for an application."""
        app_config = self.get_app(app_id)
        if not app_config:
            return None
        
        return await self.container_manager.get_resource_usage(app_config)