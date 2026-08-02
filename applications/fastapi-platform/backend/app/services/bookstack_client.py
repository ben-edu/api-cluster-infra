import httpx

from app.core.config import settings


class BookStackClient:
    def __init__(self) -> None:
        if not settings.BOOKSTACK_URL:
            raise ValueError("BOOKSTACK_URL is not configured")
        if not settings.BOOKSTACK_TOKEN_ID:
            raise ValueError("BOOKSTACK_TOKEN_ID is not configured")
        if not settings.BOOKSTACK_TOKEN_SECRET:
            raise ValueError("BOOKSTACK_TOKEN_SECRET is not configured")

        self.base_url = settings.BOOKSTACK_URL.rstrip("/")
        self.headers = {
            "Authorization": f"Token {settings.BOOKSTACK_TOKEN_ID}:{settings.BOOKSTACK_TOKEN_SECRET}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def get_api_docs_url(self) -> str:
        return f"{self.base_url}/api/docs"

    def list_books(self) -> dict:
        url = f"{self.base_url}/api/books"
        response = httpx.get(url, headers=self.headers, timeout=30.0)
        response.raise_for_status()
        return response.json()

    def list_pages(self, count: int = 100) -> dict:
        url = f"{self.base_url}/api/pages"
        params = {"count": count}
        response = httpx.get(url, headers=self.headers, params=params, timeout=30.0)
        response.raise_for_status()
        return response.json()

    def create_page(self, name: str, html: str, book_id: int) -> dict:
        url = f"{self.base_url}/api/pages"
        payload = {
            "name": name,
            "html": html,
            "book_id": book_id,
        }
        response = httpx.post(url, headers=self.headers, json=payload, timeout=30.0)
        response.raise_for_status()
        return response.json()

    def update_page(self, page_id: int, name: str, html: str) -> dict:
        url = f"{self.base_url}/api/pages/{page_id}"
        payload = {
            "name": name,
            "html": html,
        }
        response = httpx.put(url, headers=self.headers, json=payload, timeout=30.0)
        response.raise_for_status()
        return response.json()
