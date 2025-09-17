"""
Lab service for experiment dispatch and management
"""

from app.core.config import settings
import structlog

logger = structlog.get_logger()


class LabService:
    """Service for lab operations"""
    
    def __init__(self):
        self.provider = self._get_provider()
    
    def _get_provider(self):
        """Get the configured lab provider"""
        if settings.lab_provider == "ecl":
            # TODO: Initialize ECL provider
            from packages.providers.src.adapters import ECLabProvider
            return ECLabProvider(settings.lab_api_key)
        elif settings.lab_provider == "strateos":
            # TODO: Initialize Strateos provider
            from packages.providers.src.adapters import StrateosLabProvider
            return StrateosLabProvider(settings.lab_api_key)
        else:
            # Use mock provider for development
            from packages.providers.src.mocks import MockLabProvider
            return MockLabProvider()
    
    async def generate_protocol(self, design_id: str) -> dict:
        """Generate opaque protocol for experiment"""
        logger.info("Generating protocol", design_id=design_id)
        
        # TODO: Implement protocol generation
        # This should create a detailed protocol that is NOT exposed to users
        # The protocol should be opaque and only used by lab providers
        
        protocol = {
            "design_id": design_id,
            "steps": [
                "Step 1: Prepare culture medium",
                "Step 2: Inoculate with transformed cells",
                "Step 3: Incubate at optimal conditions",
                "Step 4: Harvest and analyze results"
            ],
            "parameters": {
                "temperature": "37°C",
                "duration": "24 hours",
                "medium": "LB broth"
            },
            "safety_notes": "Standard BSL-1 procedures apply"
        }
        
        logger.info("Protocol generated", design_id=design_id)
        return protocol
    
    async def run_experiment(self, design_id: str, protocol: dict) -> str:
        """Dispatch experiment to lab provider"""
        logger.info("Dispatching experiment", design_id=design_id, provider=settings.lab_provider)
        
        try:
            vendor_job_id = await self.provider.runExperiment(design_id, protocol)
            logger.info("Experiment dispatched", design_id=design_id, vendor_job_id=vendor_job_id)
            return vendor_job_id
        except Exception as e:
            logger.error("Error dispatching experiment", error=str(e), design_id=design_id)
            raise
    
    async def parse_webhook(self, vendor: str, payload: dict) -> dict:
        """Parse webhook from lab provider"""
        logger.info("Parsing webhook", vendor=vendor)
        
        try:
            result = await self.provider.parseWebhook(payload)
            logger.info("Webhook parsed", vendor=vendor, job_id=result["jobId"])
            return result
        except Exception as e:
            logger.error("Error parsing webhook", error=str(e), vendor=vendor)
            raise
    
    async def get_status(self, vendor_job_id: str) -> dict:
        """Get experiment status from lab provider"""
        logger.info("Getting experiment status", vendor_job_id=vendor_job_id)
        
        try:
            result = await self.provider.getStatus(vendor_job_id)
            logger.info("Status retrieved", vendor_job_id=vendor_job_id, status=result["status"])
            return result
        except Exception as e:
            logger.error("Error getting status", error=str(e), vendor_job_id=vendor_job_id)
            raise



