"""
FastAPI application for the Python App Sandbox.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import aiofiles
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel

from .models import DeviceProfile, AppConfig, ApiResponse, DeviceType, NetworkConfig
from .app_manager import AppManager
from .profile_manager import ProfileManager

# Initialize managers globally
app_manager = None
profile_manager = None


def get_managers():
    """Initialize managers if not already done."""
    global app_manager, profile_manager
    if app_manager is None:
        app_manager = AppManager()
    if profile_manager is None:
        profile_manager = ProfileManager()
    return app_manager, profile_manager


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Python App Sandbox API",
    description="QA Testing environment for Python applications with simulated device profiles",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Managers will be initialized on first use


# Request/Response models
class CreateProfileRequest(BaseModel):
    display_name: str
    device_type: DeviceType
    os: str
    os_version: str
    cpu: str
    ram: str
    screen: Optional[str] = None
    locale: str = "en_US"
    timezone: str = "UTC"
    custom_env: dict = {}


class RegisterAppRequest(BaseModel):
    name: str
    profile_id: str
    description: Optional[str] = None


# API Routes

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main UI."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Python App Sandbox</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; }
            .header { background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .section { background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .btn { background: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; margin: 5px; }
            .btn:hover { background: #0056b3; }
            .btn-danger { background: #dc3545; }
            .btn-danger:hover { background: #c82333; }
            .btn-success { background: #28a745; }
            .btn-success:hover { background: #218838; }
            .status-running { color: #28a745; font-weight: bold; }
            .status-stopped { color: #6c757d; }
            .status-error { color: #dc3545; font-weight: bold; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background-color: #f8f9fa; }
            .upload-area { border: 2px dashed #ccc; padding: 20px; text-align: center; margin: 10px 0; }
            .form-group { margin-bottom: 15px; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input, select, textarea { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🐍 Python App Sandbox</h1>
                <p>QA Testing Environment with Simulated Device Profiles</p>
            </div>
            
            <div class="section">
                <h2>📱 Device Profiles</h2>
                <button class="btn" onclick="loadProfiles()">Refresh Profiles</button>
                <button class="btn" onclick="showCreateProfileForm()">Create New Profile</button>
                <div id="profiles-list"></div>
            </div>
            
            <div class="section">
                <h2>📦 Applications</h2>
                <button class="btn" onclick="loadApps()">Refresh Apps</button>
                <button class="btn" onclick="showRegisterAppForm()">Register New App</button>
                <div id="apps-list"></div>
            </div>
            
            <div class="section" id="logs-section" style="display: none;">
                <h2>📋 Application Logs</h2>
                <div id="logs-content"></div>
            </div>
        </div>
        
        <script>
            // JavaScript for UI interactions will be added here
            async function loadProfiles() {
                try {
                    const response = await fetch('/api/profiles');
                    const data = await response.json();
                    if (data.success) {
                        displayProfiles(data.data);
                    }
                } catch (error) {
                    console.error('Error loading profiles:', error);
                }
            }
            
            async function loadApps() {
                try {
                    const response = await fetch('/api/apps');
                    const data = await response.json();
                    if (data.success) {
                        displayApps(data.data);
                    }
                } catch (error) {
                    console.error('Error loading apps:', error);
                }
            }
            
            function displayProfiles(profiles) {
                const container = document.getElementById('profiles-list');
                let html = '<table><tr><th>Name</th><th>Type</th><th>OS</th><th>Actions</th></tr>';
                
                profiles.forEach(profile => {
                    html += `<tr>
                        <td>${profile.display_name}</td>
                        <td>${profile.device_type}</td>
                        <td>${profile.os} ${profile.os_version}</td>
                        <td>
                            <button class="btn" onclick="cloneProfile('${profile.profile_id}')">Clone</button>
                            <button class="btn btn-danger" onclick="deleteProfile('${profile.profile_id}')">Delete</button>
                        </td>
                    </tr>`;
                });
                
                html += '</table>';
                container.innerHTML = html;
            }
            
            function displayApps(apps) {
                const container = document.getElementById('apps-list');
                let html = '<table><tr><th>Name</th><th>Status</th><th>Profile</th><th>Actions</th></tr>';
                
                apps.forEach(app => {
                    const statusClass = app.status === 'running' ? 'status-running' : 
                                       app.status === 'error' ? 'status-error' : 'status-stopped';
                    
                    html += `<tr>
                        <td>${app.name}</td>
                        <td class="${statusClass}">${app.status}</td>
                        <td>${app.profile_id}</td>
                        <td>
                            ${app.status === 'stopped' ? 
                                `<button class="btn btn-success" onclick="startApp('${app.app_id}')">Start</button>` :
                                `<button class="btn btn-danger" onclick="stopApp('${app.app_id}')">Stop</button>`
                            }
                            <button class="btn" onclick="viewLogs('${app.app_id}')">Logs</button>
                            <button class="btn btn-danger" onclick="removeApp('${app.app_id}')">Remove</button>
                        </td>
                    </tr>`;
                });
                
                html += '</table>';
                container.innerHTML = html;
            }
            
            async function startApp(appId) {
                try {
                    const response = await fetch(`/api/apps/${appId}/start`, { method: 'POST' });
                    const data = await response.json();
                    alert(data.message);
                    loadApps();
                } catch (error) {
                    alert('Error starting app: ' + error.message);
                }
            }
            
            async function stopApp(appId) {
                try {
                    const response = await fetch(`/api/apps/${appId}/stop`, { method: 'POST' });
                    const data = await response.json();
                    alert(data.message);
                    loadApps();
                } catch (error) {
                    alert('Error stopping app: ' + error.message);
                }
            }
            
            async function viewLogs(appId) {
                try {
                    const response = await fetch(`/api/apps/${appId}/logs`);
                    const data = await response.json();
                    if (data.success) {
                        const logs = data.data;
                        let logsHtml = '<h3>Application Logs</h3><div style="background: #f8f9fa; padding: 10px; border-radius: 4px; max-height: 400px; overflow-y: auto; font-family: monospace;">';
                        logs.forEach(log => {
                            logsHtml += `<div>[${log.timestamp}] ${log.level}: ${log.message}</div>`;
                        });
                        logsHtml += '</div>';
                        document.getElementById('logs-content').innerHTML = logsHtml;
                        document.getElementById('logs-section').style.display = 'block';
                    }
                } catch (error) {
                    alert('Error loading logs: ' + error.message);
                }
            }
            
            // Load initial data
            loadProfiles();
            loadApps();
        </script>
    </body>
    </html>
    """


# Profile API endpoints
@app.get("/api/profiles", response_model=ApiResponse)
async def list_profiles():
    """Get all device profiles."""
    try:
        _, profile_mgr = get_managers()
        profiles = profile_mgr.list_profiles()
        return ApiResponse(
            success=True,
            message="Profiles retrieved successfully",
            data=[profile.dict() for profile in profiles]
        )
    except Exception as e:
        logger.error(f"Error listing profiles: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/profiles", response_model=ApiResponse)
async def create_profile(profile_request: CreateProfileRequest):
    """Create a new device profile."""
    try:
        _, profile_mgr = get_managers()
        profile = DeviceProfile(
            display_name=profile_request.display_name,
            device_type=profile_request.device_type,
            os=profile_request.os,
            os_version=profile_request.os_version,
            cpu=profile_request.cpu,
            ram=profile_request.ram,
            screen=profile_request.screen,
            locale=profile_request.locale,
            timezone=profile_request.timezone,
            custom_env=profile_request.custom_env
        )
        
        created_profile = profile_mgr.create_profile(profile)
        return ApiResponse(
            success=True,
            message="Profile created successfully",
            data=created_profile.dict()
        )
    except Exception as e:
        logger.error(f"Error creating profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/profiles/{profile_id}", response_model=ApiResponse)
async def get_profile(profile_id: str):
    """Get a specific device profile."""
    _, profile_mgr = get_managers()
    profile = profile_mgr.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return ApiResponse(
        success=True,
        message="Profile retrieved successfully",
        data=profile.dict()
    )


@app.delete("/api/profiles/{profile_id}", response_model=ApiResponse)
async def delete_profile(profile_id: str):
    """Delete a device profile."""
    _, profile_mgr = get_managers()
    success = profile_mgr.delete_profile(profile_id)
    if not success:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return ApiResponse(
        success=True,
        message="Profile deleted successfully"
    )


# Application API endpoints
@app.get("/api/apps", response_model=ApiResponse)
async def list_apps():
    """Get all registered applications."""
    try:
        app_mgr, _ = get_managers()
        apps = app_mgr.list_apps()
        return ApiResponse(
            success=True,
            message="Applications retrieved successfully",
            data=[app.dict() for app in apps]
        )
    except Exception as e:
        logger.error(f"Error listing apps: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/apps/upload", response_model=ApiResponse)
async def upload_app(
    file: UploadFile = File(...),
    name: str = Form(...),
    profile_id: str = Form(...),
    description: Optional[str] = Form(None)
):
    """Upload and register a new application."""
    try:
        # Create uploads directory
        uploads_dir = Path("/workspace/uploads")
        uploads_dir.mkdir(exist_ok=True)
        
        # Save uploaded file
        file_path = uploads_dir / f"{name}_{file.filename}"
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Register the app
        app_mgr, _ = get_managers()
        app_config = app_mgr.register_app(
            name=name,
            file_path=str(file_path),
            profile_id=profile_id,
            description=description
        )
        
        return ApiResponse(
            success=True,
            message="Application uploaded and registered successfully",
            data=app_config.dict()
        )
    except Exception as e:
        logger.error(f"Error uploading app: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/apps/{app_id}/start", response_model=ApiResponse)
async def start_app(app_id: str):
    """Start an application."""
    try:
        app_mgr, _ = get_managers()
        success, message = await app_mgr.start_app(app_id)
        return ApiResponse(
            success=success,
            message=message
        )
    except Exception as e:
        logger.error(f"Error starting app {app_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/apps/{app_id}/stop", response_model=ApiResponse)
async def stop_app(app_id: str):
    """Stop an application."""
    try:
        app_mgr, _ = get_managers()
        success, message = await app_mgr.stop_app(app_id)
        return ApiResponse(
            success=success,
            message=message
        )
    except Exception as e:
        logger.error(f"Error stopping app {app_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/apps/{app_id}/logs", response_model=ApiResponse)
async def get_app_logs(app_id: str, tail: int = 100):
    """Get application logs."""
    try:
        app_mgr, _ = get_managers()
        logs = await app_mgr.get_app_logs(app_id, tail)
        return ApiResponse(
            success=True,
            message="Logs retrieved successfully",
            data=[log.dict() for log in logs]
        )
    except Exception as e:
        logger.error(f"Error getting logs for app {app_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/apps/{app_id}/stats", response_model=ApiResponse)
async def get_app_stats(app_id: str):
    """Get application resource usage statistics."""
    try:
        app_mgr, _ = get_managers()
        stats = await app_mgr.get_app_stats(app_id)
        return ApiResponse(
            success=True,
            message="Stats retrieved successfully",
            data=stats.dict() if stats else None
        )
    except Exception as e:
        logger.error(f"Error getting stats for app {app_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/apps/{app_id}", response_model=ApiResponse)
async def remove_app(app_id: str):
    """Remove an application."""
    try:
        app_mgr, _ = get_managers()
        success = app_mgr.remove_app(app_id)
        if not success:
            raise HTTPException(status_code=404, detail="Application not found")
        
        return ApiResponse(
            success=True,
            message="Application removed successfully"
        )
    except Exception as e:
        logger.error(f"Error removing app {app_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Profile access endpoint for apps running inside containers
@app.get("/api/profile", response_model=ApiResponse)
async def get_current_profile():
    """Get the current device profile (for use by apps inside containers)."""
    # This would typically be called by applications running inside containers
    # For now, return a default profile or the first available profile
    _, profile_mgr = get_managers()
    profiles = profile_mgr.list_profiles()
    if profiles:
        return ApiResponse(
            success=True,
            message="Profile retrieved successfully",
            data=profiles[0].dict()
        )
    else:
        raise HTTPException(status_code=404, detail="No profiles available")


@app.post("/api/log")
async def receive_app_log(log_data: dict):
    """Receive log messages from applications."""
    # Store log message (this would typically go to a logging system)
    logger.info(f"App log [{log_data.get('level', 'INFO')}]: {log_data.get('message', '')}")
    return {"success": True}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)