# Architecture decisions for Ollama

## Decision 1 — Ollama is deployed as an infrastructure service

Ollama is treated as a platform service deployed on Kubernetes, not as an ad hoc process on a random VM.

Reason:
- better integration with the existing platform
- standard ingress and routing model
- persistence management through Kubernetes volumes
- easier long-term documentation and governance

## Decision 2 — Primary use case is secured engineering assistance

The first target is not a public AI application.
The first target is a secured backend for terminal-based engineering assistance.

Reason:
- aligned with the current DevOps and infrastructure project
- useful for documentation, shell help, and repo assistance
- avoids premature productization

## Decision 3 — Model data must be persistent and separate from the container lifecycle

Model files must survive pod recreation and version upgrades.

Reason:
- upgrades should not destroy downloaded model data
- persistent storage is required for practical reuse
- operational continuity matters more than ephemeral speed

## Decision 4 — Initial deployment remains simple

The first version should be:
- single replica
- CPU-based
- limited scope
- operationally understandable

Reason:
- current platform already has several active services
- local-path storage imposes practical constraints
- this phase is about usefulness and control, not scale

## Decision 5 — Claude Code-style usage is a design constraint

The deployment must be prepared for CLI-agent integration and not only basic API access.

Reason:
- this is the main operational use case currently targeted
- documentation and endpoint design should support that workflow
