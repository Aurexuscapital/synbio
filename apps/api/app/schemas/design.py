"""
Design schemas
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class DesignCreate(BaseModel):
    """Design creation schema"""
    project_id: str
    target: str
    host: str
    constraints_json: Optional[Dict[str, Any]] = {}


class DesignUpdate(BaseModel):
    """Design update schema"""
    target: Optional[str] = None
    host: Optional[str] = None
    constraints_json: Optional[Dict[str, Any]] = None
    status: Optional[str] = None


class DesignResponse(BaseModel):
    """Design response schema"""
    id: str
    project_id: str
    target: str
    host: str
    constraints_json: Dict[str, Any]
    version: int
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True



