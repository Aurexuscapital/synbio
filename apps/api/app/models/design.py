"""
Design model for biological designs
"""

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid


class Design(SQLModel, table=True):
    """Design model for biological designs"""
    __tablename__ = "designs"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    project_id: str = Field(foreign_key="projects.id")
    target: str  # Biological target or function
    host: str    # Host organism
    constraints_json: Dict[str, Any] = Field(default_factory=dict)
    version: int = Field(default=1)
    status: str = Field(default="draft")  # draft, validated, simulating, simulated, experimenting, completed, failed, archived
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    project: Optional["Project"] = Relationship(back_populates="designs")
    simulations: List["Simulation"] = Relationship(back_populates="design")
    experiments: List["Experiment"] = Relationship(back_populates="design")



