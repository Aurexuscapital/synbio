"""
Audit and usage tracking models
"""

from sqlmodel import SQLModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
import uuid


class AuditLog(SQLModel, table=True):
    """Audit log model for compliance and tracking"""
    __tablename__ = "audit_logs"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    actor: str  # User ID or system identifier
    action: str  # t2d_request, t2d_approved, simulation_started, etc.
    payload_json: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class UsageCounter(SQLModel, table=True):
    """Usage counter model for billing and tracking"""
    __tablename__ = "usage_counters"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    org_id: str = Field(foreign_key="organizations.id")
    t2d_calls: int = Field(default=0)
    sim_minutes: int = Field(default=0)
    experiments_dispatched: int = Field(default=0)
    storage_bytes: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)



