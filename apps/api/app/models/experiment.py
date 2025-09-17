"""
Experiment and Result models for wet-lab experiments
"""

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, Dict, Any
from datetime import datetime
import uuid


class Experiment(SQLModel, table=True):
    """Experiment model for wet-lab experiments"""
    __tablename__ = "experiments"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    design_id: str = Field(foreign_key="designs.id")
    lab_vendor: str  # mock, ecl, strateos, custom
    protocol_json: Dict[str, Any] = Field(default_factory=dict)  # Opaque protocol data
    status: str = Field(default="pending")  # pending, approved, running, completed, failed, cancelled
    cost_cents: int = Field(default=0)
    vendor_job_id: Optional[str] = None  # External vendor job ID
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Relationships
    design: Optional["Design"] = Relationship(back_populates="experiments")
    results: List["Result"] = Relationship(back_populates="experiment")


class Result(SQLModel, table=True):
    """Result model for experiment results"""
    __tablename__ = "results"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    experiment_id: str = Field(foreign_key="experiments.id")
    files_uri: str  # S3 URI for result files
    metrics_json: Dict[str, Any] = Field(default_factory=dict)
    passed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    experiment: Optional[Experiment] = Relationship(back_populates="results")



