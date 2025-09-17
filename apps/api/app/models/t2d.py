"""
T2D (Text-to-Design) request model
"""

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, Dict, Any
from datetime import datetime
import uuid


class T2DRequest(SQLModel, table=True):
    """T2D request model for text-to-design processing"""
    __tablename__ = "t2d_requests"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    org_id: str = Field(foreign_key="organizations.id")
    project_id: str = Field(foreign_key="projects.id")
    input_text: str  # User's biological goal description
    parsed_json: Optional[Dict[str, Any]] = None  # Parsed T2D output
    risk_level: str = Field(default="low")  # low, review, block
    flags: list = Field(default_factory=list)  # Risk flags
    status: str = Field(default="pending")  # pending, processing, completed, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    
    # Relationships
    organization: Optional["Organization"] = Relationship()
    project: Optional["Project"] = Relationship()



