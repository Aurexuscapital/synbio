"""
Simulation schemas
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class SimulationCreate(BaseModel):
    """Simulation creation schema"""
    design_id: str
    kind: str  # structure, flux, docking, stability, expression
    params_json: Optional[Dict[str, Any]] = {}


class SimulationResponse(BaseModel):
    """Simulation response schema"""
    id: str
    design_id: str
    kind: str
    params_json: Dict[str, Any]
    status: str
    files_uri: Optional[str]
    metrics_json: Optional[Dict[str, Any]]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class SimulationResult(BaseModel):
    """Simulation result schema"""
    simulation_id: str
    files_uri: str
    metrics_json: Dict[str, Any]
    status: str
    completed_at: datetime



