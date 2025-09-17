"""
Safety service for biosecurity assessments
"""

from app.core.config import settings
from app.schemas.t2d import T2DOutput
from app.models import Design
import structlog

logger = structlog.get_logger()


class SafetyService:
    """Service for safety and biosecurity assessments"""
    
    def __init__(self):
        self.provider = self._get_provider()
    
    def _get_provider(self):
        """Get the configured safety provider"""
        if settings.safety_provider == "custom":
            # TODO: Initialize custom safety provider
            from packages.providers.src.adapters import CustomSafetyProvider
            return CustomSafetyProvider("/app/safety_rules.json")
        else:
            # Use mock provider for development
            from packages.providers.src.mocks import MockSafetyProvider
            return MockSafetyProvider()
    
    async def assess(self, t2d_output: T2DOutput) -> dict:
        """Assess T2D output for safety risks"""
        logger.info("Assessing T2D output for safety risks")
        
        try:
            result = await self.provider.assess(t2d_output)
            logger.info("Safety assessment completed", risk=result["risk"], flags=result["flags"])
            return result
        except Exception as e:
            logger.error("Error assessing safety", error=str(e))
            # Default to blocking on error for safety
            return {
                "risk": "block",
                "flags": ["Safety assessment failed"],
                "reasoning": f"Error during safety assessment: {str(e)}"
            }
    
    async def assess_design(self, design: Design) -> dict:
        """Assess a design for safety risks"""
        logger.info("Assessing design for safety risks", design_id=design.id)
        
        # Convert design to T2D format for assessment
        t2d_output = T2DOutput(
            project_id=design.project_id,
            intent={
                "target": design.target,
                "host": design.host,
                "constraints": design.constraints_json
            },
            designs=[{
                "design_id": design.id,
                "representation": "ABSTRACT_REFERENCE_ONLY",
                "features": [],
                "notes": ""
            }],
            simulations=[],
            risk={"biosecurity": "low", "flags": []},
            next_actions=[]
        )
        
        return await self.assess(t2d_output)



