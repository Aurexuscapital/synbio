"""
Text-to-Design API endpoints with production providers
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel
from typing import Dict, Any, Optional
import structlog
import uuid
from datetime import datetime, timezone

from app.core.settings import settings
from packages.providers.llm_provider import get_llm_provider
from packages.providers.safety_provider import get_safety_provider
from packages.providers.embedding_provider import get_embedding_service
from packages.schemas.t2d import T2DOutput

logger = structlog.get_logger()

router = APIRouter(prefix="/api/t2d", tags=["text-to-design"])


class T2DRequest(BaseModel):
    goal: str
    context: str = ""
    project_id: Optional[str] = None


class T2DResponse(BaseModel):
    design_id: str
    design: T2DOutput
    safety_assessment: Dict[str, Any]
    recommendations: list[str]
    status: str


class T2DService:
    """Service for Text-to-Design operations"""
    
    def __init__(self):
        self.llm_provider = get_llm_provider(settings)
        self.safety_provider = get_safety_provider(settings)
        self.embedding_service = get_embedding_service(settings)
    
    async def generate_design(self, request: T2DRequest) -> T2DResponse:
        """Generate design with safety assessment"""
        try:
            design_id = str(uuid.uuid4())
            
            # Safety assessment first
            safety_result = await self.safety_provider.assess(
                request.goal,
                context={"project_id": request.project_id}
            )
            
            if safety_result.risk == "block":
                raise HTTPException(
                    status_code=400,
                    detail={
                        "error": "Content blocked by safety assessment",
                        "flags": safety_result.flags,
                        "reason": "High-risk biological content detected"
                    }
                )
            
            # Generate design using LLM
            design_data = await self.llm_provider.parse_t2d(request.goal)
            design = T2DOutput(**design_data)
            
            # Generate recommendations
            recommendations = await self._generate_recommendations(design, safety_result)
            
            # Store embeddings for search
            await self._store_embeddings(design_id, request.goal, design)
            
            # Log audit trail
            await self._log_audit(design_id, request, safety_result)
            
            return T2DResponse(
                design_id=design_id,
                design=design,
                safety_assessment={
                    "risk": safety_result.risk,
                    "flags": safety_result.flags,
                    "confidence": safety_result.confidence,
                    "details": safety_result.details
                },
                recommendations=recommendations,
                status="completed" if safety_result.risk == "low" else "review_required"
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error("T2D generation failed", error=str(e))
            raise HTTPException(status_code=500, detail="Design generation failed")
    
    async def _generate_recommendations(
        self,
        design: T2DOutput,
        safety_result
    ) -> list[str]:
        """Generate recommendations based on design and safety"""
        recommendations = []
        
        # Safety-based recommendations
        if safety_result.risk == "review":
            recommendations.append("Manual safety review required before proceeding")
        
        if "toxicity" in str(safety_result.flags).lower():
            recommendations.append("Consider additional toxicity testing")
        
        # Design-based recommendations
        if design.complexity_score > 8.0:
            recommendations.append("High complexity design - consider breaking into smaller steps")
        
        if design.safety_level == "BSL-2":
            recommendations.append("BSL-2 containment required - ensure proper facilities")
        
        if design.estimated_yield and "mg/L" in design.estimated_yield:
            yield_value = float(design.estimated_yield.split()[0])
            if yield_value < 10:
                recommendations.append("Low estimated yield - consider optimization")
        
        # Host organism recommendations
        if design.host_organism.lower() == "e. coli":
            recommendations.append("E. coli expression - consider codon optimization")
        elif design.host_organism.lower() == "yeast":
            recommendations.append("Yeast expression - check glycosylation requirements")
        
        return recommendations
    
    async def _store_embeddings(
        self,
        design_id: str,
        goal: str,
        design: T2DOutput
    ) -> None:
        """Store embeddings for search and similarity"""
        try:
            texts = [
                goal,
                design.target_protein,
                f"{design.host_organism} {design.expression_system}",
                " ".join(design.design_notes)
            ]
            
            await self.embedding_service.get_or_create_embeddings(
                texts=texts,
                content_type="t2d_design",
                content_id=design_id
            )
            
        except Exception as e:
            logger.warning("Failed to store embeddings", error=str(e))
    
    async def _log_audit(
        self,
        design_id: str,
        request: T2DRequest,
        safety_result
    ) -> None:
        """Log audit trail"""
        try:
            audit_entry = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "design_id": design_id,
                "project_id": request.project_id,
                "goal": request.goal,
                "safety_risk": safety_result.risk,
                "safety_flags": safety_result.flags,
                "model_version": "v1.0.0",
                "reviewer_id": None
            }
            
            logger.info("T2D audit log", **audit_entry)
            
        except Exception as e:
            logger.warning("Failed to log audit", error=str(e))


# Global service instance
t2d_service = T2DService()


@router.post("/generate", response_model=T2DResponse)
async def generate_design(request: T2DRequest):
    """
    Generate a biological design from text description with safety assessment
    """
    return await t2d_service.generate_design(request)


@router.get("/examples")
async def get_examples():
    """
    Get example biological goals for users
    """
    return {
        "examples": [
            {
                "goal": "Create a protein that produces insulin for diabetes treatment",
                "category": "Therapeutic",
                "complexity": "Medium",
                "expected_yield": "50-100 mg/L",
                "safety_level": "BSL-1"
            },
            {
                "goal": "Design an enzyme that breaks down plastic waste",
                "category": "Environmental",
                "complexity": "High",
                "expected_yield": "20-50 mg/L",
                "safety_level": "BSL-1"
            },
            {
                "goal": "Make a protein that glows green under UV light",
                "category": "Research",
                "complexity": "Low",
                "expected_yield": "100-200 mg/L",
                "safety_level": "BSL-1"
            },
            {
                "goal": "Create a protein that produces vitamin B12",
                "category": "Nutritional",
                "complexity": "Medium",
                "expected_yield": "30-80 mg/L",
                "safety_level": "BSL-1"
            },
            {
                "goal": "Design an enzyme that converts CO2 to useful chemicals",
                "category": "Climate",
                "complexity": "High",
                "expected_yield": "10-30 mg/L",
                "safety_level": "BSL-2"
            }
        ]
    }


@router.get("/designs/{design_id}")
async def get_design(design_id: str):
    """
    Get design by ID (placeholder for future implementation)
    """
    # TODO: Implement design retrieval from database
    raise HTTPException(status_code=501, detail="Design retrieval not implemented yet")


@router.post("/designs/{design_id}/review")
async def review_design(design_id: str, approved: bool, reviewer_id: str):
    """
    Review design for safety approval (placeholder for future implementation)
    """
    # TODO: Implement design review workflow
    raise HTTPException(status_code=501, detail="Design review not implemented yet")



