"""
Simulation flows for Prefect worker
"""

from prefect import flow, task
from prefect.task_runners import ConcurrentTaskRunner
from sqlmodel import Session, select
from app.core.database import engine
from app.models import Simulation, Design
from app.services.structure import StructureService
from app.services.metabolic import MetabolicService
from app.services.audit import AuditService
import structlog
from datetime import datetime
from typing import List

logger = structlog.get_logger()


@task
async def run_structure_simulation(simulation_id: str) -> dict:
    """Run structure prediction simulation"""
    logger.info("Starting structure simulation", simulation_id=simulation_id)
    
    with Session(engine) as session:
        # Get simulation
        statement = select(Simulation).where(Simulation.id == simulation_id)
        simulation = session.exec(statement).first()
        
        if not simulation:
            raise ValueError(f"Simulation {simulation_id} not found")
        
        # Update status to running
        simulation.status = "running"
        session.add(simulation)
        session.commit()
        
        try:
            # Initialize structure service
            structure_service = StructureService()
            
            # Get design
            design_statement = select(Design).where(Design.id == simulation.design_id)
            design = session.exec(design_statement).first()
            
            if not design:
                raise ValueError(f"Design {simulation.design_id} not found")
            
            # Run structure prediction
            result = await structure_service.predict(
                design.target,  # Use target as sequence
                simulation.params_json
            )
            
            # Update simulation with results
            simulation.status = "completed"
            simulation.files_uri = result["files_uri"]
            simulation.metrics_json = result["metrics"]
            simulation.completed_at = datetime.utcnow()
            
            session.add(simulation)
            session.commit()
            
            logger.info("Structure simulation completed", simulation_id=simulation_id)
            return result
            
        except Exception as e:
            logger.error("Structure simulation failed", simulation_id=simulation_id, error=str(e))
            simulation.status = "failed"
            session.add(simulation)
            session.commit()
            raise


@task
async def run_metabolic_simulation(simulation_id: str) -> dict:
    """Run metabolic flux simulation"""
    logger.info("Starting metabolic simulation", simulation_id=simulation_id)
    
    with Session(engine) as session:
        # Get simulation
        statement = select(Simulation).where(Simulation.id == simulation_id)
        simulation = session.exec(statement).first()
        
        if not simulation:
            raise ValueError(f"Simulation {simulation_id} not found")
        
        # Update status to running
        simulation.status = "running"
        session.add(simulation)
        session.commit()
        
        try:
            # Initialize metabolic service
            metabolic_service = MetabolicService()
            
            # Get design
            design_statement = select(Design).where(Design.id == simulation.design_id)
            design = session.exec(design_statement).first()
            
            if not design:
                raise ValueError(f"Design {simulation.design_id} not found")
            
            # Run metabolic flux analysis
            result = await metabolic_service.flux(
                "default_model",  # TODO: Use actual model name
                simulation.params_json
            )
            
            # Update simulation with results
            simulation.status = "completed"
            simulation.files_uri = result["files_uri"]
            simulation.metrics_json = result["metrics"]
            simulation.completed_at = datetime.utcnow()
            
            session.add(simulation)
            session.commit()
            
            logger.info("Metabolic simulation completed", simulation_id=simulation_id)
            return result
            
        except Exception as e:
            logger.error("Metabolic simulation failed", simulation_id=simulation_id, error=str(e))
            simulation.status = "failed"
            session.add(simulation)
            session.commit()
            raise


@flow(task_runner=ConcurrentTaskRunner())
async def simulate_flow(design_id: str, kinds: List[str]) -> dict:
    """Main simulation flow"""
    logger.info("Starting simulation flow", design_id=design_id, kinds=kinds)
    
    with Session(engine) as session:
        # Get design
        design_statement = select(Design).where(Design.id == design_id)
        design = session.exec(design_statement).first()
        
        if not design:
            raise ValueError(f"Design {design_id} not found")
        
        # Create simulations
        simulation_ids = []
        for kind in kinds:
            simulation = Simulation(
                design_id=design_id,
                kind=kind,
                params_json={},
                status="pending"
            )
            session.add(simulation)
            session.commit()
            session.refresh(simulation)
            simulation_ids.append(simulation.id)
        
        # Run simulations concurrently
        tasks = []
        for simulation_id in simulation_ids:
            simulation = session.exec(select(Simulation).where(Simulation.id == simulation_id)).first()
            if simulation.kind == "structure":
                tasks.append(run_structure_simulation(simulation_id))
            elif simulation.kind == "flux":
                tasks.append(run_metabolic_simulation(simulation_id))
        
        # Wait for all simulations to complete
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Log audit event
        audit_service = AuditService()
        await audit_service.log_event(
            actor="system",
            action="simulation_flow_completed",
            payload={
                "design_id": design_id,
                "simulation_ids": simulation_ids,
                "results": [str(r) for r in results]
            }
        )
        
        logger.info("Simulation flow completed", design_id=design_id, results=len(results))
        return {"simulation_ids": simulation_ids, "results": results}


# Import asyncio for gather
import asyncio



