from fastapi import APIRouter
import uuid

from app import crud
from app.api.deps import SessionDep
from app.project_memory_models import (
    ReferenceLink,
    ReferenceLinkCreate,
    ReferenceLinksPublic,
)

router = APIRouter(prefix="/reference-links", tags=["reference-links"])


@router.get("/", response_model=ReferenceLinksPublic)
def read_links(session: SessionDep, project_id: uuid.UUID | None = None):
    links = crud.get_reference_links(session=session, project_id=project_id)
    return ReferenceLinksPublic(data=links, count=len(links))


@router.post("/", response_model=ReferenceLink)
def create_link(session: SessionDep, link_in: ReferenceLinkCreate):
    link = ReferenceLink.model_validate(link_in)
    link = crud.create_reference_link(session=session, link=link)
    return link
