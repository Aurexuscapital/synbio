"""
Experiment flows for Prefect worker
"""

from prefect import flow, task
from sqlmodel import Session, select
from app.core.database import engine
from app.models import Experiment, Design, Result
from app.services.lab import LabService
from app.services.audit import AuditService
import structlog
from datetime import datetime
import asyncio

logger = structlog.get_logger()


@task
async def dispatch_experiment_task(experiment_id: str) -> dict:
    """Dispatch experiment to lab provider"""
    logger.info("Dispatching experiment", experiment_id=experiment_id)
    
    with Session(engine) as session:
        # Get experiment
        statement = select(Experiment).where(Experiment.id == experiment_id)
        experiment = session.exec(statement).first()
        
        if not experiment:
            raise ValueError(f"Experiment {experiment_id} not found")
        
        try:
            # Initialize lab service
            lab_service = LabService()
            
            # Generate protocol
            protocol = await lab_service.generate_protocol(experiment.design_id)
            
            # Dispatch to lab provider
            vendor_job_id = await lab_service.run_experiment(experiment.design_id, protocol)
            
            # Update experiment
            experiment.vendor_job_id = vendor_job_id
            experiment.status = "running"
            experiment.started_at = datetime.utcnow()
            
            session.add(experiment)
            session.commit()
            
            logger.info("Experiment dispatched", experiment_id=experiment_id, vendor_job_id=vendor_job_id)
            return {"vendor_job_id": vendor_job_id, "status": "dispatched"}
            
        except Exception as e:
            logger.error("Error dispatching experiment", experiment_id=experiment_id, error=str(e))
            experiment.status = "failed"
            session.add(experiment)
            session.commit()
            raise


@task
async def monitor_experiment_task(experiment_id: str) -> dict:
    """Monitor experiment progress"""
    logger.info("Monitoring experiment", experiment_id=experiment_id)
    
    with Session(engine) as session:
        # Get experiment
        statement = select(Experiment).where(Experiment.id == experiment_id)
        experiment = session.exec(statement).first()
        
        if not experiment:
            raise ValueError(f"Experiment {experiment_id} not found")
        
        if not experiment.vendor_job_id:
            raise ValueError(f"Experiment {experiment_id} has no vendor job ID")
        
        try:
            # Initialize lab service
            lab_service = LabService()
            
            # Get status from lab provider
            status = await lab_service.get_status(experiment.vendor_job_id)
            
            # Update experiment status
            if status["status"] == "completed":
                experiment.status = "completed"
                experiment.completed_at = datetime.utcnow()
            elif status["status"] == "failed":
                experiment.status = "failed"
                experiment.completed_at = datetime.utcnow()
            
            session.add(experiment)
            session.commit()
            
            logger.info("Experiment status updated", experiment_id=experiment_id, status=status["status"])
            return status
            
        except Exception as e:
            logger.error("Error monitoring experiment", experiment_id=experiment_id, error=str(e))
            raise


@task
async def process_experiment_results(experiment_id: str, results_data: dict) -> dict:
    """Process experiment results"""
    logger.info("Processing experiment results", experiment_id=experiment_id)
    
    with Session(engine) as session:
        # Get experiment
        statement = select(Experiment).where(Experiment.id == experiment_id)
        experiment = session.exec(statement).first()
        
        if not experiment:
            raise ValueError(f"Experiment {experiment_id} not found")
        
        try:
            # Create result
            result = Result(
                experiment_id=experiment_id,
                files_uri=results_data["files_uri"],
                metrics_json=results_data["metrics"],
                passed=results_data["passed"]
            )
            
            session.add(result)
            session.commit()
            session.refresh(result)
            
            logger.info("Experiment results processed", experiment_id=experiment_id, result_id=result.id)
            return {"result_id": result.id, "status": "processed"}
            
        except Exception as e:
            logger.error("Error processing results", experiment_id=experiment_id, error=str(e))
            raise


@flow
async def experiment_flow(design_id: str, lab_vendor: str, cost_cents: int = 0) -> dict:
    """Main experiment flow"""
    logger.info("Starting experiment flow", design_id=design_id, lab_vendor=lab_vendor)
    
    with Session(engine) as session:
        # Get design
        design_statement = select(Design).where(Design.id == design_id)
        design = session.exec(design_statement).first()
        
        if not design:
            raise ValueError(f"Design {design_id} not found")
        
        # Create experiment
        experiment = Experiment(
            design_id=design_id,
            lab_vendor=lab_vendor,
            cost_cents=cost_cents,
            status="pending"
        )
        
        session.add(experiment)
        session.commit()
        session.refresh(experiment)
        
        try:
            # Dispatch experiment
            dispatch_result = await dispatch_experiment_task(experiment.id)
            
            # Monitor experiment (simplified - in real implementation, this would be a long-running process)
            # For now, we'll just wait a bit and then check status
            await asyncio.sleep(5)  # Simulate processing time
            
            monitor_result = await monitor_experiment_task(experiment.id)
            
            # If completed, process results
            if monitor_result["status"] == "completed":
                # Mock results data - in real implementation, this would come from the lab provider
                results_data = {
                    "files_uri": f"s3://mock-bucket/results/{experiment.id}.zip",
                    "metrics": {
                        "success": True,
                        "yield": 0.75,
                        "purity": 0.95
                    },
                    "passed": True
                }
                
                process_result = await process_experiment_results(experiment.id, results_data)
            
            # Log audit event
            audit_service = AuditService()
            await audit_service.log_event(
                actor="system",
                action="experiment_flow_completed",
                payload={
                    "experiment_id": experiment.id,
                    "design_id": design_id,
                    "lab_vendor": lab_vendor,
                    "status": monitor_result["status"]
                }
            )
            
            logger.info("Experiment flow completed", experiment_id=experiment.id, status=monitor_result["status"])
            return {
                "experiment_id": experiment.id,
                "status": monitor_result["status"],
                "vendor_job_id": dispatch_result.get("vendor_job_id")
            }
            
        except Exception as e:
            logger.error("Experiment flow failed", experiment_id=experiment.id, error=str(e))
            experiment.status = "failed"
            session.add(experiment)
            session.commit()
            raise



