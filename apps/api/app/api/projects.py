"""
Project management routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List
from app.core.database import get_session
from app.models import Project, Organization
from app.schemas import ProjectCreate, ProjectResponse, ProjectUpdate
import structlog

logger = structlog.get_logger()
router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("/", response_model=ProjectResponse)
async def create_project(
    project: ProjectCreate,
    org_id: str = "mock-org-id",  # TODO: Get from auth
    session: Session = Depends(get_session)
):
    """Create a new project"""
    logger.info("Creating project", name=project.name, org_id=org_id)
    
    # Create project
    db_project = Project(
        org_id=org_id,
        name=project.name,
        description=project.description
    )
    
    session.add(db_project)
    session.commit()
    session.refresh(db_project)
    
    logger.info("Project created", project_id=db_project.id)
    return db_project


@router.get("/", response_model=List[ProjectResponse])
async def list_projects(
    org_id: str = "mock-org-id",  # TODO: Get from auth
    session: Session = Depends(get_session)
):
    """List all projects for an organization"""
    logger.info("Listing projects", org_id=org_id)
    
    statement = select(Project).where(Project.org_id == org_id)
    projects = session.exec(statement).all()
    
    return projects


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    org_id: str = "mock-org-id",  # TODO: Get from auth
    session: Session = Depends(get_session)
):
    """Get a specific project"""
    logger.info("Getting project", project_id=project_id, org_id=org_id)
    
    statement = select(Project).where(
        Project.id == project_id,
        Project.org_id == org_id
    )
    project = session.exec(statement).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    project_update: ProjectUpdate,
    org_id: str = "mock-org-id",  # TODO: Get from auth
    session: Session = Depends(get_session)
):
    """Update a project"""
    logger.info("Updating project", project_id=project_id, org_id=org_id)
    
    statement = select(Project).where(
        Project.id == project_id,
        Project.org_id == org_id
    )
    project = session.exec(statement).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Update fields
    if project_update.name is not None:
        project.name = project_update.name
    if project_update.description is not None:
        project.description = project_update.description
    
    session.add(project)
    session.commit()
    session.refresh(project)
    
    logger.info("Project updated", project_id=project_id)
    return project


@router.delete("/{project_id}")
async def delete_project(
    project_id: str,
    org_id: str = "mock-org-id",  # TODO: Get from auth
    session: Session = Depends(get_session)
):
    """Delete a project"""
    logger.info("Deleting project", project_id=project_id, org_id=org_id)
    
    statement = select(Project).where(
        Project.id == project_id,
        Project.org_id == org_id
    )
    project = session.exec(statement).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    session.delete(project)
    session.commit()
    
    logger.info("Project deleted", project_id=project_id)
    return {"message": "Project deleted successfully"}



