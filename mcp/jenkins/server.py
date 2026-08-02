#!/usr/bin/env python3
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("jenkins-readonly")

SERVER_DIR = Path(__file__).resolve().parent
JENKINS_ENV = SERVER_DIR / "jenkins.env"


def _load_env_file() -> dict[str, str]:
    env = os.environ.copy()

    if JENKINS_ENV.exists():
        for raw_line in JENKINS_ENV.read_text().splitlines():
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


def _get_jenkins_config() -> tuple[str, str, str]:
    env = _load_env_file()

    url = env.get("JENKINS_URL", "").strip()
    user = env.get("JENKINS_USER", "").strip()
    token = env.get("JENKINS_API_TOKEN", "").strip()

    if not url or not user or not token:
        raise RuntimeError(
            "JENKINS_URL, JENKINS_USER, and JENKINS_API_TOKEN must be set. "
            "Create mcp/jenkins/jenkins.env or export them in your shell."
        )

    return url.rstrip("/"), user, token


def _build_job_api_path(job_path: str) -> str:
    parts = [part for part in job_path.split("/") if part]
    return "".join(f"/job/{quote(part, safe='')}" for part in parts)


def _api_get(path: str) -> requests.Response:
    base_url, user, token = _get_jenkins_config()

    response = requests.get(
        f"{base_url}{path}",
        auth=(user, token),
        timeout=60,
    )
    response.raise_for_status()
    return response


@mcp.tool()
def list_jobs() -> Any:
    """List top-level Jenkins jobs."""
    response = _api_get("/api/json?tree=jobs[name,url,color,_class]")
    return response.json()


@mcp.tool()
def last_build(job_path: str) -> Any:
    """Get metadata for the last build of a Jenkins job path, e.g. 'ollama.behnam.fr/dev'."""
    job_api = _build_job_api_path(job_path)
    response = _api_get(f"{job_api}/lastBuild/api/json")
    return response.json()


@mcp.tool()
def last_log(job_path: str) -> str:
    """Get the console log of the last build for a Jenkins job path."""
    job_api = _build_job_api_path(job_path)
    response = _api_get(f"{job_api}/lastBuild/consoleText")
    return response.text


@mcp.tool()
def build_info(job_path: str, build_number: int) -> Any:
    """Get metadata for a specific build number of a Jenkins job path."""
    job_api = _build_job_api_path(job_path)
    response = _api_get(f"{job_api}/{build_number}/api/json")
    return response.json()


if __name__ == "__main__":
    mcp.run()
