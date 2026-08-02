import uuid
from datetime import datetime, timezone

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


def _format_datetime_utc(dt: datetime | None) -> str:
    if not dt:
        return "N/A"
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _build_project_section(project: Project) -> str:
    return f"""## Contexte projet
- **Nom** : {project.name}
- **Code** : {project.code}
- **Description** : {project.description or "Non renseignée"}
- **Plateforme principale** : {project.main_platform or "Non renseignée"}
- **Plateforme de support** : {project.support_platform or "Non renseignée"}
- **Phase actuelle** : {project.current_phase or "Non renseignée"}
- **Statut global** : {project.global_status or "Non renseigné"}"""


def _build_work_context_section(work_context: WorkContext | None) -> str:
    if not work_context:
        return """## Contexte de travail actuel
- **Sujet actif** : Aucun contexte actif
- **Objectif courant** : Non défini

### Résumé courant
Aucun WorkContext enregistré.

## Prochaine étape
Définir un premier contexte de travail.

## Blocages
Aucun blocage signalé."""
    return f"""## Contexte de travail actuel
- **Sujet actif** : {work_context.active_topic}
- **Objectif courant** : {work_context.current_goal}
- **Statut du contexte** : {work_context.status}
- **Dernière mise à jour** : {_format_datetime_utc(work_context.updated_at)}

### Résumé courant
{work_context.current_summary}

## Prochaine étape
{work_context.next_step}

## Blocages
{work_context.blocking_points or "Aucun blocage signalé."}"""


def _build_services_section(services: list[Service]) -> str:
    if not services:
        return """## Services connus
- Aucun service enregistré dans la mémoire projet."""
    lines = []
    for service in services:
        line = f"- **{service.name}** [{service.category}] — statut: `{service.status}` — rôle: {service.role}"
        if service.url:
            line += f" — URL: {service.url}"
        if service.notes:
            line += f" — notes: {service.notes}"
        lines.append(line)
    return "## Services connus\n" + "\n".join(lines)


def _build_decisions_section(decisions: list[Decision]) -> str:
    if not decisions:
        return """## Décisions validées
- Aucune décision validée enregistrée."""
    lines = []
    for decision in decisions:
        decided_at = _format_datetime_utc(decision.decided_at)
        lines.append(
            f"- **{decision.title}** [{decision.scope}] — {decision.decision_text} "
            f"(statut: `{decision.status}`, date: {decided_at})"
        )
    return "## Décisions validées\n" + "\n".join(lines)


def _build_issues_section(issues: list[IssueOrLimit]) -> str:
    if not issues:
        return """## Limites et points ouverts
- Aucune limite ou risque ouvert enregistré."""
    lines = []
    for issue in issues:
        lines.append(
            f"- **{issue.title}** [{issue.type}] — priorité: `{issue.priority}` "
            f"— statut: `{issue.status}` — {issue.description}"
        )
    return "## Limites et points ouverts\n" + "\n".join(lines)


def _build_links_section(links: list[ReferenceLink]) -> str:
    if not links:
        return """## Liens utiles
- Aucun lien utile actif enregistré."""
    lines = []
    for link in links:
        description = f" — {link.description}" if link.description else ""
        lines.append(f"- **{link.title}** [{link.category}] — {link.url}{description}")
    return "## Liens utiles\n" + "\n".join(lines)


def generate_handoff_for_project(session: Session, project_id: uuid.UUID) -> Handoff:
    project = session.get(Project, project_id)
    if not project:
        raise ValueError("Project not found")

    work_context = session.exec(
        select(WorkContext)
        .where(WorkContext.project_id == project_id)
        .order_by(WorkContext.updated_at.desc())
    ).first()

    services = session.exec(
        select(Service)
        .where(Service.project_id == project_id)
        .order_by(Service.category.asc(), Service.name.asc())
    ).all()

    decisions = session.exec(
        select(Decision)
        .where(Decision.project_id == project_id)
        .where(Decision.status == "validated")
        .order_by(Decision.scope.asc(), Decision.decided_at.desc())
    ).all()

    issues = session.exec(
        select(IssueOrLimit)
        .where(IssueOrLimit.project_id == project_id)
        .where(IssueOrLimit.status != "resolved")
        .order_by(IssueOrLimit.priority.asc(), IssueOrLimit.title.asc())
    ).all()

    links = session.exec(
        select(ReferenceLink)
        .where(ReferenceLink.project_id == project_id)
        .where(ReferenceLink.is_active == True)
        .order_by(ReferenceLink.display_order.asc(), ReferenceLink.title.asc())
    ).all()

    generated_at = _format_datetime_utc(datetime.now(timezone.utc))

    content = f"""# Hand-off automatique — {project.name}

_Généré automatiquement le {generated_at}_

{_build_project_section(project)}

{_build_work_context_section(work_context)}

{_build_services_section(services)}

{_build_decisions_section(decisions)}

{_build_issues_section(issues)}

{_build_links_section(links)}
"""

    handoff = Handoff(
        project_id=project_id,
        title=f"Auto handoff for {project.name}",
        content=content.strip(),
        version="auto-v3",
        status="draft",
        source_context="auto_generated_from_project_memory_structured",
    )

    session.add(handoff)
    session.commit()
    session.refresh(handoff)

    return handoff
