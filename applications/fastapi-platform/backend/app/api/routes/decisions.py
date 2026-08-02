import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from app import crud
from app.api.deps import SessionDep
from app.project_memory_models import (
    Decision,
    DecisionCreate,
    DecisionUpdate,
    DecisionsPublic,
)

router = APIRouter(prefix="/decisions", tags=["decisions"])


def get_datetime_utc() -> datetime:
    return datetime.now(timezone.utc)


@router.get("/", response_model=DecisionsPublic)
def read_decisions(session: SessionDep, project_id: uuid.UUID | None = None):
    decisions = crud.get_decisions(session=session, project_id=project_id)
    return DecisionsPublic(data=decisions, count=len(decisions))


@router.post("/", response_model=Decision)
def create_decision(session: SessionDep, decision_in: DecisionCreate):
    decision = Decision.model_validate(decision_in)
    decision = crud.create_decision(session=session, decision=decision)
    return decision


@router.put("/{decision_id}", response_model=Decision)
def update_decision(
    decision_id: uuid.UUID,
    session: SessionDep,
    decision_in: DecisionUpdate,
):
    decision = session.get(Decision, decision_id)
    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")

    update_data = decision_in.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(decision, key, value)

    decision.updated_at = get_datetime_utc()

    session.add(decision)
    session.commit()
    session.refresh(decision)
    return decision
