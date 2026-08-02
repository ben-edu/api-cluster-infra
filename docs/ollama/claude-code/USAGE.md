# Claude Code usage with Ollama

## Goal

Use Claude Code-style terminal assistance with a local model served by Ollama.

## Intended workflow

A coding assistant running inside a Linux VM should be able to:

- inspect the local Git repository
- read and propose edits for Markdown documentation
- help navigate infrastructure code
- assist with shell commands and troubleshooting
- work against a local or secured Ollama API endpoint instead of a remote cloud API when possible

## Expected repository context

The assistant is expected to understand that this repository contains several infrastructure domains:

- `ansible/`
- `terraform/`
- `kubernetes/`
- `monitoring/`
- `docs/`
- `applications/`

## Expected assistant behavior

The assistant should:

- prefer small, safe, reviewable changes
- explain infrastructure changes before applying them
- avoid destructive actions unless explicitly requested
- keep documentation aligned with the real platform state
- help produce clear operational Markdown files

## Main expected tasks

Examples:

- explain Kubernetes manifests
- help prepare Helm values files
- draft operational runbooks
- help structure architecture documentation
- assist with Jenkins pipeline evolution
- help compare runtime state with declarative repo state

## Non-goals

This setup is not primarily intended for:

- public anonymous AI access
- chatbot product exposure
- high-scale inference serving
- GPU cluster orchestration at this stage

## Notes

The local model may not behave exactly like a cloud-hosted frontier model.
This setup is intended first as a practical local engineering assistant.
