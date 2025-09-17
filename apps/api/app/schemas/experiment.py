"""
Experiment and result schemas
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class ExperimentCreate(BaseModel):
    """Experiment creation schema"""
    design_id: str
    lab_vendor: str  # mock, ecl, strateos, custom
    cost_cents: int = 0


class ExperimentUpdate(BaseModel):
    """Experiment update schema"""
    status: Optional[str] = None
    vendor_job_id: Optional[str] = None


class ExperimentResponse(BaseModel):
    """Experiment response schema"""
    id: str
    design_id: str
    lab_vendor: str
    status: str
    cost_cents: int
    vendor_job_id: Optional[str]
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class ResultCreate(BaseModel):
    """Result creation schema"""
    experiment_id: str
    files_uri: str
    metrics_json: Dict[str, Any]
    passed: bool


class ResultResponse(BaseModel):
    """Result response schema"""
    id: str
    experiment_id: str
    files_uri: str
    metrics_json: Dict[str, Any]
    passed: bool
    created_at: datetime

    class Config:
        from_attributes = True



