import uuid

from fastapi import APIRouter

from app import crud
from app.api.deps import SessionDep
from app.project_memory_models import (
    IssueOrLimit,
    IssueOrLimitCreate,
    IssueOrLimitsPublic,
)

router = APIRouter(prefix="/issues-or-limits", tags=["issues-or-limits"])


@router.get("/", response_model=IssueOrLimitsPublic)
def read_issues_or_limits(session: SessionDep, project_id: uuid.UUID | None = None):
    issues = crud.get_issues_or_limits(session=session, project_id=project_id)
    return IssueOrLimitsPublic(data=issues, count=len(issues))


@router.post("/", response_model=IssueOrLimit)
def create_issue_or_limit(session: SessionDep, issue_in: IssueOrLimitCreate):
    issue = IssueOrLimit.model_validate(issue_in)
    issue = crud.create_issue_or_limit(session=session, issue=issue)
    return issue
