"""Main API router."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/profiles")
async def list_profiles():
    """List available test profiles."""
    return {
        "profiles": [
            {
                "profile_id": "quick",
                "profile_name": "Quick Test",
                "description": "Fast hardware verification (~5 minutes)",
                "estimated_duration_minutes": 5,
                "test_count": 9
            },
            {
                "profile_id": "full",
                "profile_name": "Full Test",
                "description": "Comprehensive testing (~30 minutes)",
                "estimated_duration_minutes": 30,
                "test_count": 21
            },
            {
                "profile_id": "diag",
                "profile_name": "Diagnostics Only",
                "description": "Inventory collection, no stress tests",
                "estimated_duration_minutes": 2,
                "test_count": 9
            }
        ]
    }


@router.post("/upload")
async def upload_bundle():
    """Upload certificate bundle endpoint."""
    # TODO: Implement upload handling
    return {"status": "success", "message": "Upload endpoint - implementation pending"}


@router.get("/config/{site_id}")
async def get_config(site_id: str):
    """Get site configuration."""
    # TODO: Load from database or filesystem
    return {
        "site": {
            "site_id": site_id,
            "site_name": f"Site {site_id}",
        },
        "server": {
            "api_url": "https://localhost:8443",
            "upload_url": "https://localhost:8443/api/v1/upload"
        },
        "profiles": {}
    }

