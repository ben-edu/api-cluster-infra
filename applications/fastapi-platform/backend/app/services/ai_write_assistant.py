import json
import uuid

from sqlmodel import Session, select

from app.project_memory_models import (
    Decision,
    IssueOrLimit,
    Project,
    ReferenceLink,
    WorkContext,
)


def detect_write_target(message: str) -> tuple[str, str]:
    text = message.lower()

    decision_phrases = [
        "nous avons décidé",
        "on a décidé",
        "on a decide",
        "j'ai décidé",
        "j ai décidé",
        "j ai decide",
        "we decided",
        "we have decided",
        "decision prise",
        "décision prise",
        "décidé",
        "decide",
        "décision",
        "decision",
        "choix",
        "retenir",
        "retenu",
        "valider",
        "validation",
    ]

    work_context_phrases = [
        "prochaine étape",
        "prochaine etape",
        "résumé courant",
        "resume courant",
        "workcontext",
        "work context",
        "contexte",
        "current_goal",
        "current goal",
        "next_step",
        "next step",
        "active_topic",
        "active topic",
        "blocking_points",
        "blocking points",
    ]

    issue_phrases = [
        "risque",
        "limite",
        "blocage",
        "problème",
        "probleme",
        "issue",
    ]

    reference_link_phrases = [
        "lien",
        "url",
        "référence",
        "reference",
        "bookstack",
        "jenkins",
        "harbor",
        "openproject",
    ]

    if any(phrase in text for phrase in decision_phrases):
        return "decision", "create"

    if any(phrase in text for phrase in work_context_phrases):
        return "work_context", "update"

    if any(phrase in text for phrase in issue_phrases):
        return "issue_or_limit", "create"

    if any(phrase in text for phrase in reference_link_phrases):
        return "reference_link", "create"

    return "work_context", "update"


def build_write_memory_context(
    session: Session,
    project_id: uuid.UUID,
    target_entity: str,
) -> tuple[str, Project]:
    project = session.get(Project, project_id)
    if not project:
        raise ValueError("Project not found")

    blocks: list[str] = [
        f"""[PROJECT]
Nom: {project.name}
Code: {project.code}
Description: {project.description}
Plateforme principale: {project.main_platform}
Plateforme de support: {project.support_platform}
Phase actuelle: {project.current_phase}
Statut global: {project.global_status}""".strip()
    ]

    if target_entity == "work_context":
        work_context = session.exec(
            select(WorkContext)
            .where(WorkContext.project_id == project_id)
            .order_by(WorkContext.updated_at.desc())
        ).first()

        if work_context:
            blocks.append(
                f"""[CURRENT WORK CONTEXT]
active_topic: {work_context.active_topic}
current_goal: {work_context.current_goal}
current_summary: {work_context.current_summary}
next_step: {work_context.next_step}
blocking_points: {work_context.blocking_points}
status: {work_context.status}""".strip()
            )
        else:
            blocks.append("[CURRENT WORK CONTEXT]\nAucun WorkContext enregistré")

    elif target_entity == "decision":
        decisions = session.exec(
            select(Decision)
            .where(Decision.project_id == project_id)
            .order_by(Decision.decided_at.desc())
        ).all()

        decisions_text = "\n".join(
            f"- {d.title} [{d.scope}] ({d.status}): {d.decision_text}" for d in decisions
        ) or "- Aucune décision enregistrée"

        blocks.append(f"[EXISTING DECISIONS]\n{decisions_text}")

    elif target_entity == "issue_or_limit":
        issues = session.exec(
            select(IssueOrLimit)
            .where(IssueOrLimit.project_id == project_id)
            .order_by(IssueOrLimit.priority.asc(), IssueOrLimit.title.asc())
        ).all()

        issues_text = "\n".join(
            f"- {i.title} [{i.type}] priorité={i.priority} statut={i.status}: {i.description}"
            for i in issues
        ) or "- Aucun issue/limit enregistré"

        blocks.append(f"[EXISTING ISSUES]\n{issues_text}")

    elif target_entity == "reference_link":
        links = session.exec(
            select(ReferenceLink)
            .where(ReferenceLink.project_id == project_id)
            .order_by(ReferenceLink.display_order.asc(), ReferenceLink.title.asc())
        ).all()

        links_text = "\n".join(
            f"- {l.title} [{l.category}] active={l.is_active}: {l.url}" for l in links
        ) or "- Aucun lien enregistré"

        blocks.append(f"[EXISTING REFERENCE LINKS]\n{links_text}")

    return "\n\n".join(blocks), project


def normalize_json_string(text: str) -> str:
    text = text.strip()

    if text.startswith("```json"):
        text = text.removeprefix("```json").strip()
    if text.startswith("```"):
        text = text.removeprefix("```").strip()
    if text.endswith("```"):
        text = text[:-3].strip()

    parsed = json.loads(text)
    return json.dumps(parsed, ensure_ascii=False, indent=2)
