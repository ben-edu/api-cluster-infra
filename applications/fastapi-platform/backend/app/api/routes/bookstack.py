from fastapi import APIRouter, HTTPException
from sqlmodel import select

from app.api.deps import SessionDep
from app.project_memory_models import Handoff
from app.services.bookstack_client import BookStackClient

router = APIRouter(prefix="/bookstack", tags=["bookstack"])


@router.get("/test")
def test_bookstack_connection():
    try:
        client = BookStackClient()
        books = client.list_books()
        return {
            "status": "ok",
            "bookstack_url": client.base_url,
            "books_count": books.get("total", None),
            "raw": books,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/publish-handoff/{handoff_id}")
def publish_handoff_to_bookstack(
    handoff_id: str,
    book_id: int,
    session: SessionDep,
):
    handoff = session.exec(
        select(Handoff).where(Handoff.id == handoff_id)
    ).first()

    if not handoff:
        raise HTTPException(status_code=404, detail="Handoff not found")

    client = BookStackClient()

    html_content = (
        handoff.content.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br>")
    )

    page = client.create_page(
        name=handoff.title,
        html=html_content,
        book_id=book_id,
    )

    return {
        "status": "published",
        "mode": "create",
        "handoff_id": str(handoff.id),
        "book_id": book_id,
        "page": page,
    }


@router.post("/publish-handoff-update/{handoff_id}")
def publish_handoff_update_to_bookstack(
    handoff_id: str,
    page_id: int,
    session: SessionDep,
):
    handoff = session.exec(
        select(Handoff).where(Handoff.id == handoff_id)
    ).first()

    if not handoff:
        raise HTTPException(status_code=404, detail="Handoff not found")

    client = BookStackClient()

    html_content = (
        handoff.content.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br>")
    )

    page = client.update_page(
        page_id=page_id,
        name=handoff.title,
        html=html_content,
    )

    return {
        "status": "published",
        "mode": "update",
        "handoff_id": str(handoff.id),
        "page_id": page_id,
        "page": page,
    }
