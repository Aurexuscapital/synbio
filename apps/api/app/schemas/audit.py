"""
Audit and usage tracking schemas
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class AuditLogCreate(BaseModel):
    """Audit log creation schema"""
    actor: str
    action: str
    payload_json: Optional[Dict[str, Any]] = {}
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class AuditLogResponse(BaseModel):
    """Audit log response schema"""
    id: str
    actor: str
    action: str
    payload_json: Dict[str, Any]
    created_at: datetime
    ip_address: Optional[str]
    user_agent: Optional[str]

    class Config:
        from_attributes = True


class UsageCounterResponse(BaseModel):
    """Usage counter response schema"""
    id: str
    org_id: str
    t2d_calls: int
    sim_minutes: int
    experiments_dispatched: int
    storage_bytes: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True



