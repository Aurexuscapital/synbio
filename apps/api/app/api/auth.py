"""
Authentication routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select
from app.core.database import get_session
from app.models import User
from app.schemas import UserResponse
import structlog

logger = structlog.get_logger()
router = APIRouter(prefix="/auth", tags=["auth"])
security = HTTPBearer()


@router.post("/test")
async def test_auth(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
):
    """Test authentication endpoint"""
    # TODO: Implement proper JWT validation
    # For now, just return a mock user
    logger.info("Test auth endpoint called", token=credentials.credentials[:10] + "...")
    
    return {
        "message": "Authentication successful",
        "user": {
            "id": "mock-user-id",
            "email": "test@example.com",
            "name": "Test User"
        }
    }


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
):
    """Get current user information"""
    # TODO: Implement proper JWT validation and user lookup
    # For now, return a mock user
    logger.info("Get current user called", token=credentials.credentials[:10] + "...")
    
    # Mock user response
    return UserResponse(
        id="mock-user-id",
        email="test@example.com",
        name="Test User",
        is_active=True,
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z"
    )



