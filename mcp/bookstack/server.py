#!/usr/bin/env python3
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("bookstack")

SERVER_DIR = Path(__file__).resolve().parent
BOOKSTACK_ENV = SERVER_DIR / "bookstack.env"


def _load_env_file() -> dict[str, str]:
    env = os.environ.copy()

    if BOOKSTACK_ENV.exists():
        for raw_line in BOOKSTACK_ENV.read_text().splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[len("export "):]
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")

    return env


def _get_config() -> tuple[str, str, str, bool, Optional[str], int]:
    env = _load_env_file()

    base_url = env.get("BOOKSTACK_BASE_URL", "").strip().rstrip("/")
    token_id = env.get("BOOKSTACK_TOKEN_ID", "").strip()
    token_secret = env.get("BOOKSTACK_TOKEN_SECRET", "").strip()

    verify_tls_raw = env.get("BOOKSTACK_VERIFY_TLS", "true").strip().lower()
    verify_tls = verify_tls_raw not in ("false", "0", "no")

    ca_bundle = env.get("BOOKSTACK_CA_BUNDLE", "").strip() or None
    timeout_raw = env.get("BOOKSTACK_TIMEOUT", "60").strip()
    timeout = int(timeout_raw)

    if not base_url or not token_id or not token_secret:
        raise RuntimeError(
            "BOOKSTACK_BASE_URL, BOOKSTACK_TOKEN_ID, and BOOKSTACK_TOKEN_SECRET must be set. "
            "Create mcp/bookstack/bookstack.env first."
        )

    return base_url, token_id, token_secret, verify_tls, ca_bundle, timeout


def _api_request(
    method: str,
    path: str,
    json_data: Optional[Dict[str, Any]] = None,
    params: Optional[Dict[str, Any]] = None,
) -> requests.Response:
    base_url, token_id, token_secret, verify_tls, ca_bundle, timeout = _get_config()

    headers = {
        "Authorization": f"Token {token_id}:{token_secret}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    verify: Union[bool, str] = verify_tls
    if verify_tls and ca_bundle:
        verify = ca_bundle

    url = f"{base_url}/api/{path.lstrip('/')}"

    response = requests.request(
        method=method,
        url=url,
        headers=headers,
        json=json_data,
        params=params,
        timeout=timeout,
        verify=verify,
    )

    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        # Try to extract BookStack error message
        error_detail = ""
        if response.text:
            try:
                error_data = response.json()
                if "error" in error_data:
                    error_detail = f" - {error_data['error']}"
                elif "message" in error_data:
                    error_detail = f" - {error_data['message']}"
            except:
                error_detail = f" - {response.text[:200]}"
        raise RuntimeError(f"BookStack API error: {e}{error_detail}")

    return response


def _api_get(path: str, params: Optional[Dict[str, Any]] = None) -> requests.Response:
    return _api_request("GET", path, params=params)


def _api_post(path: str, data: Dict[str, Any]) -> requests.Response:
    return _api_request("POST", path, json_data=data)


def _api_put(path: str, data: Dict[str, Any]) -> requests.Response:
    return _api_request("PUT", path, json_data=data)


# ----------------------------------------------------------------------
# Read tools
# ----------------------------------------------------------------------

@mcp.tool()
def list_shelves() -> Any:
    """List all shelves."""
    response = _api_get("shelves")
    return response.json()


@mcp.tool()
def list_books() -> Any:
    """List all books."""
    response = _api_get("books")
    return response.json()


@mcp.tool()
def list_chapters() -> Any:
    """List all chapters."""
    response = _api_get("chapters")
    return response.json()


@mcp.tool()
def list_pages() -> Any:
    """List all pages."""
    response = _api_get("pages")
    return response.json()


@mcp.tool()
def get_shelf(shelf_id: int) -> Any:
    """Get details of a specific shelf."""
    response = _api_get(f"shelves/{shelf_id}")
    return response.json()


@mcp.tool()
def get_book(book_id: int) -> Any:
    """Get details of a specific book."""
    response = _api_get(f"books/{book_id}")
    return response.json()


@mcp.tool()
def get_chapter(chapter_id: int) -> Any:
    """Get details of a specific chapter."""
    response = _api_get(f"chapters/{chapter_id}")
    return response.json()


@mcp.tool()
def get_page(page_id: int) -> Any:
    """Get details of a specific page."""
    response = _api_get(f"pages/{page_id}")
    return response.json()


@mcp.tool()
def search_content(query: str, count: int = 20) -> Any:
    """Search across shelves, books, chapters, and pages."""
    params = {"query": query, "count": count}
    response = _api_get("search", params=params)
    return response.json()


# ----------------------------------------------------------------------
# Write tools
# ----------------------------------------------------------------------

@mcp.tool()
def create_shelf(name: str, description: str = "", tags: Optional[List[str]] = None) -> Any:
    """Create a new shelf."""
    data = {"name": name, "description": description}
    if tags:
        data["tags"] = [{"name": tag} for tag in tags]
    response = _api_post("shelves", data)
    return response.json()


@mcp.tool()
def create_book(
    name: str,
    description: str = "",
    shelf_id: Optional[int] = None,
    tags: Optional[List[str]] = None,
) -> Any:
    """Create a new book (optionally in a shelf)."""
    data = {"name": name, "description": description}
    if shelf_id is not None:
        data["shelf_id"] = shelf_id
    if tags:
        data["tags"] = [{"name": tag} for tag in tags]
    response = _api_post("books", data)
    return response.json()


@mcp.tool()
def create_chapter(
    name: str,
    description: str = "",
    book_id: int = 0,
    tags: Optional[List[str]] = None,
) -> Any:
    """Create a new chapter (in a book)."""
    data = {"name": name, "description": description, "book_id": book_id}
    if tags:
        data["tags"] = [{"name": tag} for tag in tags]
    response = _api_post("chapters", data)
    return response.json()


@mcp.tool()
def create_page(
    title: str,
    content: str,
    book_id: int = 0,
    chapter_id: Optional[int] = None,
    tags: Optional[List[str]] = None,
    html: bool = False,
) -> Any:
    """Create a new page (optionally in a chapter)."""
    data = {"name": title, "book_id": book_id}
    if chapter_id is not None:
        data["chapter_id"] = chapter_id
    if html:
        data["html"] = content
    else:
        data["markdown"] = content
    if tags:
        data["tags"] = [{"name": tag} for tag in tags]
    response = _api_post("pages", data)
    return response.json()


@mcp.tool()
def update_shelf(
    shelf_id: int,
    name: Optional[str] = None,
    description: Optional[str] = None,
    tags: Optional[List[str]] = None,
) -> Any:
    """Update an existing shelf."""
    data = {}
    if name is not None:
        data["name"] = name
    if description is not None:
        data["description"] = description
    if tags is not None:
        data["tags"] = [{"name": tag} for tag in tags]
    response = _api_put(f"shelves/{shelf_id}", data)
    return response.json()


@mcp.tool()
def update_book(
    book_id: int,
    name: Optional[str] = None,
    description: Optional[str] = None,
    shelf_id: Optional[int] = None,
    tags: Optional[List[str]] = None,
) -> Any:
    """Update an existing book."""
    data = {}
    if name is not None:
        data["name"] = name
    if description is not None:
        data["description"] = description
    if shelf_id is not None:
        data["shelf_id"] = shelf_id
    if tags is not None:
        data["tags"] = [{"name": tag} for tag in tags]
    response = _api_put(f"books/{book_id}", data)
    return response.json()


@mcp.tool()
def update_chapter(
    chapter_id: int,
    name: Optional[str] = None,
    description: Optional[str] = None,
    tags: Optional[List[str]] = None,
) -> Any:
    """Update an existing chapter."""
    data = {}
    if name is not None:
        data["name"] = name
    if description is not None:
        data["description"] = description
    if tags is not None:
        data["tags"] = [{"name": tag} for tag in tags]
    response = _api_put(f"chapters/{chapter_id}", data)
    return response.json()


@mcp.tool()
def update_page(
    page_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None,
    tags: Optional[List[str]] = None,
    html: bool = False,
) -> Any:
    """Update an existing page."""
    data = {}
    if title is not None:
        data["name"] = title
    if content is not None:
        if html:
            data["html"] = content
        else:
            data["markdown"] = content
    if tags is not None:
        data["tags"] = [{"name": tag} for tag in tags]
    response = _api_put(f"pages/{page_id}", data)
    return response.json()


@mcp.tool()
def move_page_to_chapter(page_id: int, chapter_id: int) -> Any:
    """Move a page into a different chapter."""
    # First get the page to know its book_id
    page = get_page(page_id)
    if not isinstance(page, dict):
        raise RuntimeError("Failed to retrieve page details")
    book_id = page.get("book_id")
    if not book_id:
        raise RuntimeError("Page has no book_id")
    data = {"book_id": book_id, "chapter_id": chapter_id}
    response = _api_put(f"pages/{page_id}", data)
    return response.json()


@mcp.tool()
def move_chapter_to_book(chapter_id: int, book_id: int) -> Any:
    """Move a chapter into a different book."""
    data = {"book_id": book_id}
    response = _api_put(f"chapters/{chapter_id}", data)
    return response.json()


if __name__ == "__main__":
    mcp.run()