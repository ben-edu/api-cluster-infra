import uuid

from sqlmodel import Session, select

from app.project_memory_models import (
    Decision,
    Handoff,
    IssueOrLimit,
    Project,
    ReferenceLink,
    Service,
    WorkContext,
)


def detect_intent(message: str) -> str:
    text = message.lower()

    if any(word in text for word in ["décision", "decision", "choix", "retenu", "pourquoi"]):
        return "decisions"

    if any(word in text for word in ["risque", "limite", "blocage", "problème", "probleme", "issue"]):
        return "issues"

    if any(word in text for word in ["lien", "url", "documentation", "bookstack", "jenkins", "harbor", "openproject"]):
        return "links"

    if any(word in text for word in ["handoff", "hand-off", "passation", "résumé", "resume", "synthèse", "synthese"]):
        return "handoff"

    if any(word in text for word in ["service", "services", "application", "infra"]):
        return "services"

    if any(word in text for word in ["état", "etat", "avancement", "où en est", "ou en est", "statut", "phase"]):
        return "status"

    return "general"


def build_retrieved_context(session: Session, project_id: uuid.UUID, intent: str) -> tuple[str, list[str], Project]:
    project = session.get(Project, project_id)
    if not project:
        raise ValueError("Project not found")

    sections: list[str] = []
    blocks: list[str] = []

    project_block = f"""
[PROJECT]
Nom: {project.name}
Code: {project.code}
Description: {project.description}
Plateforme principale: {project.main_platform}
Plateforme de support: {project.support_platform}
Phase actuelle: {project.current_phase}
Statut global: {project.global_status}
""".strip()

    blocks.append(project_block)
    sections.append("project")

    if intent in ["status", "general", "handoff"]:
        work_context = session.exec(
            select(WorkContext)
            .where(WorkContext.project_id == project_id)
            .order_by(WorkContext.updated_at.desc())
        ).first()

        work_context_text = "Aucun WorkContext enregistré"
        if work_context:
            work_context_text = f"""
[WORK CONTEXT]
Sujet actif: {work_context.active_topic}
Objectif courant: {work_context.current_goal}
Résumé courant: {work_context.current_summary}
Prochaine étape: {work_context.next_step}
Blocages: {work_context.blocking_points or "Aucun blocage signalé"}
Statut du contexte: {work_context.status}
""".strip()

        blocks.append(work_context_text)
        sections.append("work_context")

    if intent in ["decisions", "status", "general", "handoff"]:
        decisions = session.exec(
            select(Decision)
            .where(Decision.project_id == project_id)
            .where(Decision.status == "validated")
            .order_by(Decision.scope.asc(), Decision.decided_at.desc())
        ).all()

        decisions_text = "\n".join(
            f"- {d.title} [{d.scope}]: {d.decision_text}" for d in decisions
        ) or "- Aucune décision validée"

        blocks.append(f"[DECISIONS]\n{decisions_text}")
        sections.append("decisions")

    if intent in ["issues", "status", "general", "handoff"]:
        issues = session.exec(
            select(IssueOrLimit)
            .where(IssueOrLimit.project_id == project_id)
            .where(IssueOrLimit.status != "resolved")
            .order_by(IssueOrLimit.priority.asc(), IssueOrLimit.title.asc())
        ).all()

        issues_text = "\n".join(
            f"- {i.title} [{i.type}, priorité {i.priority}, statut {i.status}]: {i.description}"
            for i in issues
        ) or "- Aucun point ouvert"

        blocks.append(f"[ISSUES OR LIMITS]\n{issues_text}")
        sections.append("issues")

    if intent in ["links", "general", "handoff"]:
        links = session.exec(
            select(ReferenceLink)
            .where(ReferenceLink.project_id == project_id)
            .where(ReferenceLink.is_active == True)
            .order_by(ReferenceLink.display_order.asc(), ReferenceLink.title.asc())
        ).all()

        links_text = "\n".join(
            f"- {l.title} [{l.category}]: {l.url}" for l in links
        ) or "- Aucun lien utile"

        blocks.append(f"[REFERENCE LINKS]\n{links_text}")
        sections.append("reference_links")

    if intent in ["services", "general", "status"]:
        services = session.exec(
            select(Service)
            .where(Service.project_id == project_id)
            .order_by(Service.category.asc(), Service.name.asc())
        ).all()

        services_text = "\n".join(
            f"- {s.name} [{s.category}] statut={s.status} rôle={s.role}" for s in services
        ) or "- Aucun service enregistré"

        blocks.append(f"[SERVICES]\n{services_text}")
        sections.append("services")

    if intent in ["handoff", "general"]:
        latest_handoff = session.exec(
            select(Handoff)
            .where(Handoff.project_id == project_id)
            .order_by(Handoff.created_at.desc())
        ).first()

        latest_handoff_text = latest_handoff.content if latest_handoff else "Aucun hand-off enregistré"
        blocks.append(f"[LATEST HANDOFF]\n{latest_handoff_text}")
        sections.append("handoff")

    return "\n\n".join(blocks), sections, project
