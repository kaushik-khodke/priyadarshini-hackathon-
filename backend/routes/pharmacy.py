"""
Pharmacy & Order Management Router
"""

import re
import logging
from typing import Optional, List, Dict, Any
from fastapi import APIRouter
from pydantic import BaseModel, Field

from resource_load import _get_sb
from core.observability import safe_observe

logger = logging.getLogger("stelix")
router = APIRouter(tags=["Pharmacy & Orders"])


@router.get("/orders/{patient_id}")
@safe_observe()
async def get_patient_orders(patient_id: str):
    """Fetch all orders for a given patient."""
    try:
        sb = _get_sb()
        if not sb:
            return {"success": True, "orders": []}
        res = sb.table("orders").select("*, medicines(*)").eq("patient_id", patient_id).order("created_at", desc=True).execute()
        return {"success": True, "orders": res.data or []}
    except Exception as e:
        logger.error(f"Error fetching orders for patient {patient_id}: {e}")
        return {"success": False, "orders": [], "error": str(e)}
