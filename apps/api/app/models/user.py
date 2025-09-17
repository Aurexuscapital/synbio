"""
User and organization models
"""

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
import uuid


class User(SQLModel, table=True):
    """User model"""
    __tablename__ = "users"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    email: str = Field(unique=True, index=True)
    name: str
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    memberships: List["Membership"] = Relationship(back_populates="user")


class Organization(SQLModel, table=True):
    """Organization model"""
    __tablename__ = "organizations"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    memberships: List["Membership"] = Relationship(back_populates="organization")
    projects: List["Project"] = Relationship(back_populates="organization")


class Membership(SQLModel, table=True):
    """User-Organization membership model"""
    __tablename__ = "memberships"
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    user_id: str = Field(foreign_key="users.id")
    org_id: str = Field(foreign_key="organizations.id")
    role: str = Field(default="member")  # member, admin, owner
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    user: Optional[User] = Relationship(back_populates="memberships")
    organization: Optional[Organization] = Relationship(back_populates="memberships")



