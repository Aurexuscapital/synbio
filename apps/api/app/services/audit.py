"""
Audit service for logging and compliance
"""

from app.core.database import get_session
from app.models import AuditLog
from sqlmodel import Session
import structlog
from datetime import datetime

logger = structlog.get_logger()


class AuditService:
    """Service for audit logging and compliance"""
    
    async def log_event(
        self,
        actor: str,
        action: str,
        payload: dict = None,
        ip_address: str = None,
        user_agent: str = None
    ):
        """Log an audit event"""
        logger.info("Logging audit event", actor=actor, action=action)
        
        try:
            # Get database session
            session = next(get_session())
            
            # Create audit log entry
            audit_log = AuditLog(
                actor=actor,
                action=action,
                payload_json=payload or {},
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            session.add(audit_log)
            session.commit()
            
            logger.info("Audit event logged", audit_id=audit_log.id)
            
        except Exception as e:
            logger.error("Error logging audit event", error=str(e), actor=actor, action=action)
            # Don't raise exception to avoid breaking the main flow
    
    async def log_t2d_request(self, request_id: str, user_id: str, input_text: str):
        """Log T2D request"""
        await self.log_event(
            actor=user_id,
            action="t2d_request",
            payload={
                "request_id": request_id,
                "input_length": len(input_text),
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    async def log_simulation_started(self, simulation_id: str, design_id: str, user_id: str):
        """Log simulation start"""
        await self.log_event(
            actor=user_id,
            action="simulation_started",
            payload={
                "simulation_id": simulation_id,
                "design_id": design_id,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    async def log_experiment_dispatched(self, experiment_id: str, design_id: str, user_id: str):
        """Log experiment dispatch"""
        await self.log_event(
            actor=user_id,
            action="experiment_dispatched",
            payload={
                "experiment_id": experiment_id,
                "design_id": design_id,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    async def log_safety_review(self, request_id: str, risk_level: str, flags: list, reviewer_id: str):
        """Log safety review"""
        await self.log_event(
            actor=reviewer_id,
            action="safety_review",
            payload={
                "request_id": request_id,
                "risk_level": risk_level,
                "flags": flags,
                "timestamp": datetime.utcnow().isoformat()
            }
        )



