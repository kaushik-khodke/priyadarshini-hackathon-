"""
Patient Portal Router
Provides supplementary patient routes.
"""

from typing import Optional, Dict, Any, List
from fastapi import APIRouter
from resource_load import _get_sb
from core.logger import logger
from core.observability import safe_observe

router = APIRouter(tags=["Patient Portal"])

@router.get("/patient/profile/{user_id}")
@safe_observe()
async def get_patient_profile(user_id: str):
    """Fetch patient profile details."""
    try:
        sb = _get_sb()
        if not sb:
            return {"success": False, "error": "Database unconfigured"}
        res = sb.table("patients").select("*").eq("user_id", user_id).maybe_single().execute()
        return {"success": True, "patient": res.data if res else None}
    except Exception as e:
        logger.error(f"Error fetching patient profile: {e}")
        return {"success": False, "error": str(e)}
