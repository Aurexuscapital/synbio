"""
Experiment API endpoints with production lab providers
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import structlog
import uuid
from datetime import datetime, timezone

from app.core.settings import settings
from packages.providers.lab_provider import get_lab_service
from packages.providers.safety_provider import get_safety_provider

logger = structlog.get_logger()

router = APIRouter(prefix="/api/experiments", tags=["experiments"])


class ExperimentRequest(BaseModel):
    design_id: str
    experiment_type: str
    specifications: Dict[str, Any]
    priority: str = "normal"
    project_id: Optional[str] = None


class ExperimentResponse(BaseModel):
    experiment_id: str
    design_id: str
    vendor_job_id: str
    status: str  # "submitted", "running", "completed", "failed"
    estimated_duration_hours: Optional[int] = None
    cost_estimate: Optional[float] = None
    safety_approval_required: bool = False


class ExperimentService:
    """Service for experiment operations"""
    
    def __init__(self):
        self.lab_service = get_lab_service(settings)
        self.safety_provider = get_safety_provider(settings)
    
    async def submit_experiment(
        self,
        request: ExperimentRequest,
        background_tasks: BackgroundTasks
    ) -> ExperimentResponse:
        """Submit experiment to lab provider"""
        try:
            experiment_id = str(uuid.uuid4())
            
            # Safety assessment for experiment
            safety_result = await self.safety_provider.assess(
                str(request.specifications),
                context={
                    "project_id": request.project_id,
                    "experiment_type": request.experiment_type
                }
            )
            
            if safety_result.risk == "block":
                raise HTTPException(
                    status_code=400,
                    detail={
                        "error": "Experiment blocked by safety assessment",
                        "flags": safety_result.flags,
                        "reason": "High-risk experimental content detected"
                    }
                )
            
            # Submit to lab provider
            vendor_job_id = await self.lab_service.submit_experiment(
                design_id=request.design_id,
                experiment_type=request.experiment_type,
                specifications=request.specifications,
                priority=request.priority
            )
            
            # Log audit trail
            await self._log_experiment_audit(experiment_id, request, safety_result, vendor_job_id)
            
            return ExperimentResponse(
                experiment_id=experiment_id,
                design_id=request.design_id,
                vendor_job_id=vendor_job_id,
                status="submitted",
                estimated_duration_hours=self._estimate_duration(request),
                cost_estimate=self._estimate_cost(request),
                safety_approval_required=(safety_result.risk == "review")
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error("Experiment submission failed", error=str(e))
            raise HTTPException(status_code=500, detail="Experiment submission failed")
    
    def _estimate_duration(self, request: ExperimentRequest) -> int:
        """Estimate experiment duration in hours"""
        base_duration = {
            "protein_expression": 72,
            "protein_purification": 24,
            "activity_assay": 8,
            "stability_test": 168,  # 1 week
            "toxicity_test": 48
        }
        
        return base_duration.get(request.experiment_type, 48)
    
    def _estimate_cost(self, request: ExperimentRequest) -> float:
        """Estimate experiment cost"""
        base_cost = {
            "protein_expression": 500.0,
            "protein_purification": 200.0,
            "activity_assay": 100.0,
            "stability_test": 300.0,
            "toxicity_test": 800.0
        }
        
        cost = base_cost.get(request.experiment_type, 400.0)
        
        # Adjust based on complexity
        complexity = request.specifications.get("complexity_score", 5.0)
        if complexity > 8.0:
            cost *= 1.5
        elif complexity < 3.0:
            cost *= 0.8
        
        return round(cost, 2)
    
    async def _log_experiment_audit(
        self,
        experiment_id: str,
        request: ExperimentRequest,
        safety_result,
        vendor_job_id: str
    ) -> None:
        """Log experiment audit trail"""
        try:
            audit_entry = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "experiment_id": experiment_id,
                "design_id": request.design_id,
                "project_id": request.project_id,
                "vendor_job_id": vendor_job_id,
                "experiment_type": request.experiment_type,
                "safety_risk": safety_result.risk,
                "safety_flags": safety_result.flags,
                "priority": request.priority,
                "reviewer_id": None
            }
            
            logger.info("Experiment audit log", **audit_entry)
            
        except Exception as e:
            logger.warning("Failed to log experiment audit", error=str(e))


# Global service instance
experiment_service = ExperimentService()


@router.post("/submit", response_model=ExperimentResponse)
async def submit_experiment(
    request: ExperimentRequest,
    background_tasks: BackgroundTasks
):
    """
    Submit experiment to lab provider
    """
    return await experiment_service.submit_experiment(request, background_tasks)


@router.get("/{experiment_id}")
async def get_experiment(experiment_id: str):
    """
    Get experiment by ID
    """
    # TODO: Implement experiment retrieval from database
    raise HTTPException(status_code=501, detail="Experiment retrieval not implemented yet")


@router.get("/designs/{design_id}")
async def get_design_experiments(design_id: str):
    """
    Get all experiments for a design
    """
    # TODO: Implement design experiments retrieval
    raise HTTPException(status_code=501, detail="Design experiments retrieval not implemented yet")


@router.post("/{experiment_id}/cancel")
async def cancel_experiment(experiment_id: str):
    """
    Cancel a submitted experiment
    """
    # TODO: Implement experiment cancellation
    raise HTTPException(status_code=501, detail="Experiment cancellation not implemented yet")


@router.get("/types")
async def get_experiment_types():
    """
    Get available experiment types
    """
    return {
        "experiment_types": [
            {
                "type": "protein_expression",
                "name": "Protein Expression",
                "description": "Express target protein in host organism",
                "estimated_duration_hours": 72,
                "estimated_cost": 500.0,
                "safety_level": "BSL-1"
            },
            {
                "type": "protein_purification",
                "name": "Protein Purification",
                "description": "Purify expressed protein to high purity",
                "estimated_duration_hours": 24,
                "estimated_cost": 200.0,
                "safety_level": "BSL-1"
            },
            {
                "type": "activity_assay",
                "name": "Activity Assay",
                "description": "Test protein activity and functionality",
                "estimated_duration_hours": 8,
                "estimated_cost": 100.0,
                "safety_level": "BSL-1"
            },
            {
                "type": "stability_test",
                "name": "Stability Test",
                "description": "Test protein stability over time",
                "estimated_duration_hours": 168,
                "estimated_cost": 300.0,
                "safety_level": "BSL-1"
            },
            {
                "type": "toxicity_test",
                "name": "Toxicity Test",
                "description": "Test protein toxicity in cell culture",
                "estimated_duration_hours": 48,
                "estimated_cost": 800.0,
                "safety_level": "BSL-2"
            }
        ]
    }



