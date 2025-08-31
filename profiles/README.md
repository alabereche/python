# Device Profiles Directory

This directory contains JSON files for device profiles used in the sandbox.

Default profiles are automatically created when the system starts for the first time.

## Profile Structure

Each profile file follows this naming convention: `{profile_id}.json`

Example profile content:
```json
{
  "profile_id": "uuid",
  "display_name": "Profile Name", 
  "device_uuid": "device-uuid",
  "device_type": "desktop|android|server",
  "os": "Ubuntu",
  "os_version": "22.04",
  "cpu": "4 vCPU",
  "ram": "8GB",
  "screen": "1920x1080",
  "locale": "en_US",
  "timezone": "UTC",
  "network": {
    "type": "ethernet",
    "bandwidth_limit": "100Mbps"
  },
  "custom_env": {}
}
```