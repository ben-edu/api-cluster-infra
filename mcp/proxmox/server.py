#!/usr/bin/env python3
from __future__ import annotations

import os
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("proxmox-readonly")

SERVER_DIR = Path(__file__).resolve().parent
PROXMOX_ENV = SERVER_DIR / "proxmox.env"


def _load_env_file() -> dict[str, str]:
    env = os.environ.copy()

    if PROXMOX_ENV.exists():
        for raw_line in PROXMOX_ENV.read_text().splitlines():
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


def _get_config() -> tuple[str, str, str, bool, str | None, int]:
    env = _load_env_file()

    base_url = env.get("PROXMOX_BASE_URL", "").strip().rstrip("/")
    token_id = env.get("PROXMOX_TOKEN_ID", "").strip()
    token_secret = env.get("PROXMOX_TOKEN_SECRET", "").strip()

    verify_tls_raw = env.get("PROXMOX_VERIFY_TLS", "true").strip().lower()
    verify_tls = verify_tls_raw not in ("false", "0", "no")

    ca_bundle = env.get("PROXMOX_CA_BUNDLE", "").strip() or None
    timeout_raw = env.get("PROXMOX_TIMEOUT", "60").strip()
    timeout = int(timeout_raw)

    if not base_url or not token_id or not token_secret:
        raise RuntimeError(
            "PROXMOX_BASE_URL, PROXMOX_TOKEN_ID, and PROXMOX_TOKEN_SECRET must be set. "
            "Create mcp/proxmox/proxmox.env first."
        )

    return base_url, token_id, token_secret, verify_tls, ca_bundle, timeout


def _api_get(path: str) -> requests.Response:
    base_url, token_id, token_secret, verify_tls, ca_bundle, timeout = _get_config()

    headers = {
        "Authorization": f"PVEAPIToken={token_id}={token_secret}"
    }

    verify: bool | str = verify_tls
    if verify_tls and ca_bundle:
        verify = ca_bundle

    response = requests.get(
        f"{base_url}{path}",
        headers=headers,
        timeout=timeout,
        verify=verify,
    )

    response.raise_for_status()
    return response


def _node_path(node: str) -> str:
    return quote(node, safe="")


def _vmid_path(vmid: int) -> str:
    return quote(str(vmid), safe="")


@mcp.tool()
def list_nodes() -> Any:
    """List all Proxmox nodes."""
    response = _api_get("/api2/json/nodes")
    return response.json()


@mcp.tool()
def list_qemu_vms(node: str) -> Any:
    """List QEMU virtual machines on a Proxmox node."""
    response = _api_get(f"/api2/json/nodes/{_node_path(node)}/qemu")
    return response.json()


@mcp.tool()
def list_lxc_containers(node: str) -> Any:
    """List LXC containers on a Proxmox node."""
    response = _api_get(f"/api2/json/nodes/{_node_path(node)}/lxc")
    return response.json()


@mcp.tool()
def get_node_status(node: str) -> Any:
    """Get detailed status for a Proxmox node."""
    response = _api_get(f"/api2/json/nodes/{_node_path(node)}/status")
    return response.json()


@mcp.tool()
def get_qemu_status(node: str, vmid: int) -> Any:
    """Get QEMU VM status."""
    response = _api_get(
        f"/api2/json/nodes/{_node_path(node)}/qemu/{_vmid_path(vmid)}/status/current"
    )
    return response.json()


@mcp.tool()
def get_lxc_status(node: str, vmid: int) -> Any:
    """Get LXC container status."""
    response = _api_get(
        f"/api2/json/nodes/{_node_path(node)}/lxc/{_vmid_path(vmid)}/status/current"
    )
    return response.json()


@mcp.tool()
def get_qemu_config(node: str, vmid: int) -> Any:
    """Get QEMU VM configuration."""
    response = _api_get(
        f"/api2/json/nodes/{_node_path(node)}/qemu/{_vmid_path(vmid)}/config"
    )
    return response.json()


@mcp.tool()
def get_lxc_config(node: str, vmid: int) -> Any:
    """Get LXC container configuration."""
    response = _api_get(
        f"/api2/json/nodes/{_node_path(node)}/lxc/{_vmid_path(vmid)}/config"
    )
    return response.json()


@mcp.tool()
def list_tasks(node: str, limit: int = 20) -> Any:
    """List recent tasks on a Proxmox node."""
    response = _api_get(
        f"/api2/json/nodes/{_node_path(node)}/tasks?limit={int(limit)}"
    )
    return response.json()


if __name__ == "__main__":
    mcp.run()
