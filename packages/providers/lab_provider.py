"""
Lab Provider implementations for Emerald Cloud Lab and Strateos
"""

import json
import hmac
import hashlib
import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass
import structlog
import httpx
from datetime import datetime, timezone

logger = structlog.get_logger()


@dataclass
class LabExperiment:
    """Lab experiment specification"""
    design_id: str
    experiment_type: str
    specifications: Dict[str, Any]
    priority: str = "normal"
    estimated_duration: Optional[int] = None  # hours
    cost_estimate: Optional[float] = None


@dataclass
class LabResult:
    """Lab experiment result"""
    vendor_job_id: str
    status: str  # "submitted", "running", "completed", "failed"
    metrics: Dict[str, Any]
    files_uri: List[str]
    completion_time: Optional[datetime] = None
    error_message: Optional[str] = None


class LabProvider(ABC):
    """Abstract base class for lab providers"""
    
    @abstractmethod
    async def run_experiment(self, experiment: LabExperiment) -> str:
        """Submit experiment and return vendor job ID"""
        pass
    
    @abstractmethod
    async def verify_webhook(self, signature: str, body: bytes) -> bool:
        """Verify webhook signature"""
        pass
    
    @abstractmethod
    async def normalize_webhook(self, payload: Dict[str, Any]) -> LabResult:
        """Normalize vendor webhook payload to standard format"""
        pass


class EmeraldCloudLabProvider(LabProvider):
    """Emerald Cloud Lab provider implementation"""
    
    def __init__(
        self,
        api_base: str = "https://api.emeraldcloudlab.com/v1",
        api_key: str = "",
        webhook_secret: str = "replace_me"
    ):
        self.api_base = api_base
        self.api_key = api_key
        self.webhook_secret = webhook_secret
        
        self.client = httpx.AsyncClient(
            base_url=api_base,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            timeout=30.0
        )
    
    async def run_experiment(self, experiment: LabExperiment) -> str:
        """Submit experiment to Emerald Cloud Lab"""
        try:
            logger.info("Submitting experiment to ECL", design_id=experiment.design_id)
            
            # Prepare ECL-specific payload
            ecl_payload = self._prepare_ecl_payload(experiment)
            
            response = await self.client.post(
                "/experiments",
                json=ecl_payload
            )
            response.raise_for_status()
            
            result = response.json()
            vendor_job_id = result["job_id"]
            
            logger.info("Experiment submitted to ECL", vendor_job_id=vendor_job_id)
            return vendor_job_id
            
        except httpx.HTTPStatusError as e:
            logger.error("ECL API error", status_code=e.response.status_code, error=str(e))
            raise ValueError(f"ECL experiment submission failed: {e.response.status_code}")
        except Exception as e:
            logger.error("ECL experiment submission failed", error=str(e))
            raise
    
    def _prepare_ecl_payload(self, experiment: LabExperiment) -> Dict[str, Any]:
        """Prepare ECL-specific experiment payload"""
        # ECL expects specific format - never expose detailed protocols
        return {
            "experiment_type": experiment.experiment_type,
            "design_id": experiment.design_id,
            "specifications": {
                # High-level specifications only
                "target_protein": experiment.specifications.get("target_protein"),
                "host_organism": experiment.specifications.get("host_organism"),
                "expression_system": experiment.specifications.get("expression_system"),
                "estimated_yield": experiment.specifications.get("estimated_yield"),
                "safety_level": experiment.specifications.get("safety_level"),
                "complexity_score": experiment.specifications.get("complexity_score")
            },
            "priority": experiment.priority,
            "estimated_duration_hours": experiment.estimated_duration or 72,
            "cost_estimate": experiment.cost_estimate or 500.0,
            "metadata": {
                "submitted_at": datetime.now(timezone.utc).isoformat(),
                "client": "synbio-cloud"
            }
        }
    
    async def verify_webhook(self, signature: str, body: bytes) -> bool:
        """Verify ECL webhook signature"""
        try:
            expected_signature = hmac.new(
                self.webhook_secret.encode(),
                body,
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(signature, expected_signature)
            
        except Exception as e:
            logger.error("ECL webhook verification failed", error=str(e))
            return False
    
    async def normalize_webhook(self, payload: Dict[str, Any]) -> LabResult:
        """Normalize ECL webhook payload"""
        try:
            vendor_job_id = payload["job_id"]
            status = payload["status"]
            
            # Map ECL status to standard status
            status_mapping = {
                "submitted": "submitted",
                "queued": "submitted", 
                "running": "running",
                "completed": "completed",
                "failed": "failed",
                "cancelled": "failed"
            }
            
            standard_status = status_mapping.get(status, "submitted")
            
            # Extract metrics
            metrics = {
                "ecl_status": status,
                "progress_percentage": payload.get("progress", 0),
                "estimated_completion": payload.get("estimated_completion"),
                "actual_duration_hours": payload.get("actual_duration_hours"),
                "cost_actual": payload.get("cost_actual")
            }
            
            # Extract file URIs
            files_uri = []
            if "results" in payload:
                for result_file in payload["results"]:
                    if "uri" in result_file:
                        files_uri.append(result_file["uri"])
            
            # Parse completion time
            completion_time = None
            if "completed_at" in payload:
                completion_time = datetime.fromisoformat(
                    payload["completed_at"].replace("Z", "+00:00")
                )
            
            return LabResult(
                vendor_job_id=vendor_job_id,
                status=standard_status,
                metrics=metrics,
                files_uri=files_uri,
                completion_time=completion_time,
                error_message=payload.get("error_message")
            )
            
        except Exception as e:
            logger.error("ECL webhook normalization failed", error=str(e))
            raise ValueError("Invalid ECL webhook payload")
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


class StrateosProvider(LabProvider):
    """Strateos provider implementation"""
    
    def __init__(
        self,
        api_base: str = "https://api.strateos.com/v1",
        api_key: str = "",
        webhook_secret: str = "replace_me"
    ):
        self.api_base = api_base
        self.api_key = api_key
        self.webhook_secret = webhook_secret
        
        self.client = httpx.AsyncClient(
            base_url=api_base,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            timeout=30.0
        )
    
    async def run_experiment(self, experiment: LabExperiment) -> str:
        """Submit experiment to Strateos"""
        try:
            logger.info("Submitting experiment to Strateos", design_id=experiment.design_id)
            
            # Prepare Strateos-specific payload
            strateos_payload = self._prepare_strateos_payload(experiment)
            
            response = await self.client.post(
                "/experiments",
                json=strateos_payload
            )
            response.raise_for_status()
            
            result = response.json()
            vendor_job_id = result["experiment_id"]
            
            logger.info("Experiment submitted to Strateos", vendor_job_id=vendor_job_id)
            return vendor_job_id
            
        except httpx.HTTPStatusError as e:
            logger.error("Strateos API error", status_code=e.response.status_code, error=str(e))
            raise ValueError(f"Strateos experiment submission failed: {e.response.status_code}")
        except Exception as e:
            logger.error("Strateos experiment submission failed", error=str(e))
            raise
    
    def _prepare_strateos_payload(self, experiment: LabExperiment) -> Dict[str, Any]:
        """Prepare Strateos-specific experiment payload"""
        return {
            "experiment_type": experiment.experiment_type,
            "design_id": experiment.design_id,
            "specifications": {
                "target_protein": experiment.specifications.get("target_protein"),
                "host_organism": experiment.specifications.get("host_organism"),
                "expression_system": experiment.specifications.get("expression_system"),
                "estimated_yield": experiment.specifications.get("estimated_yield"),
                "safety_level": experiment.specifications.get("safety_level"),
                "complexity_score": experiment.specifications.get("complexity_score")
            },
            "priority": experiment.priority,
            "estimated_duration_hours": experiment.estimated_duration or 96,
            "cost_estimate": experiment.cost_estimate or 750.0,
            "metadata": {
                "submitted_at": datetime.now(timezone.utc).isoformat(),
                "client": "synbio-cloud"
            }
        }
    
    async def verify_webhook(self, signature: str, body: bytes) -> bool:
        """Verify Strateos webhook signature"""
        try:
            expected_signature = hmac.new(
                self.webhook_secret.encode(),
                body,
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(signature, expected_signature)
            
        except Exception as e:
            logger.error("Strateos webhook verification failed", error=str(e))
            return False
    
    async def normalize_webhook(self, payload: Dict[str, Any]) -> LabResult:
        """Normalize Strateos webhook payload"""
        try:
            vendor_job_id = payload["experiment_id"]
            status = payload["status"]
            
            # Map Strateos status to standard status
            status_mapping = {
                "created": "submitted",
                "scheduled": "submitted",
                "in_progress": "running", 
                "completed": "completed",
                "failed": "failed",
                "cancelled": "failed"
            }
            
            standard_status = status_mapping.get(status, "submitted")
            
            # Extract metrics
            metrics = {
                "strateos_status": status,
                "progress_percentage": payload.get("progress_percentage", 0),
                "estimated_completion": payload.get("estimated_completion"),
                "actual_duration_hours": payload.get("actual_duration_hours"),
                "cost_actual": payload.get("cost_actual")
            }
            
            # Extract file URIs
            files_uri = []
            if "output_files" in payload:
                for file_info in payload["output_files"]:
                    if "download_url" in file_info:
                        files_uri.append(file_info["download_url"])
            
            # Parse completion time
            completion_time = None
            if "completed_at" in payload:
                completion_time = datetime.fromisoformat(
                    payload["completed_at"].replace("Z", "+00:00")
                )
            
            return LabResult(
                vendor_job_id=vendor_job_id,
                status=standard_status,
                metrics=metrics,
                files_uri=files_uri,
                completion_time=completion_time,
                error_message=payload.get("error_message")
            )
            
        except Exception as e:
            logger.error("Strateos webhook normalization failed", error=str(e))
            raise ValueError("Invalid Strateos webhook payload")
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


class MockLabProvider(LabProvider):
    """Mock lab provider for testing"""
    
    async def run_experiment(self, experiment: LabExperiment) -> str:
        """Return mock vendor job ID"""
        logger.info("Using mock lab provider", design_id=experiment.design_id)
        return f"mock_job_{hash(experiment.design_id) % 10000}"
    
    async def verify_webhook(self, signature: str, body: bytes) -> bool:
        """Always return True for mock provider"""
        return True
    
    async def normalize_webhook(self, payload: Dict[str, Any]) -> LabResult:
        """Return mock lab result"""
        return LabResult(
            vendor_job_id=payload.get("job_id", "mock_job"),
            status="completed",
            metrics={"mock": True, "progress": 100},
            files_uri=["mock://results/result1.csv", "mock://results/result2.pdf"],
            completion_time=datetime.now(timezone.utc)
        )


def get_lab_provider(settings) -> LabProvider:
    """Get the appropriate lab provider based on settings"""
    if settings.lab_provider == "ecl":
        return EmeraldCloudLabProvider(
            api_base=settings.lab_api_base,
            api_key=settings.lab_api_key or "",
            webhook_secret=settings.lab_webhook_secret
        )
    elif settings.lab_provider == "strateos":
        return StrateosProvider(
            api_base=settings.lab_api_base,
            api_key=settings.lab_api_key or "",
            webhook_secret=settings.lab_webhook_secret
        )
    elif settings.lab_provider == "mock":
        return MockLabProvider()
    else:
        raise ValueError(f"Unsupported lab provider: {settings.lab_provider}")


class LabService:
    """Service for managing lab experiments with database integration"""
    
    def __init__(self, provider: LabProvider, db_session=None):
        self.provider = provider
        self.db_session = db_session
    
    async def submit_experiment(
        self,
        design_id: str,
        experiment_type: str,
        specifications: Dict[str, Any],
        priority: str = "normal"
    ) -> str:
        """Submit experiment and store in database"""
        experiment = LabExperiment(
            design_id=design_id,
            experiment_type=experiment_type,
            specifications=specifications,
            priority=priority
        )
        
        # Submit to lab provider
        vendor_job_id = await self.provider.run_experiment(experiment)
        
        # Store in database
        if self.db_session:
            await self._store_experiment(experiment, vendor_job_id)
        
        return vendor_job_id
    
    async def _store_experiment(
        self,
        experiment: LabExperiment,
        vendor_job_id: str
    ) -> str:
        """Store experiment in database"""
        # TODO: Implement database storage
        logger.info("Storing experiment", vendor_job_id=vendor_job_id)
        return f"experiment_{vendor_job_id}"
    
    async def process_webhook(
        self,
        vendor: str,
        signature: str,
        body: bytes
    ) -> LabResult:
        """Process lab webhook and update database"""
        # Verify signature
        if not await self.provider.verify_webhook(signature, body):
            raise ValueError("Invalid webhook signature")
        
        # Parse payload
        payload = json.loads(body.decode())
        
        # Normalize to standard format
        result = await self.provider.normalize_webhook(payload)
        
        # Update database
        if self.db_session:
            await self._update_experiment_result(result)
        
        return result
    
    async def _update_experiment_result(self, result: LabResult) -> None:
        """Update experiment result in database"""
        # TODO: Implement database update
        logger.info("Updating experiment result", vendor_job_id=result.vendor_job_id)


def get_lab_service(settings, db_session=None) -> LabService:
    """Get lab service with appropriate provider"""
    provider = get_lab_provider(settings)
    return LabService(provider, db_session)



