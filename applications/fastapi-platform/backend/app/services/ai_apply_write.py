import json
import uuid
from datetime import datetime, timezone

from sqlmodel import Session, select

from app.project_memory_models import Decision, WorkContext


def _get_utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _normalize_decision_status(value: str | None) -> str:
    if not value:
        return "draft"

    normalized = value.strip().lower()

    mapping = {
        "validated": "validated",
        "validée": "validated",
        "validee": "validated",
        "approved": "validated",
        "confirmed": "validated",
        "draft": "draft",
        "proposed": "draft",
        "proposal": "draft",
        "pending": "draft",
        "deprecated": "deprecated",
        "obsolete": "deprecated",
    }

    return mapping.get(normalized, "draft")


def _normalize_decision_scope(value: str | None) -> str:
    if not value:
        return "application"

    normalized = value.strip().lower()

    allowed_scopes = {
        "architecture",
        "infrastructure",
        "kubernetes",
        "documentation",
        "devops",
        "security",
        "project_method",
        "application",
        "other",
    }

    return normalized if normalized in allowed_scopes else "application"


def apply_ai_write_proposal(
    session: Session,
    project_id: uuid.UUID,
    proposal_json: str,
) -> tuple[str, str, uuid.UUID | None, str]:
    proposal = json.loads(proposal_json)

    target_entity = proposal.get("target_entity")
    action = proposal.get("action")
    proposed_fields = proposal.get("proposed_fields", {})

    if not isinstance(proposed_fields, dict):
        raise ValueError("proposed_fields must be a JSON object")

    if target_entity == "work_context" and action == "update":
        return _apply_work_context_update(session, project_id, proposed_fields)

    if target_entity == "decision" and action == "create":
        return _apply_decision_create(session, project_id, proposed_fields)

    raise ValueError(f"Unsupported target/action: {target_entity}/{action}")


def _apply_work_context_update(
    session: Session,
    project_id: uuid.UUID,
    proposed_fields: dict,
) -> tuple[str, str, uuid.UUID | None, str]:
    work_context = session.exec(
        select(WorkContext)
        .where(WorkContext.project_id == project_id)
        .order_by(WorkContext.updated_at.desc())
    ).first()

    if not work_context:
        raise ValueError("No WorkContext found for this project")

    allowed_fields = {
        "active_topic",
        "current_goal",
        "current_summary",
        "next_step",
        "blocking_points",
        "status",
    }

    updates = {k: v for k, v in proposed_fields.items() if k in allowed_fields}

    if not updates:
        raise ValueError("No allowed fields found for work_context update")

    for key, value in updates.items():
        if value is not None:
            setattr(work_context, key, value)

    work_context.updated_at = _get_utc_now()

    session.add(work_context)
    session.commit()
    session.refresh(work_context)

    return (
        "work_context",
        "update",
        work_context.id,
        f"WorkContext mis à jour avec les champs: {', '.join(updates.keys())}",
    )


def _apply_decision_create(
    session: Session,
    project_id: uuid.UUID,
    proposed_fields: dict,
) -> tuple[str, str, uuid.UUID | None, str]:
    title = proposed_fields.get("title")
    decision_text = (
        proposed_fields.get("decision_text")
        or proposed_fields.get("description")
        or proposed_fields.get("text")
    )
    scope = _normalize_decision_scope(
        proposed_fields.get("scope") or proposed_fields.get("category")
    )
    status = _normalize_decision_status(proposed_fields.get("status"))

    if not title or not decision_text:
        raise ValueError(
            "Decision creation requires at least title and decision_text/description"
        )

    decision = Decision(
        project_id=project_id,
        title=str(title),
        decision_text=str(decision_text),
        scope=scope,
        status=status,
        decided_at=_get_utc_now(),
    )

    session.add(decision)
    session.commit()
    session.refresh(decision)

    return (
        "decision",
        "create",
        decision.id,
        "Décision créée avec succès",
    )
