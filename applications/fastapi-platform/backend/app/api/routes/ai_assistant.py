import uuid

from fastapi import APIRouter, HTTPException, Request

from app.api.deps import SessionDep
from app.project_memory_models import AIAssistantRequest, AIAssistantResponse
from app.services.ai_assistant import build_retrieved_context, detect_intent
from app.services.ai_rate_limit import enforce_ai_rate_limit
from app.services.openai_client import AIClient

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/assistant/{project_id}", response_model=AIAssistantResponse)
def assistant_on_project_memory(
    project_id: uuid.UUID,
    payload: AIAssistantRequest,
    request: Request,
    session: SessionDep,
) -> AIAssistantResponse:
    enforce_ai_rate_limit(request)

    try:
        intent = detect_intent(payload.message)
        memory_context, retrieved_sections, project = build_retrieved_context(
            session=session,
            project_id=project_id,
            intent=intent,
        )

        client = AIClient()
        answer = client.answer_project_question(
            project_name=project.name,
            memory_context=memory_context,
            question=payload.message,
        )

        print("\n===== AI ASSISTANT REQUEST =====")
        print(f"PROJECT ID: {project_id}")
        print(f"PROJECT NAME: {project.name}")
        print(f"INTENT: {intent}")
        print(f"MESSAGE: {payload.message}")
        print("RETRIEVED SECTIONS:", retrieved_sections)
        print("\n--- MEMORY CONTEXT (first 1500 chars) ---")
        print(memory_context[:1500])
        print("\n--- AI ANSWER (first 1500 chars) ---")
        print(answer[:1500])
        print("===== END AI ASSISTANT REQUEST =====\n")

        return AIAssistantResponse(
            project_id=project_id,
            provider=client.provider,
            intent=intent,
            message=payload.message,
            answer=answer,
            retrieved_sections=retrieved_sections,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
