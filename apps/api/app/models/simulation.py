"""
Simulation model for in-silico experiments
"""

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, Dict, Any
from datetime import datetime
import uuid


class Simulation(SQLModel, table=True):
    """Simulation model for in-silico experiments"""
    __tablename__ = "simulations"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    design_id: str = Field(foreign_key="designs.id")
    kind: str  # structure, flux, docking, stability, expression
    params_json: Dict[str, Any] = Field(default_factory=dict)
    status: str = Field(default="pending")  # pending, running, completed, failed, cancelled
    files_uri: Optional[str] = None  # S3 URI for result files
    metrics_json: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    
    # Relationships
    design: Optional["Design"] = Relationship(back_populates="simulations")



