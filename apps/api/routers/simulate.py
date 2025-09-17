from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import sys
sys.path.append('../../packages')
from providers.structure_provider import StructureProvider
from providers.metabolic_provider import MetabolicProvider
import structlog
import uuid

logger = structlog.get_logger()

router = APIRouter(prefix="/simulate", tags=["simulate"])
sp = StructureProvider()
mp = MetabolicProvider()

class SimIn(BaseModel):
    sequence: str
    gem: str = "yeastGEM"
    conditions: dict = {}

@router.post("")
def simulate(payload: SimIn):
    logger.info("Starting simulation", sequence_length=len(payload.sequence), gem=payload.gem)
    
    try:
        # Run structure prediction
        struct = sp.predict(payload.sequence)
        logger.info("Structure prediction completed", pdb_uri=struct.get("pdb_uri"))
        
        # Run metabolic analysis
        flux = mp.flux(payload.gem, payload.conditions)
        logger.info("Metabolic analysis completed", objective_value=flux.get("objective_value"))
        
        # Return combined results
        return {
            "structure": struct, 
            "flux": flux,
            "simulation_id": f"sim_{uuid.uuid4().hex[:8]}"
        }
    except Exception as e:
        logger.error("Simulation failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")
