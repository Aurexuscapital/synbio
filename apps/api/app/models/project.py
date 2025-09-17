"""
Project model
"""

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
import uuid


class Project(SQLModel, table=True):
    """Project model"""
    __tablename__ = "projects"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    org_id: str = Field(foreign_key="organizations.id")
    name: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    organization: Optional["Organization"] = Relationship(back_populates="projects")
    designs: List["Design"] = Relationship(back_populates="project")



