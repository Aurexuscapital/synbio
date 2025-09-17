"""
Webhook API endpoints for lab providers
"""

from fastapi import APIRouter, HTTPException, Request, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional
import structlog
from datetime import datetime, timezone

from app.core.settings import settings
from packages.providers.lab_provider import get_lab_service

logger = structlog.get_logger()

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


class WebhookResponse(BaseModel):
    status: str
    message: str
    processed_at: str


class WebhookService:
    """Service for webhook processing"""
    
    def __init__(self):
        self.lab_service = get_lab_service(settings)
    
    async def process_lab_webhook(
        self,
        vendor: str,
        request: Request
    ) -> WebhookResponse:
        """Process webhook from lab provider"""
        try:
            # Get signature from headers
            signature = request.headers.get("X-Signature", "")
            if not signature:
                raise HTTPException(status_code=400, detail="Missing webhook signature")
            
            # Read body
            body = await request.body()
            
            # Process webhook
            result = await self.lab_service.process_webhook(
                vendor=vendor,
                signature=signature,
                body=body
            )
            
            logger.info(
                "Webhook processed successfully",
                vendor=vendor,
                vendor_job_id=result.vendor_job_id,
                status=result.status
            )
            
            return WebhookResponse(
                status="success",
                message="Webhook processed successfully",
                processed_at=datetime.now(timezone.utc).isoformat()
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error("Webhook processing failed", vendor=vendor, error=str(e))
            raise HTTPException(status_code=500, detail="Webhook processing failed")


# Global service instance
webhook_service = WebhookService()


@router.post("/lab/{vendor}")
async def lab_webhook(vendor: str, request: Request):
    """
    Process webhook from lab provider
    """
    # Validate vendor
    valid_vendors = ["ecl", "strateos", "mock"]
    if vendor not in valid_vendors:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid vendor. Must be one of: {valid_vendors}"
        )
    
    return await webhook_service.process_lab_webhook(vendor, request)


@router.get("/health")
async def webhook_health():
    """
    Webhook service health check
    """
    return {
        "status": "healthy",
        "service": "webhook-processor",
        "supported_vendors": ["ecl", "strateos", "mock"]
    }



