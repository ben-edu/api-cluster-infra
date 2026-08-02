from fastapi import APIRouter

from app.api.routes import (
    ai_apply_write,
    ai_assistant,
    ai_assistant_write,
    ai_chat,
    bookstack,
    decisions,
    handoffs,
    issues_or_limits,
    items,
    login,
    private,
    projects,
    reference_links,
    services,
    users,
    utils,
    work_contexts,
)
from app.core.config import settings

api_router = APIRouter()

api_router.include_router(login.router)
api_router.include_router(users.router)
api_router.include_router(utils.router)
api_router.include_router(items.router)

api_router.include_router(projects.router)
api_router.include_router(work_contexts.router)
api_router.include_router(decisions.router)
api_router.include_router(reference_links.router)
api_router.include_router(services.router)
api_router.include_router(issues_or_limits.router)
api_router.include_router(handoffs.router)
api_router.include_router(bookstack.router)
api_router.include_router(ai_chat.router)
api_router.include_router(ai_assistant.router)
api_router.include_router(ai_assistant_write.router)
api_router.include_router(ai_apply_write.router)

if settings.ENVIRONMENT == "local":
    api_router.include_router(private.router)
