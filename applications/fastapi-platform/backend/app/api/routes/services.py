import uuid

from fastapi import APIRouter

from app import crud
from app.api.deps import SessionDep
from app.project_memory_models import Service, ServiceCreate, ServicesPublic

router = APIRouter(prefix="/services", tags=["services"])


@router.get("/", response_model=ServicesPublic)
def read_services(session: SessionDep, project_id: uuid.UUID | None = None):
    services = crud.get_services(session=session, project_id=project_id)
    return ServicesPublic(data=services, count=len(services))


@router.post("/", response_model=Service)
def create_service(session: SessionDep, service_in: ServiceCreate):
    service = Service.model_validate(service_in)
    service = crud.create_service(session=session, service=service)
    return service
