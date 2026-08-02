#!/usr/bin/env bash
set -euo pipefail

RELEASE_NAME="ollama"
NAMESPACE="ollama"
CHART_REPO_NAME="ollama-helm"
CHART_REPO_URL="https://otwld.github.io/ollama-helm/"
CHART_NAME="${CHART_REPO_NAME}/ollama"
VALUES_FILE="kubernetes/ollama/ollama-values.yaml"
NAMESPACE_FILE="kubernetes/ollama/namespace.yaml"

echo "=== Validate repo files ==="
test -f "${VALUES_FILE}"
test -f "${NAMESPACE_FILE}"

echo "=== Kubernetes client version ==="
kubectl version --client

echo "=== Helm version ==="
helm version

echo "=== Add / update Helm repo ==="
helm repo add "${CHART_REPO_NAME}" "${CHART_REPO_URL}" >/dev/null 2>&1 || true
helm repo update

echo "=== Apply namespace declaratively ==="
kubectl apply -f "${NAMESPACE_FILE}"

echo "=== Helm upgrade/install Ollama ==="
helm upgrade --install "${RELEASE_NAME}" "${CHART_NAME}" \
  --namespace "${NAMESPACE}" \
  -f "${VALUES_FILE}"

echo "=== Post-deploy checks ==="
kubectl get pods -n "${NAMESPACE}" -o wide
kubectl get svc -n "${NAMESPACE}"
kubectl get ingress -n "${NAMESPACE}" || true
kubectl get pvc -n "${NAMESPACE}" || true
