import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime
from sqlmodel import Field, SQLModel


def get_datetime_utc() -> datetime:
    return datetime.now(timezone.utc)


class ProjectBase(SQLModel):
    name: str = Field(max_length=255)
    code: str = Field(max_length=100, index=True)
    description: str | None = Field(default=None, max_length=1000)
    main_platform: str | None = Field(default=None, max_length=255)
    support_platform: str | None = Field(default=None, max_length=255)
    current_phase: str | None = Field(default=None, max_length=100)
    global_status: str | None = Field(default=None, max_length=100)


class Project(ProjectBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )
    updated_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )


class ServiceBase(SQLModel):
    project_id: uuid.UUID = Field(foreign_key="project.id", nullable=False)
    name: str = Field(max_length=255)
    category: str = Field(max_length=100)
    status: str = Field(max_length=50)
    role: str = Field(max_length=500)
    url: str | None = Field(default=None, max_length=500)
    notes: str | None = Field(default=None, max_length=1000)


class Service(ServiceBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )
    updated_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )


class DecisionBase(SQLModel):
    project_id: uuid.UUID = Field(foreign_key="project.id", nullable=False)
    title: str = Field(max_length=255)
    decision_text: str = Field(max_length=2000)
    status: str = Field(max_length=50)
    scope: str = Field(max_length=100)
    decided_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),
    )


class Decision(DecisionBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )
    updated_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )


class IssueOrLimitBase(SQLModel):
    project_id: uuid.UUID = Field(foreign_key="project.id", nullable=False)
    title: str = Field(max_length=255)
    description: str = Field(max_length=2000)
    type: str = Field(max_length=50)
    status: str = Field(max_length=50)
    priority: str = Field(max_length=50)


class IssueOrLimit(IssueOrLimitBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )
    updated_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )


class WorkContextBase(SQLModel):
    project_id: uuid.UUID = Field(foreign_key="project.id", nullable=False)
    active_topic: str = Field(max_length=255)
    current_goal: str = Field(max_length=1000)
    current_summary: str = Field(max_length=4000)
    next_step: str = Field(max_length=1000)
    blocking_points: str | None = Field(default=None, max_length=2000)
    status: str = Field(max_length=50)


class WorkContext(WorkContextBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    updated_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )


class HandoffBase(SQLModel):
    project_id: uuid.UUID = Field(foreign_key="project.id", nullable=False)
    title: str = Field(max_length=255)
    content: str = Field(max_length=20000)
    version: str = Field(max_length=50)
    status: str = Field(max_length=50)
    source_context: str | None = Field(default=None, max_length=1000)


class Handoff(HandoffBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )
    validated_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),
    )


class ReferenceLinkBase(SQLModel):
    project_id: uuid.UUID = Field(foreign_key="project.id", nullable=False)
    title: str = Field(max_length=255)
    url: str = Field(max_length=1000)
    category: str = Field(max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    is_active: bool = True
    display_order: int = 0


class ReferenceLink(ReferenceLinkBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )
    updated_at: datetime | None = Field(
        default_factory=get_datetime_utc,
        sa_type=DateTime(timezone=True),
    )


class ProjectCreate(ProjectBase):
    pass


class ProjectPublic(ProjectBase):
    id: uuid.UUID
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ProjectsPublic(SQLModel):
    data: list[ProjectPublic]
    count: int


# ---------------------------------------------------------
# Service API schemas
# ---------------------------------------------------------

class ServiceCreate(ServiceBase):
    pass


class ServicesPublic(SQLModel):
    data: list[Service]
    count: int


# ---------------------------------------------------------
# IssueOrLimit API schemas
# ---------------------------------------------------------

class IssueOrLimitCreate(IssueOrLimitBase):
    pass


class IssueOrLimitsPublic(SQLModel):
    data: list[IssueOrLimit]
    count: int


class WorkContextCreate(WorkContextBase):
    pass


class WorkContextUpdate(SQLModel):
    active_topic: str | None = Field(default=None, max_length=255)
    current_goal: str | None = Field(default=None, max_length=1000)
    current_summary: str | None = Field(default=None, max_length=4000)
    next_step: str | None = Field(default=None, max_length=1000)
    blocking_points: str | None = Field(default=None, max_length=2000)
    status: str | None = Field(default=None, max_length=50)


class WorkContextPublic(WorkContextBase):
    id: uuid.UUID
    updated_at: datetime | None = None


class WorkContextsPublic(SQLModel):
    data: list[WorkContextPublic]
    count: int


# ---------------------------------------------------------
# Decision API schemas
# ---------------------------------------------------------

class DecisionCreate(DecisionBase):
    pass


class DecisionUpdate(SQLModel):
    title: str | None = Field(default=None, max_length=255)
    decision_text: str | None = Field(default=None, max_length=2000)
    status: str | None = Field(default=None, max_length=50)
    scope: str | None = Field(default=None, max_length=100)
    decided_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),
    )


class DecisionsPublic(SQLModel):
    data: list[Decision]
    count: int


# ---------------------------------------------------------
# ReferenceLink API schemas
# ---------------------------------------------------------

class ReferenceLinkCreate(ReferenceLinkBase):
    pass


class ReferenceLinksPublic(SQLModel):
    data: list[ReferenceLink]
    count: int


# ---------------------------------------------------------
# Handoff API schemas
# ---------------------------------------------------------

class HandoffCreate(HandoffBase):
    pass


class HandoffsPublic(SQLModel):
    data: list[Handoff]
    count: int


class AIChatRequest(SQLModel):
    question: str = Field(min_length=1, max_length=4000)


class AIChatResponse(SQLModel):
    project_id: uuid.UUID
    provider: str
    question: str
    answer: str


class AIAssistantRequest(SQLModel):
    message: str = Field(min_length=1, max_length=4000)


class AIAssistantResponse(SQLModel):
    project_id: uuid.UUID
    provider: str
    intent: str
    message: str
    answer: str
    retrieved_sections: list[str]


class AIAssistantWriteRequest(SQLModel):
    message: str = Field(min_length=1, max_length=4000)


class AIAssistantWriteResponse(SQLModel):
    project_id: uuid.UUID
    provider: str
    target_entity: str
    action: str
    message: str
    proposal_json: str
    assistant_answer: str


class AIApplyWriteRequest(SQLModel):
    proposal_json: str = Field(min_length=2, max_length=20000)


class AIApplyWriteResponse(SQLModel):
    project_id: uuid.UUID
    target_entity: str
    action: str
    applied: bool
    applied_record_id: uuid.UUID | None = None
    message: str
