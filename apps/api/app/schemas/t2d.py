"""
T2D (Text-to-Design) schemas
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime


class T2DRequest(BaseModel):
    """T2D request schema"""
    input_text: str
    project_id: str
    override_safety: bool = False


class T2DIntent(BaseModel):
    """T2D intent schema"""
    target: str
    host: str
    constraints: Dict[str, Any]


class T2DDesign(BaseModel):
    """T2D design schema"""
    design_id: str
    representation: str = "ABSTRACT_REFERENCE_ONLY"
    features: List[str]
    notes: str


class T2DSimulation(BaseModel):
    """T2D simulation schema"""
    type: str  # structure_check, metabolic_flux
    status: str  # pending, ready, running, completed, failed


class T2DRisk(BaseModel):
    """T2D risk schema"""
    biosecurity: str  # low, review, block
    flags: List[str]


class T2DOutput(BaseModel):
    """T2D output schema"""
    project_id: str
    intent: T2DIntent
    designs: List[T2DDesign]
    simulations: List[T2DSimulation]
    risk: T2DRisk
    next_actions: List[str]


class T2DResponse(BaseModel):
    """T2D response schema"""
    id: str
    org_id: str
    project_id: str
    input_text: str
    parsed_json: Optional[Dict[str, Any]]
    risk_level: str
    flags: List[str]
    status: str
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True



