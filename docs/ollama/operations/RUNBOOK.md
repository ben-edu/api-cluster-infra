# Ollama runbook

## Objective

Operate Ollama as a persistent Kubernetes service for local engineering assistance.

## Main responsibilities

- ensure pod health
- ensure model storage persistence
- validate API reachability
- control exposure path
- document installed models and intended usage

## Basic checks

Typical checks will include:

- namespace status
- pod status
- PVC status
- ingress status
- service reachability
- API response checks

## Operational concerns

Important points to monitor:

- memory usage
- CPU pressure
- storage growth due to model downloads
- node placement
- accidental public exposure without access control

## Change management

Any major change should be documented, especially:

- Helm values changes
- ingress changes
- model additions
- storage resizing
- exposure policy changes

## Expected future additions

This runbook will later include:

- install procedure
- upgrade procedure
- rollback notes
- model management commands
- troubleshooting commands
