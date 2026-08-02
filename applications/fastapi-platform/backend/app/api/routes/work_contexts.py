import uuid

from fastapi import APIRouter, HTTPException
from sqlmodel import SQLModel

from app import crud
from app.api.deps import SessionDep
from app.project_memory_models import (
    WorkContext,
    WorkContextCreate,
    WorkContextPublic,
    WorkContextsPublic,
    WorkContextUpdate,
)

router = APIRouter(prefix="/work-contexts", tags=["work-contexts"])


@router.get("/", response_model=WorkContextsPublic)
def read_work_contexts(
    session: SessionDep, project_id: uuid.UUID | None = None
) -> WorkContextsPublic:
    work_contexts = crud.get_work_contexts(session=session, project_id=project_id)
    return WorkContextsPublic(
        data=[WorkContextPublic.model_validate(work_context) for work_context in work_contexts],
        count=len(work_contexts),
    )


@router.post("/", response_model=WorkContextPublic)
def create_work_context(
    session: SessionDep, work_context_in: WorkContextCreate
) -> WorkContextPublic:
    work_context = WorkContext.model_validate(work_context_in)
    work_context = crud.create_work_context(session=session, work_context=work_context)
    return WorkContextPublic.model_validate(work_context)


@router.patch("/{work_context_id}", response_model=WorkContextPublic)
def update_work_context(
    work_context_id: uuid.UUID,
    work_context_in: WorkContextUpdate,
    session: SessionDep,
) -> WorkContextPublic:
    db_work_context = crud.get_work_context(session=session, work_context_id=work_context_id)
    if not db_work_context:
        raise HTTPException(status_code=404, detail="WorkContext not found")

    update_data = work_context_in.model_dump(exclude_unset=True)
    db_work_context = crud.update_work_context(
        session=session,
        db_work_context=db_work_context,
        work_context_data=update_data,
    )
    return WorkContextPublic.model_validate(db_work_context)
