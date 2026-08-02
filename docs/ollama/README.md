# Ollama on Kubernetes

This section documents the deployment and usage of Ollama inside the AFPA infrastructure project.

## Purpose

The goal is not only to deploy Ollama as a standalone AI service, but to provide a local LLM backend that can be used by terminal-based coding assistants and CLI agents, especially Claude Code-compatible workflows.

## Main use case

The target use case is:

- run Ollama inside the Kubernetes cluster
- expose it in a controlled way for internal or secured access
- use a local model as the inference backend
- connect CLI coding agents to this local backend
- help with:
  - repository exploration
  - Markdown documentation drafting
  - shell and terminal assistance
  - code reading and refactoring support
  - infra-related operational help

## Scope

This documentation covers:

- architecture decisions
- Helm-based deployment
- operational runbook
- Claude Code usage expectations
- future integration possibilities with Jenkins, Harbor, and GitOps workflows

## Important note

Ollama is treated here as a model serving backend, not as a replacement for the whole CI/CD chain.
Jenkins, GitHub, Harbor, and Kubernetes remain the core platform components.
