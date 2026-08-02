#!/usr/bin/env python3
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Optional, Union

import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("openproject-admin")

SERVER_DIR = Path(__file__).resolve().parent
OPENPROJECT_ENV = SERVER_DIR / "openproject.env"


def _load_env_file() -> dict[str, str]:
    env = os.environ.copy()

    if OPENPROJECT_ENV.exists():
        for raw_line in OPENPROJECT_ENV.read_text().splitlines():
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


def _get_config() -> tuple[str, str, Union[bool, str], int, int]:
    env = _load_env_file()

    base_url = env.get("OPENPROJECT_BASE_URL", "").strip().rstrip("/")
    api_token = env.get("OPENPROJECT_API_TOKEN", "").strip()

    verify_tls_raw = env.get("OPENPROJECT_VERIFY_TLS", "true").strip().lower()
    verify_tls = verify_tls_raw not in ("false", "0", "no")

    ca_bundle = env.get("OPENPROJECT_CA_BUNDLE", "").strip() or None
    timeout = int(env.get("OPENPROJECT_TIMEOUT", "60").strip())
    page_size = int(env.get("OPENPROJECT_PAGE_SIZE", "100").strip())

    if not base_url or not api_token:
        raise RuntimeError(
            "OPENPROJECT_BASE_URL and OPENPROJECT_API_TOKEN must be set. "
            "Create mcp/openproject/openproject.env first."
        )

    verify: Union[bool, str] = verify_tls
    if verify_tls and ca_bundle:
        verify = ca_bundle

    return base_url, api_token, verify, timeout, page_size


def _api_request(
    method: str,
    path: str,
    json_data: Optional[dict[str, Any]] = None,
    params: Optional[dict[str, Any]] = None,
) -> requests.Response:
    base_url, api_token, verify, timeout, _ = _get_config()

    url = f"{base_url}{path}"

    headers = {
        "Accept": "application/hal+json, application/json",
        "Content-Type": "application/json",
    }

    response = requests.request(
        method=method,
        url=url,
        headers=headers,
        auth=("apikey", api_token),
        json=json_data,
        params=params,
        timeout=timeout,
        verify=verify,
    )

    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        body = response.text[:1000] if response.text else ""
        raise RuntimeError(
            f"OpenProject API error: HTTP {response.status_code} on {path}. {body}"
        ) from e

    return response


def _api_get(path: str, params: Optional[dict[str, Any]] = None) -> Any:
    return _api_request("GET", path, params=params).json()


def _api_post(path: str, data: Optional[dict[str, Any]] = None) -> Any:
    return _api_request("POST", path, json_data=data or {}).json()


def _api_patch(path: str, data: Optional[dict[str, Any]] = None) -> Any:
    return _api_request("PATCH", path, json_data=data or {}).json()


def _api_delete(path: str) -> Any:
    response = _api_request("DELETE", path)
    if response.text:
        try:
            return response.json()
        except Exception:
            return {"status": "deleted", "raw": response.text}
    return {"status": "deleted"}


@mcp.tool()
def get_current_user() -> Any:
    """Get the current authenticated OpenProject user."""
    return _api_get("/api/v3/users/me")


@mcp.tool()
def list_projects(page_size: Optional[int] = None, offset: int = 1) -> Any:
    """List OpenProject projects."""
    _, _, _, _, default_page_size = _get_config()
    params = {
        "pageSize": page_size or default_page_size,
        "offset": offset,
    }
    return _api_get("/api/v3/projects", params=params)


@mcp.tool()
def get_project(project_id_or_identifier: str) -> Any:
    """Get a single project by ID or identifier."""
    return _api_get(f"/api/v3/projects/{project_id_or_identifier}")


@mcp.tool()
def list_work_packages(
    project_id: Optional[str] = None,
    page_size: Optional[int] = None,
    offset: int = 1,
    filters_json: str = "[]",
) -> Any:
    """List work packages, optionally filtered by project and API filters JSON."""
    _, _, _, _, default_page_size = _get_config()
    params: dict[str, Any] = {
        "pageSize": page_size or default_page_size,
        "offset": offset,
    }

    filters = json.loads(filters_json)
    if project_id:
        filters = list(filters)
        filters.append(
            {
                "project": {
                    "operator": "=",
                    "values": [str(project_id)],
                }
            }
        )

    if filters:
        params["filters"] = json.dumps(filters)

    return _api_get("/api/v3/work_packages", params=params)


@mcp.tool()
def get_work_package(work_package_id: int) -> Any:
    """Get a single work package."""
    return _api_get(f"/api/v3/work_packages/{work_package_id}")


@mcp.tool()
def list_types() -> Any:
    """List available work package types."""
    return _api_get("/api/v3/types")


@mcp.tool()
def list_statuses() -> Any:
    """List available statuses."""
    return _api_get("/api/v3/statuses")


@mcp.tool()
def list_users(page_size: Optional[int] = None, offset: int = 1) -> Any:
    """List users."""
    _, _, _, _, default_page_size = _get_config()
    params = {
        "pageSize": page_size or default_page_size,
        "offset": offset,
    }
    return _api_get("/api/v3/users", params=params)


@mcp.tool()
def list_versions(page_size: Optional[int] = None, offset: int = 1) -> Any:
    """List versions."""
    _, _, _, _, default_page_size = _get_config()
    params = {
        "pageSize": page_size or default_page_size,
        "offset": offset,
    }
    return _api_get("/api/v3/versions", params=params)


@mcp.tool()
def create_project(name: str, identifier: str, description_raw: str = "") -> Any:
    """Create a new project."""
    payload = {
        "name": name,
        "identifier": identifier,
    }
    if description_raw:
        payload["description"] = {
            "format": "markdown",
            "raw": description_raw,
        }
    return _api_post("/api/v3/projects", payload)


@mcp.tool()
def create_work_package(
    subject: str,
    project_id: str,
    type_id: int,
    description_raw: str = "",
    status_id: Optional[int] = None,
    assignee_id: Optional[int] = None,
    priority_id: Optional[int] = None,
) -> Any:
    """Create a new work package."""
    payload: dict[str, Any] = {
        "subject": subject,
        "_links": {
            "project": {"href": f"/api/v3/projects/{project_id}"},
            "type": {"href": f"/api/v3/types/{type_id}"},
        },
    }

    if description_raw:
        payload["description"] = {
            "format": "markdown",
            "raw": description_raw,
        }

    if status_id is not None:
        payload["_links"]["status"] = {"href": f"/api/v3/statuses/{status_id}"}

    if assignee_id is not None:
        payload["_links"]["assignee"] = {"href": f"/api/v3/users/{assignee_id}"}

    if priority_id is not None:
        payload["_links"]["priority"] = {"href": f"/api/v3/priorities/{priority_id}"}

    return _api_post("/api/v3/work_packages", payload)


@mcp.tool()
def update_work_package(
    work_package_id: int,
    lock_version: int,
    subject: Optional[str] = None,
    description_raw: Optional[str] = None,
    status_id: Optional[int] = None,
    assignee_id: Optional[int] = None,
    priority_id: Optional[int] = None,
) -> Any:
    """Update an existing work package. Requires lock_version from the current work package."""
    payload: dict[str, Any] = {
        "lockVersion": lock_version
    }

    if subject is not None:
        payload["subject"] = subject

    if description_raw is not None:
        payload["description"] = {
            "format": "markdown",
            "raw": description_raw,
        }

    links: dict[str, Any] = {}

    if status_id is not None:
        links["status"] = {"href": f"/api/v3/statuses/{status_id}"}

    if assignee_id is not None:
        links["assignee"] = {"href": f"/api/v3/users/{assignee_id}"}

    if priority_id is not None:
        links["priority"] = {"href": f"/api/v3/priorities/{priority_id}"}

    if links:
        payload["_links"] = links

    return _api_patch(f"/api/v3/work_packages/{work_package_id}", payload)


@mcp.tool()
def create_project_wiki_page(project_id_or_identifier: str, title: str, content_raw: str) -> Any:
    """Create or update a wiki page under a project."""
    payload = {
        "title": title,
        "text": {
            "format": "markdown",
            "raw": content_raw,
        },
    }
    return _api_post(f"/api/v3/projects/{project_id_or_identifier}/wiki_pages", payload)


@mcp.tool()
def api_get(path: str, params_json: str = "{}") -> Any:
    """Generic GET tool for OpenProject API v3. Use with care."""
    params = json.loads(params_json)
    return _api_get(path, params=params)


@mcp.tool()
def api_post(path: str, payload_json: str = "{}") -> Any:
    """Generic POST tool for OpenProject API v3. Admin-capable."""
    payload = json.loads(payload_json)
    return _api_post(path, payload)


@mcp.tool()
def api_patch(path: str, payload_json: str = "{}") -> Any:
    """Generic PATCH tool for OpenProject API v3. Admin-capable."""
    payload = json.loads(payload_json)
    return _api_patch(path, payload)


@mcp.tool()
def api_delete(path: str) -> Any:
    """Generic DELETE tool for OpenProject API v3. Destructive."""
    return _api_delete(path)


if __name__ == "__main__":
    mcp.run()
