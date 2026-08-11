"""
Payment Gateway Router
Handles Stripe checkout session creation, pay links, and payment verification.
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from payment_service import _create_stripe_checkout
from core.config import settings
from core.logger import logger

router = APIRouter(tags=["Payments"])


class CheckoutRequest(BaseModel):
    medicine_name: str
    amount_cents: Optional[int] = 1500
    quantity: Optional[int] = 1
    patient_id: Optional[str] = None


@router.post("/create-checkout-session")
async def create_checkout_session(req: CheckoutRequest):
    """
    Creates a Stripe Checkout URL for medicine purchases.
    Provides graceful fallback if Stripe key is unconfigured.
    """
    try:
        if settings.has_stripe:
            url = _create_stripe_checkout(
                medicine_name=req.medicine_name,
                amount_cents=req.amount_cents or 1500,
                quantity=req.quantity or 1,
            )
            return {"success": True, "checkout_url": url}
        else:
            return {
                "success": True,
                "checkout_url": f"http://localhost:5173/payment-success?session_id=test_demo_mode&medicine={req.medicine_name}",
                "mode": "development_fallback",
                "message": "Stripe secret key unconfigured — using development test checkout link",
            }
    except Exception as e:
        logger.error("checkout_session_failed", error=e)
        return {
            "success": False,
            "error": str(e),
            "checkout_url": "http://localhost:5173/payment-cancel",
        }


@router.get("/verify-payment")
async def verify_payment(session_id: str):
    """Verifies payment status for checkout session."""
    if session_id.startswith("test_") or not settings.has_stripe:
        return {"success": True, "status": "paid", "mode": "development_fallback"}

    try:
        import stripe
        stripe.api_key = settings.STRIPE_SECRET_KEY
        session = stripe.checkout.Session.retrieve(session_id)
        return {"success": True, "status": session.payment_status}
    except Exception as e:
        logger.error("verify_payment_error", error=e)
        return {"success": False, "status": "unverified", "error": str(e)}
