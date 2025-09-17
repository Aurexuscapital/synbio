"""
User and organization schemas
"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


class UserCreate(BaseModel):
    """User creation schema"""
    email: EmailStr
    name: str


class UserResponse(BaseModel):
    """User response schema"""
    id: str
    email: str
    name: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OrganizationCreate(BaseModel):
    """Organization creation schema"""
    name: str


class OrganizationResponse(BaseModel):
    """Organization response schema"""
    id: str
    name: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MembershipResponse(BaseModel):
    """Membership response schema"""
    id: str
    user_id: str
    org_id: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True



