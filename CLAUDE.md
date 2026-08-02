# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains an infrastructure rebuild project for AFPA (stage). The goal is to reproduce architecture and service catalog requirements using personal OVH infrastructure.

Key components:
- **FastAPI application**: Full-stack web platform (backend + frontend) with PostgreSQL, deployed via Docker Compose locally and Kubernetes in production.
- **Kubernetes**: Manifests using Kustomize with base/overlays (dev/prod) for the FastAPI platform, plus additional services (BookStack, Keycloak, Vault, Vaultwarden, Ollama, OpenProject).
- **Infrastructure as Code**: Terraform for provisioning, Ansible for configuration management.
- **CI/CD**: Jenkins pipeline building Docker images, pushing to Harbor registry, deploying via Kustomize to Kubernetes.
- **Monitoring**: Grafana Alloy, Loki, and Kube Prometheus Stack.

## FastAPI Application

Located in `applications/fastapi-platform/`. The backend is a Python FastAPI service, the frontend is a React/Vite/TypeScript app.

### Backend Development

**Set up environment:**
```bash
cd applications/fastapi-platform/backend
uv sync
source .venv/bin/activate
```

**Run tests:**
```bash
bash scripts/test.sh            # Run pytest with coverage
bash scripts/tests-start.sh     # Run tests with pre‑start checks
bash scripts/lint.sh            # mypy + ruff check + format check
bash scripts/format.sh          # auto‑fix linting and format code
```

**Database migrations:**
```bash
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

**Local Docker Compose stack:**
```bash
cd applications/fastapi-platform
docker compose up -d            # Start backend, frontend, db, adminer
docker compose exec backend bash   # Enter backend container
docker compose watch            # Watch for changes (live reload)
```

**Generate OpenAPI client for frontend:**
```bash
bash scripts/generate-client.sh   # From project root
# or manually:
bun run generate-client          # Inside frontend/ with openapi.json present
```

### Frontend Development

**Set up:**
```bash
cd applications/fastapi-platform/frontend
bun install
bun run dev                     # Development server at http://localhost:5173
```

**End‑to‑end tests (Playwright):**
```bash
bunx playwright test            # Run tests
bunx playwright test --ui       # Interactive UI mode
```

## Kubernetes Deployment

Kubernetes resources are organized with Kustomize:

- `kubernetes/fastapi-platform/base/` – common resources
- `kubernetes/fastapi-platform/overlays/dev/` – development overlay
- `kubernetes/fastapi-platform/overlays/prod/` – production overlay

**Render a specific overlay:**
```bash
kubectl kustomize kubernetes/fastapi-platform/overlays/dev
```

**Apply an overlay:**
```bash
kubectl apply -k kubernetes/fastapi-platform/overlays/dev
```

**Check rollout status:**
```bash
kubectl rollout status deployment/backend -n fastapi-platform-dev
```

The Jenkins pipeline automatically builds images, updates the `newTag` in the overlay’s `kustomization.yaml`, and applies the manifests.

## Infrastructure as Code

### Terraform

Terraform modules are in `terraform/modules/`. Environments are defined under `terraform/environments/`.

**Plan/apply for an environment:**
```bash
cd terraform/environments/<env>
terraform init
terraform plan
terraform apply
```

### Ansible

Ansible playbooks and roles are in `ansible/`. The inventory is split between `ansible/inventories/lab` (active lab) and static files.

**Run a playbook:**
```bash
cd ansible
ansible-playbook -i inventories/lab playbooks/ping.yml
```

## CI/CD – Jenkins Pipeline

The `Jenkinsfile` defines a multibranch pipeline that:

1. Builds backend and frontend Docker images
2. Pushes them to Harbor registry (`harbor.proxbenovh.cloud`)
3. Updates the Kustomize overlay with the new image SHA tag
4. Applies the manifests to the target Kubernetes cluster (dev/prod)
5. Validates rollout and endpoint health
6. Syncs the updated tag back to Git

**Manual trigger:** Push to `dev` or `main` branch (or use Jenkins UI).

## Monitoring Stack

Pre‑rendered Helm values and Alloy configurations are in `monitoring/`:

- `kube-prom-stack-rendered.yaml` – Prometheus Operator + Grafana
- `alloy-rendered.yaml` – Grafana Alloy (telemetry collector)
- `loki-rendered.yaml` – Loki logs

Apply with `kubectl apply -f monitoring/<file>.yaml` after ensuring the monitoring namespace exists.

## Secrets Management

- Kubernetes secrets are **not** committed (see `kubernetes/fastapi-platform/secret.example.yaml`).
- Terraform variables and Ansible private inventories are excluded via `.gitignore`.
- Never commit `.env`, `*.tfvars`, `*.kubeconfig`, or any file containing passwords/keys.

## Useful Scripts

- `infrastructure/scripts/deploy-ollama.sh` – Deploy Ollama with Helm
- `integrations/jenkins/jenkins_api.sh` – Jenkins API helper

## Notes

- The main branch is `main`. Development happens on `dev`; `main` is for production.
- Jenkins sync commits are tagged with `[skip ci]` to avoid pipeline loops.
- The backend uses SQLModel (ORM) and Alembic for migrations.
- The frontend uses TanStack Query and TanStack Router.

