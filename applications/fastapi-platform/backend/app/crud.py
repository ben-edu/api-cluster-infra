import uuid
from typing import Any

from sqlmodel import Session, select

from app.core.security import get_password_hash, verify_password
from app.models import Item, ItemCreate, User, UserCreate, UserUpdate


def create_user(*, session: Session, user_create: UserCreate) -> User:
    db_obj = User.model_validate(
        user_create, update={"hashed_password": get_password_hash(user_create.password)}
    )
    session.add(db_obj)
    session.commit()
    session.refresh(db_obj)
    return db_obj


def update_user(*, session: Session, db_user: User, user_in: UserUpdate) -> Any:
    user_data = user_in.model_dump(exclude_unset=True)
    extra_data = {}
    if "password" in user_data:
        password = user_data["password"]
        hashed_password = get_password_hash(password)
        extra_data["hashed_password"] = hashed_password
    db_user.sqlmodel_update(user_data, update=extra_data)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def get_user_by_email(*, session: Session, email: str) -> User | None:
    statement = select(User).where(User.email == email)
    session_user = session.exec(statement).first()
    return session_user


# Dummy hash to use for timing attack prevention when user is not found
DUMMY_HASH = "$argon2id$v=19$m=65536,t=3,p=4$MjQyZWE1MzBjYjJlZTI0Yw$YTU4NGM5ZTZmYjE2NzZlZjY0ZWY3ZGRkY2U2OWFjNjk"


def authenticate(*, session: Session, email: str, password: str) -> User | None:
    db_user = get_user_by_email(session=session, email=email)
    if not db_user:
        verify_password(password, DUMMY_HASH)
        return None
    verified, updated_password_hash = verify_password(password, db_user.hashed_password)
    if not verified:
        return None
    if updated_password_hash:
        db_user.hashed_password = updated_password_hash
        session.add(db_user)
        session.commit()
        session.refresh(db_user)
    return db_user


def create_item(*, session: Session, item_in: ItemCreate, owner_id: uuid.UUID) -> Item:
    db_item = Item.model_validate(item_in, update={"owner_id": owner_id})
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


# ---------------------------------------------------------
# Project Memory CRUD
# ---------------------------------------------------------

from app.project_memory_models import (
    Decision,
    Handoff,
    IssueOrLimit,
    Project,
    ReferenceLink,
    Service,
    WorkContext,
)


def create_project(session: Session, project: Project) -> Project:
    session.add(project)
    session.commit()
    session.refresh(project)
    return project


def get_project(session: Session, project_id) -> Project | None:
    return session.get(Project, project_id)


def get_projects(session: Session) -> list[Project]:
    statement = select(Project)
    return session.exec(statement).all()


# ---------------------------------------------------------
# Service CRUD
# ---------------------------------------------------------

def create_service(session: Session, service: Service) -> Service:
    session.add(service)
    session.commit()
    session.refresh(service)
    return service


def get_services(session: Session, project_id=None) -> list[Service]:
    statement = select(Service)
    if project_id is not None:
        statement = statement.where(Service.project_id == project_id)
    return session.exec(statement).all()


# ---------------------------------------------------------
# IssueOrLimit CRUD
# ---------------------------------------------------------

def create_issue_or_limit(session: Session, issue: IssueOrLimit) -> IssueOrLimit:
    session.add(issue)
    session.commit()
    session.refresh(issue)
    return issue


def get_issues_or_limits(session: Session, project_id=None) -> list[IssueOrLimit]:
    statement = select(IssueOrLimit)
    if project_id is not None:
        statement = statement.where(IssueOrLimit.project_id == project_id)
    return session.exec(statement).all()


# ---------------------------------------------------------
# WorkContext CRUD
# ---------------------------------------------------------

def create_work_context(session: Session, work_context: WorkContext) -> WorkContext:
    session.add(work_context)
    session.commit()
    session.refresh(work_context)
    return work_context


def get_work_context(session: Session, work_context_id) -> WorkContext | None:
    return session.get(WorkContext, work_context_id)


def get_work_contexts(session: Session, project_id=None) -> list[WorkContext]:
    statement = select(WorkContext)
    if project_id is not None:
        statement = statement.where(WorkContext.project_id == project_id)
    return session.exec(statement).all()


def update_work_context(
    session: Session, db_work_context: WorkContext, work_context_data: dict
) -> WorkContext:
    for key, value in work_context_data.items():
        setattr(db_work_context, key, value)
    session.add(db_work_context)
    session.commit()
    session.refresh(db_work_context)
    return db_work_context


# ---------------------------------------------------------
# Decision CRUD
# ---------------------------------------------------------

def create_decision(session: Session, decision: Decision) -> Decision:
    session.add(decision)
    session.commit()
    session.refresh(decision)
    return decision


def get_decisions(session: Session, project_id=None):
    statement = select(Decision)
    if project_id:
        statement = statement.where(Decision.project_id == project_id)
    return session.exec(statement).all()


# ---------------------------------------------------------
# ReferenceLink CRUD
# ---------------------------------------------------------

def create_reference_link(session: Session, link: ReferenceLink) -> ReferenceLink:
    session.add(link)
    session.commit()
    session.refresh(link)
    return link


def get_reference_links(session: Session, project_id=None):
    statement = select(ReferenceLink)
    if project_id:
        statement = statement.where(ReferenceLink.project_id == project_id)
    return session.exec(statement).all()


# ---------------------------------------------------------
# Handoff CRUD
# ---------------------------------------------------------

def create_handoff(session: Session, handoff: Handoff) -> Handoff:
    session.add(handoff)
    session.commit()
    session.refresh(handoff)
    return handoff


def get_handoffs(session: Session, project_id=None):
    statement = select(Handoff)
    if project_id:
        statement = statement.where(Handoff.project_id == project_id)
    return session.exec(statement).all()
