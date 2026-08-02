import uuid

from fastapi import APIRouter, HTTPException

from app.api.deps import CurrentUser, SessionDep
from app.project_memory_models import AIApplyWriteRequest, AIApplyWriteResponse
from app.services.ai_apply_write import apply_ai_write_proposal

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/apply-write/{project_id}", response_model=AIApplyWriteResponse)
def apply_write_on_project_memory(
    project_id: uuid.UUID,
    payload: AIApplyWriteRequest,
    session: SessionDep,
    current_user: CurrentUser,
) -> AIApplyWriteResponse:
    try:
        target_entity, action, record_id, message = apply_ai_write_proposal(
            session=session,
            project_id=project_id,
            proposal_json=payload.proposal_json,
        )

        return AIApplyWriteResponse(
            project_id=project_id,
            target_entity=target_entity,
            action=action,
            applied=True,
            applied_record_id=record_id,
            message=message,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
