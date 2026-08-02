import uuid

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from app.api.deps import CurrentUser, SessionDep
from app.project_memory_models import (
    AIChatRequest,
    AIChatResponse,
    Decision,
    Handoff,
    IssueOrLimit,
    Project,
    ReferenceLink,
    WorkContext,
)
from app.services.openai_client import AIClient

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/chat/{project_id}", response_model=AIChatResponse)
def chat_on_project_memory(
    project_id: uuid.UUID,
    payload: AIChatRequest,
    session: SessionDep,
    current_user: CurrentUser,
) -> AIChatResponse:
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    work_context = session.exec(
        select(WorkContext)
        .where(WorkContext.project_id == project_id)
        .order_by(WorkContext.updated_at.desc())
    ).first()

    decisions = session.exec(
        select(Decision)
        .where(Decision.project_id == project_id)
        .where(Decision.status == "validated")
        .order_by(Decision.decided_at.desc())
    ).all()

    issues = session.exec(
        select(IssueOrLimit)
        .where(IssueOrLimit.project_id == project_id)
        .where(IssueOrLimit.status != "resolved")
    ).all()

    links = session.exec(
        select(ReferenceLink)
        .where(ReferenceLink.project_id == project_id)
        .where(ReferenceLink.is_active == True)
        .order_by(ReferenceLink.display_order.asc())
    ).all()

    latest_handoff = session.exec(
        select(Handoff)
        .where(Handoff.project_id == project_id)
        .order_by(Handoff.created_at.desc())
    ).first()

    decisions_text = "\n".join(
        f"- {d.title}: {d.decision_text}" for d in decisions
    ) or "- Aucune décision validée"

    issues_text = "\n".join(
        f"- {i.title} ({i.type}, priorité {i.priority}): {i.description}" for i in issues
    ) or "- Aucun point ouvert"

    links_text = "\n".join(
        f"- {l.title}: {l.url}" for l in links
    ) or "- Aucun lien utile"

    if work_context:
        work_context_text = f"""
Sujet actif: {work_context.active_topic}
Objectif courant: {work_context.current_goal}
Résumé courant: {work_context.current_summary}
Prochaine étape: {work_context.next_step}
Blocages: {work_context.blocking_points or "Aucun blocage signalé"}
Statut du contexte: {work_context.status}
""".strip()
    else:
        work_context_text = "Aucun WorkContext enregistré"

    latest_handoff_text = latest_handoff.content if latest_handoff else "Aucun hand-off enregistré"

    memory_context = f"""
[PROJECT]
Nom: {project.name}
Code: {project.code}
Description: {project.description}
Plateforme principale: {project.main_platform}
Plateforme de support: {project.support_platform}
Phase actuelle: {project.current_phase}
Statut global: {project.global_status}

[WORK CONTEXT]
{work_context_text}

[DECISIONS]
{decisions_text}

[ISSUES OR LIMITS]
{issues_text}

[REFERENCE LINKS]
{links_text}

[LATEST HANDOFF]
{latest_handoff_text}
""".strip()

    client = AIClient()
    answer = client.answer_project_question(
        project_name=project.name,
        memory_context=memory_context,
        question=payload.question,
    )

    return AIChatResponse(
        project_id=project_id,
        provider=client.provider,
        question=payload.question,
        answer=answer,
    )
