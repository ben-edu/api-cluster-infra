# Migration Provenance

- **New repository:** api-cluster-infra
- **Legacy repository URL:** https://github.com/AFPA-Montpellier/afpa-infra-rebuild
- **Migration date (UTC):** 2026-08-02

## Source Snapshots

- **Legacy origin/main SHA:** 48a50d21f39d2cd7839873dfced9236bff334bf1
- **Legacy origin/dev SHA:** e2732ac40da654410f0f79c4ba0ce870829894d7

## Nature of Migration

This repository was created with a clean Git history. The `main` and `dev`
branches were populated by exporting the tracked tree snapshots of the
corresponding legacy branches and committing them as single, sanitized commits.

Old Git SHAs are intentionally not preserved in the new commit graph.
The legacy clone at `afpa-infra-rebuild` remains the historical reference
and was **not modified** during this migration.

## Intentionally Excluded

- `mcp/kubernetes/admin-kubeconfig.yaml` — real kubeconfig credential
- `kubernetes/fastapi-platform/jenkins-project-token-secret.yaml` — Kubernetes Secret containing a real token
- All `__pycache__/` directories

## Security Action Required

Rotate (revoke and reissue) the credential represented by the excluded legacy
`admin-kubeconfig.yaml`. That kubeconfig was present in the legacy Git history
and may have been exposed to anyone with access to the legacy repository or its
clones.

## Jenkins Note

The existing Jenkins job still points to the legacy AFPA repository
(`AFPA-Montpellier/afpa-infra-rebuild`). The new repository
(`ben-edu/api-cluster-infra`) currently has no Jenkins job or webhook.
