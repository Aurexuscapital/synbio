"""
Results API endpoints for experiment and simulation results
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import structlog
from datetime import datetime, timezone

from app.core.settings import settings
from packages.providers.llm_provider import get_llm_provider

logger = structlog.get_logger()

router = APIRouter(prefix="/api/results", tags=["results"])


class ResultSummary(BaseModel):
    result_id: str
    design_id: str
    result_type: str  # "experiment", "simulation"
    status: str
    summary: str
    metrics: Dict[str, Any]
    files_uri: List[str]
    created_at: str
    completed_at: Optional[str] = None


class LineageNode(BaseModel):
    node_id: str
    node_type: str  # "design", "simulation", "experiment", "result"
    title: str
    status: str
    created_at: str
    metadata: Dict[str, Any]


class LineageEdge(BaseModel):
    source_id: str
    target_id: str
    relationship: str  # "generates", "simulates", "validates"


class LineageResponse(BaseModel):
    nodes: List[LineageNode]
    edges: List[LineageEdge]


class ResultsService:
    """Service for results management"""
    
    def __init__(self):
        self.llm_provider = get_llm_provider(settings)
    
    async def get_result(self, result_id: str) -> ResultSummary:
        """Get result by ID"""
        # TODO: Implement database retrieval
        # For now, return mock data
        return ResultSummary(
            result_id=result_id,
            design_id="design_123",
            result_type="experiment",
            status="completed",
            summary="Mock result summary",
            metrics={"yield": 85.2, "purity": 95.1},
            files_uri=["s3://bucket/result1.csv", "s3://bucket/result2.pdf"],
            created_at=datetime.now(timezone.utc).isoformat(),
            completed_at=datetime.now(timezone.utc).isoformat()
        )
    
    async def get_design_lineage(self, design_id: str) -> LineageResponse:
        """Get lineage graph for a design"""
        # TODO: Implement database retrieval
        # For now, return mock lineage
        nodes = [
            LineageNode(
                node_id=design_id,
                node_type="design",
                title="Insulin Production Design",
                status="completed",
                created_at=datetime.now(timezone.utc).isoformat(),
                metadata={"complexity_score": 7.2, "safety_level": "BSL-1"}
            ),
            LineageNode(
                node_id="sim_123",
                node_type="simulation",
                title="Structure Prediction",
                status="completed",
                created_at=datetime.now(timezone.utc).isoformat(),
                metadata={"confidence": 0.85, "provider": "esmfold"}
            ),
            LineageNode(
                node_id="exp_456",
                node_type="experiment",
                title="Protein Expression",
                status="completed",
                created_at=datetime.now(timezone.utc).isoformat(),
                metadata={"vendor": "ecl", "duration_hours": 72}
            )
        ]
        
        edges = [
            LineageEdge(
                source_id=design_id,
                target_id="sim_123",
                relationship="generates"
            ),
            LineageEdge(
                source_id=design_id,
                target_id="exp_456",
                relationship="generates"
            ),
            LineageEdge(
                source_id="sim_123",
                target_id="exp_456",
                relationship="validates"
            )
        ]
        
        return LineageResponse(nodes=nodes, edges=edges)
    
    async def summarize_results(self, result_ids: List[str]) -> str:
        """Generate AI summary of multiple results"""
        try:
            # Collect result data
            results_data = []
            for result_id in result_ids:
                result = await self.get_result(result_id)
                results_data.append({
                    "result_id": result.result_id,
                    "result_type": result.result_type,
                    "status": result.status,
                    "metrics": result.metrics,
                    "summary": result.summary
                })
            
            # Generate AI summary
            summary = await self.llm_provider.summarize_results({
                "results": results_data,
                "total_results": len(results_data)
            })
            
            return summary
            
        except Exception as e:
            logger.error("Result summarization failed", error=str(e))
            return "Unable to generate summary at this time"


# Global service instance
results_service = ResultsService()


@router.get("/{result_id}", response_model=ResultSummary)
async def get_result(result_id: str):
    """
    Get result by ID
    """
    return await results_service.get_result(result_id)


@router.get("/designs/{design_id}/lineage", response_model=LineageResponse)
async def get_design_lineage(design_id: str):
    """
    Get lineage graph for a design
    """
    return await results_service.get_design_lineage(design_id)


@router.post("/summarize")
async def summarize_results(result_ids: List[str]):
    """
    Generate AI summary of multiple results
    """
    summary = await results_service.summarize_results(result_ids)
    return {
        "summary": summary,
        "result_ids": result_ids,
        "generated_at": datetime.now(timezone.utc).isoformat()
    }


@router.get("/designs/{design_id}")
async def get_design_results(design_id: str):
    """
    Get all results for a design
    """
    # TODO: Implement design results retrieval
    raise HTTPException(status_code=501, detail="Design results retrieval not implemented yet")


@router.get("/types")
async def get_result_types():
    """
    Get available result types
    """
    return {
        "result_types": [
            {
                "type": "experiment",
                "name": "Experiment Result",
                "description": "Results from wet-lab experiments",
                "common_metrics": ["yield", "purity", "activity", "stability"]
            },
            {
                "type": "simulation",
                "name": "Simulation Result",
                "description": "Results from computational simulations",
                "common_metrics": ["confidence", "accuracy", "performance"]
            }
        ]
    }



