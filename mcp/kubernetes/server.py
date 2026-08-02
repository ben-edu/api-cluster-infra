#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("kubernetes-admin")

SERVER_DIR = Path(__file__).resolve().parent
KUBE_ENV = SERVER_DIR / "kube.env"


def _load_env_file() -> dict[str, str]:
    env = os.environ.copy()

    if KUBE_ENV.exists():
        for raw_line in KUBE_ENV.read_text().splitlines():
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


def _run_kubectl(*args: str) -> str:
    env = _load_env_file()

    if not env.get("KUBECONFIG", "").strip():
        raise RuntimeError(
            "KUBECONFIG is not set. Create mcp/kubernetes/kube.env first."
        )

    command = ["kubectl", *args]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )

    if result.returncode != 0:
        stderr = result.stderr.strip() or "Unknown kubectl error"
        raise RuntimeError(stderr)

    return result.stdout.strip()


@mcp.tool()
def get_nodes() -> Any:
    """Get Kubernetes nodes."""
    output = _run_kubectl("get", "nodes", "-o", "json")
    return json.loads(output)


@mcp.tool()
def get_namespaces() -> Any:
    """Get Kubernetes namespaces."""
    output = _run_kubectl("get", "namespaces", "-o", "json")
    return json.loads(output)


@mcp.tool()
def get_pods(namespace: str = "") -> Any:
    """Get pods in a namespace, or all namespaces if namespace is empty."""
    if namespace:
        output = _run_kubectl("get", "pods", "-n", namespace, "-o", "json")
    else:
        output = _run_kubectl("get", "pods", "-A", "-o", "json")
    return json.loads(output)


@mcp.tool()
def describe_pod(namespace: str, pod_name: str) -> str:
    """Describe a pod."""
    return _run_kubectl("describe", "pod", pod_name, "-n", namespace)


@mcp.tool()
def get_logs(namespace: str, pod_name: str, tail_lines: int = 100) -> str:
    """Get pod logs."""
    return _run_kubectl("logs", pod_name, "-n", namespace, "--tail", str(tail_lines))


@mcp.tool()
def get_deployments(namespace: str = "") -> Any:
    """Get deployments in a namespace, or all namespaces if namespace is empty."""
    if namespace:
        output = _run_kubectl("get", "deployments", "-n", namespace, "-o", "json")
    else:
        output = _run_kubectl("get", "deployments", "-A", "-o", "json")
    return json.loads(output)


@mcp.tool()
def rollout_status(namespace: str, deployment_name: str) -> str:
    """Get rollout status for a deployment."""
    return _run_kubectl("rollout", "status", f"deployment/{deployment_name}", "-n", namespace)


if __name__ == "__main__":
    mcp.run()
