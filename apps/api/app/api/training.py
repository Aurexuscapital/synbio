"""
AI Training API endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Any
import structlog

from app.services.ai_training import training_service, TrainingExample

logger = structlog.get_logger()

router = APIRouter(prefix="/api/training", tags=["ai-training"])

class TrainingRequest(BaseModel):
    goal: str
    design: Dict[str, Any]
    safety_assessment: Dict[str, Any]
    complexity_score: float
    success_rate: float

class TrainingResponse(BaseModel):
    status: str
    message: str
    model_version: str

@router.post("/add-example", response_model=TrainingResponse)
async def add_training_example(request: TrainingRequest):
    """
    Add a new training example to improve AI models
    """
    try:
        example = TrainingExample(
            goal=request.goal,
            design=request.design,
            safety_assessment=request.safety_assessment,
            complexity_score=request.complexity_score,
            success_rate=request.success_rate
        )
        
        training_service.add_training_example(example)
        
        logger.info("Training example added", goal=request.goal)
        
        return TrainingResponse(
            status="success",
            message="Training example added successfully",
            model_version="v1.0.0"
        )
        
    except Exception as e:
        logger.error("Error adding training example", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to add training example")

@router.get("/dataset/{agent_type}")
async def get_training_dataset(agent_type: str):
    """
    Get training dataset for a specific AI agent
    """
    try:
        dataset = training_service.get_training_dataset(agent_type)
        
        return {
            "agent_type": agent_type,
            "dataset_size": len(dataset),
            "examples": dataset
        }
        
    except Exception as e:
        logger.error("Error getting training dataset", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get training dataset")

@router.post("/train/{agent_type}")
async def train_model(agent_type: str):
    """
    Train a specific AI agent
    """
    try:
        dataset = training_service.get_training_dataset(agent_type)
        result = training_service.train_model(agent_type, dataset)
        
        logger.info("Model training completed", agent_type=agent_type)
        
        return result
        
    except Exception as e:
        logger.error("Error training model", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to train model")

@router.get("/status")
async def get_model_status():
    """
    Get status of all AI models
    """
    try:
        status = training_service.get_model_status()
        return status
        
    except Exception as e:
        logger.error("Error getting model status", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get model status")

@router.get("/examples")
async def get_training_examples():
    """
    Get example training data for different biological goals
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



