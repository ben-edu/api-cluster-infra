import uuid

from fastapi import APIRouter, HTTPException
from sqlmodel import Session

from app.api.deps import SessionDep
from app.project_memory_models import Project, ProjectCreate, ProjectPublic, ProjectsPublic
from app import crud

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("/", response_model=ProjectsPublic)
def read_projects(session: SessionDep) -> ProjectsPublic:
    projects = crud.get_projects(session=session)
    return ProjectsPublic(
        data=[ProjectPublic.model_validate(project) for project in projects],
        count=len(projects),
    )


@router.get("/{project_id}", response_model=ProjectPublic)
def read_project(project_id: uuid.UUID, session: SessionDep) -> ProjectPublic:
    project = crud.get_project(session=session, project_id=project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectPublic.model_validate(project)


@router.post("/", response_model=ProjectPublic)
def create_project(project_in: ProjectCreate, session: SessionDep) -> ProjectPublic:
    project = Project.model_validate(project_in)
    project = crud.create_project(session=session, project=project)
    return ProjectPublic.model_validate(project)
