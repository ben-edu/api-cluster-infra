import json
import uuid

from fastapi import APIRouter, HTTPException

from app.api.deps import CurrentUser, SessionDep
from app.project_memory_models import (
    AIAssistantWriteRequest,
    AIAssistantWriteResponse,
)
from app.services.ai_write_assistant import (
    build_write_memory_context,
    detect_write_target,
    normalize_json_string,
)
from app.services.openai_client import AIClient

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/assistant-write/{project_id}", response_model=AIAssistantWriteResponse)
def assistant_write_on_project_memory(
    project_id: uuid.UUID,
    payload: AIAssistantWriteRequest,
    session: SessionDep,
    current_user: CurrentUser,
) -> AIAssistantWriteResponse:
    try:
        target_entity, action = detect_write_target(payload.message)
        memory_context, project = build_write_memory_context(
            session=session,
            project_id=project_id,
            target_entity=target_entity,
        )

        client = AIClient()
        raw_json = client.propose_memory_write(
            project_name=project.name,
            memory_context=memory_context,
            target_entity=target_entity,
            action=action,
            user_message=payload.message,
        )

        normalized_json = normalize_json_string(raw_json)
        parsed = json.loads(normalized_json)

        return AIAssistantWriteResponse(
            project_id=project_id,
            provider=client.provider,
            target_entity=parsed.get("target_entity", target_entity),
            action=parsed.get("action", action),
            message=payload.message,
            proposal_json=normalized_json,
            assistant_answer=parsed.get("assistant_answer", ""),
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="AI did not return valid JSON")
