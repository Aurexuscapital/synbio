"""
Experiment management routes
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlmodel import Session, select
from typing import List
from app.core.database import get_session
from app.models import Experiment, Design, Result
from app.schemas import ExperimentCreate, ExperimentResponse, ExperimentUpdate, ResultCreate, ResultResponse
from app.services.lab import LabService
from app.services.safety import SafetyService
from app.services.audit import AuditService
import structlog
import uuid
from datetime import datetime

logger = structlog.get_logger()
router = APIRouter(prefix="/experiments", tags=["experiments"])


@router.post("/", response_model=ExperimentResponse)
async def create_experiment(
    experiment: ExperimentCreate,
    background_tasks: BackgroundTasks,
    org_id: str = "mock-org-id",  # TODO: Get from auth
    session: Session = Depends(get_session)
):
    """Create a new experiment"""
    logger.info("Creating experiment", design_id=experiment.design_id, org_id=org_id)
    
    # Verify design exists and belongs to org
    design_statement = select(Design).join(Project).where(
        Design.id == experiment.design_id,
        Project.org_id == org_id
    )
    design = session.exec(design_statement).first()
    
    if not design:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Design not found"
        )
    
    # Safety check
    safety_service = SafetyService()
    safety_assessment = await safety_service.assess_design(design)
    
    if safety_assessment["risk"] == "block":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Experiment blocked due to safety concerns: {', '.join(safety_assessment['flags'])}"
        )
    
    # Create experiment
    db_experiment = Experiment(
        design_id=experiment.design_id,
        lab_vendor=experiment.lab_vendor,
        cost_cents=experiment.cost_cents,
        status="pending"
    )
    
    session.add(db_experiment)
    session.commit()
    session.refresh(db_experiment)
    
    # Dispatch experiment in background
    background_tasks.add_task(dispatch_experiment, db_experiment.id, session)
    
    logger.info("Experiment created", experiment_id=db_experiment.id)
    return db_experiment


async def dispatch_experiment(experiment_id: str, session: Session):
    """Dispatch experiment to lab provider"""
    logger.info("Dispatching experiment", experiment_id=experiment_id)
    
    try:
        # Get the experiment
        statement = select(Experiment).where(Experiment.id == experiment_id)
        experiment = session.exec(statement).first()
        
        if not experiment:
            logger.error("Experiment not found", experiment_id=experiment_id)
            return
        
        # Initialize services
        lab_service = LabService()
        audit_service = AuditService()
        
        # Generate opaque protocol (not exposed to users)
        protocol = await lab_service.generate_protocol(experiment.design_id)
        
        # Dispatch to lab provider
        logger.info("Dispatching to lab provider", experiment_id=experiment_id, vendor=experiment.lab_vendor)
        vendor_job_id = await lab_service.run_experiment(experiment.design_id, protocol)
        
        # Update experiment
        experiment.vendor_job_id = vendor_job_id
        experiment.status = "running"
        experiment.started_at = datetime.utcnow()
        session.add(experiment)
        session.commit()
        
        # Log audit event
        await audit_service.log_event(
            actor="system",
            action="experiment_dispatched",
            payload={"experiment_id": experiment_id, "vendor_job_id": vendor_job_id}
        )
        
        logger.info("Experiment dispatched", experiment_id=experiment_id, vendor_job_id=vendor_job_id)
        
    except Exception as e:
        logger.error("Error dispatching experiment", experiment_id=experiment_id, error=str(e))
        
        # Update experiment status to failed
        experiment.status = "failed"
        session.add(experiment)
        session.commit()


@router.get("/", response_model=List[ExperimentResponse])
async def list_experiments(
    design_id: str = None,
    org_id: str = "mock-org-id",  # TODO: Get from auth
    session: Session = Depends(get_session)
):
    """List experiments for an organization or design"""
    logger.info("Listing experiments", design_id=design_id, org_id=org_id)
    
    statement = select(Experiment).join(Design).join(Project).where(Project.org_id == org_id)
    
    if design_id:
        statement = statement.where(Experiment.design_id == design_id)
    
    experiments = session.exec(statement).all()
    return experiments


@router.get("/{experiment_id}", response_model=ExperimentResponse)
async def get_experiment(
    experiment_id: str,
    org_id: str = "mock-org-id",  # TODO: Get from auth
    session: Session = Depends(get_session)
):
    """Get a specific experiment"""
    logger.info("Getting experiment", experiment_id=experiment_id, org_id=org_id)
    
    statement = select(Experiment).join(Design).join(Project).where(
        Experiment.id == experiment_id,
        Project.org_id == org_id
    )
    experiment = session.exec(statement).first()
    
    if not experiment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Experiment not found"
        )
    
    return experiment


@router.post("/webhooks/{vendor}")
async def handle_lab_webhook(
    vendor: str,
    payload: dict,
    session: Session = Depends(get_session)
):
    """Handle webhook from lab provider"""
    logger.info("Received lab webhook", vendor=vendor)
    
    try:
        # Initialize services
        lab_service = LabService()
        audit_service = AuditService()
        
        # Parse webhook payload
        webhook_data = await lab_service.parse_webhook(vendor, payload)
        
        # Find experiment by vendor job ID
        statement = select(Experiment).where(Experiment.vendor_job_id == webhook_data["jobId"])
        experiment = session.exec(statement).first()
        
        if not experiment:
            logger.error("Experiment not found for webhook", vendor_job_id=webhook_data["jobId"])
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Experiment not found"
            )
        
        # Update experiment status
        if webhook_data["status"] == "completed":
            experiment.status = "completed"
            experiment.completed_at = datetime.utcnow()
        elif webhook_data["status"] == "failed":
            experiment.status = "failed"
            experiment.completed_at = datetime.utcnow()
        
        session.add(experiment)
        
        # Create result if completed
        if webhook_data["status"] == "completed" and webhook_data.get("results"):
            result = Result(
                experiment_id=experiment.id,
                files_uri=webhook_data["results"]["files_uri"],
                metrics_json=webhook_data["results"]["metrics"],
                passed=webhook_data["results"]["passed"]
            )
            session.add(result)
        
        session.commit()
        
        # Log audit event
        await audit_service.log_event(
            actor="system",
            action="experiment_webhook_received",
            payload={"experiment_id": experiment.id, "vendor": vendor, "status": webhook_data["status"]}
        )
        
        logger.info("Webhook processed", experiment_id=experiment.id, status=webhook_data["status"])
        return {"message": "Webhook processed successfully"}
        
    except Exception as e:
        logger.error("Error processing webhook", vendor=vendor, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing webhook"
        )


@router.get("/{experiment_id}/results", response_model=List[ResultResponse])
async def get_experiment_results(
    experiment_id: str,
    org_id: str = "mock-org-id",  # TODO: Get from auth
    session: Session = Depends(get_session)
):
    """Get results for an experiment"""
    logger.info("Getting experiment results", experiment_id=experiment_id, org_id=org_id)
    
    # Verify experiment belongs to org
    experiment_statement = select(Experiment).join(Design).join(Project).where(
        Experiment.id == experiment_id,
        Project.org_id == org_id
    )
    experiment = session.exec(experiment_statement).first()
    
    if not experiment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Experiment not found"
        )
    
    # Get results
    statement = select(Result).where(Result.experiment_id == experiment_id)
    results = session.exec(statement).all()
    
    return results



