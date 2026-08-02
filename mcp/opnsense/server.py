#!/usr/bin/env python3
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Optional, Union

import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("opnsense-admin")

SERVER_DIR = Path(__file__).resolve().parent
OPNSENSE_ENV = SERVER_DIR / "opnsense.env"


def _load_env_file() -> dict[str, str]:
    env = os.environ.copy()

    if OPNSENSE_ENV.exists():
        for raw_line in OPNSENSE_ENV.read_text().splitlines():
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


def _get_config() -> tuple[str, str, str, Union[bool, str], int]:
    env = _load_env_file()

    base_url = env.get("OPNSENSE_BASE_URL", "").strip().rstrip("/")
    api_key = env.get("OPNSENSE_API_KEY", "").strip()
    api_secret = env.get("OPNSENSE_API_SECRET", "").strip()

    verify_tls_raw = env.get("OPNSENSE_VERIFY_TLS", "true").strip().lower()
    verify_tls = verify_tls_raw not in ("false", "0", "no")

    ca_bundle = env.get("OPNSENSE_CA_BUNDLE", "").strip() or None
    timeout = int(env.get("OPNSENSE_TIMEOUT", "60").strip())

    if not base_url or not api_key or not api_secret:
        raise RuntimeError(
            "OPNSENSE_BASE_URL, OPNSENSE_API_KEY, and OPNSENSE_API_SECRET must be set. "
            "Create mcp/opnsense/opnsense.env first."
        )

    verify: Union[bool, str] = verify_tls
    if verify_tls and ca_bundle:
        verify = ca_bundle

    return base_url, api_key, api_secret, verify, timeout


def _api_request(
    method: str,
    path: str,
    json_data: Optional[dict[str, Any]] = None,
    params: Optional[dict[str, Any]] = None,
) -> requests.Response:
    base_url, api_key, api_secret, verify, timeout = _get_config()

    url = f"{base_url}{path}"

    response = requests.request(
        method=method,
        url=url,
        auth=(api_key, api_secret),
        json=json_data,
        params=params,
        timeout=timeout,
        verify=verify,
        headers={"Accept": "application/json"},
    )

    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        body = response.text[:500] if response.text else ""
        raise RuntimeError(
            f"OPNsense API error: HTTP {response.status_code} on {path}. {body}"
        ) from e

    return response


def _api_get(path: str, params: Optional[dict[str, Any]] = None) -> Any:
    response = _api_request("GET", path, params=params)
    return response.json()


def _api_post(path: str, data: Optional[dict[str, Any]] = None) -> Any:
    response = _api_request("POST", path, json_data=data or {})
    return response.json()


@mcp.tool()
def get_system_status() -> Any:
    """Get general OPNsense system status."""
    return _api_get("/api/core/system/status")


@mcp.tool()
def get_firmware_status() -> Any:
    """Get firmware/update status."""
    return _api_get("/api/core/firmware/status")


@mcp.tool()
def list_services() -> Any:
    """List configured/runnable services."""
    return _api_get("/api/core/service/search")


@mcp.tool()
def get_service_status() -> Any:
    """Get service runtime status overview."""
    return _api_get("/api/core/service/status")


@mcp.tool()
def list_interfaces() -> Any:
    """Get interface overview information."""
    return _api_get("/api/interfaces/overview/interfacesInfo")


@mcp.tool()
def list_gateways() -> Any:
    """Get gateway status."""
    return _api_get("/api/routes/gateway/status")


@mcp.tool()
def search_firewall_aliases() -> Any:
    """Get firewall aliases."""
    return _api_post("/api/firewall/alias/searchItem")


@mcp.tool()
def search_certificates() -> Any:
    """Get configured certificates."""
    return _api_post("/api/trust/cert/search")


@mcp.tool()
def get_unbound_status() -> Any:
    """Get Unbound DNS service status."""
    return _api_get("/api/core/service/status")


@mcp.tool()
def get_haproxy_settings() -> Any:
    """Read HAProxy settings model."""
    return _api_get("/api/haproxy/settings/get")


@mcp.tool()
def restart_service(service: str) -> Any:
    """Restart a service by name. Use carefully."""
    return _api_post(f"/api/core/service/restart/{service}")


if __name__ == "__main__":
    mcp.run()
