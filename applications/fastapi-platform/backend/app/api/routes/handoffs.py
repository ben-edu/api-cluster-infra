import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app import crud
from app.api.deps import SessionDep, get_db
from app.project_memory_models import Handoff, HandoffCreate, HandoffsPublic, Project
from app.services.handoff_generator import generate_handoff_for_project
from app.services.openai_client import AIClient

router = APIRouter(prefix="/handoffs", tags=["handoffs"])


@router.get("/", response_model=HandoffsPublic)
def read_handoffs(session: SessionDep, project_id: uuid.UUID | None = None):
    handoffs = crud.get_handoffs(session=session, project_id=project_id)
    return HandoffsPublic(data=handoffs, count=len(handoffs))


@router.post("/", response_model=Handoff)
def create_handoff(session: SessionDep, handoff_in: HandoffCreate):
    handoff = Handoff.model_validate(handoff_in)
    handoff = crud.create_handoff(session=session, handoff=handoff)
    return handoff


@router.post("/generate/{project_id}", response_model=Handoff)
def generate_handoff(project_id: uuid.UUID, db: Session = Depends(get_db)):
    handoff = generate_handoff_for_project(db, project_id)
    return handoff


@router.post("/generate-ai/{project_id}", response_model=Handoff)
def generate_ai_handoff(project_id: uuid.UUID, db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    base_handoff = generate_handoff_for_project(db, project_id)

    client = AIClient()
    refined_content = client.refine_handoff_markdown(
        source_markdown=base_handoff.content,
        project_name=project.name,
    )

    ai_handoff = Handoff(
        project_id=project_id,
        title=f"AI handoff for {project.name}",
        content=refined_content,
        version="ai-v1",
        status="draft",
        source_context=f"{client.provider}_refined_from:{base_handoff.id}",
    )

    db.add(ai_handoff)
    db.commit()
    db.refresh(ai_handoff)

    return ai_handoff
