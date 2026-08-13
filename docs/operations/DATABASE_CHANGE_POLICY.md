# Database Change Policy

## Purpose

This policy defines the minimum controls for schema changes affecting the shared FastAPI/PostgreSQL platform.

The goal is to prevent a repository change, migration, rollback, restore, or deployment from silently damaging another consumer of the shared runtime or making production impossible to reconstruct.

## Source of truth

- `ben-edu/api-cluster-infra` is the canonical repository for the shared FastAPI platform migration history.
- Live PostgreSQL is the source of truth for current runtime state, not for unreviewed change history.
- A difference between Git and live state is drift and must be documented before remediation.
- Audit documentation is point-in-time evidence. Live state must be re-observed immediately before any production change because runtime state can change quickly.

## Alembic ownership

The authoritative migration chain is linear:

```text
<base>
  -> e2412789c190
  -> 9c0a54914c78
  -> d98dd8ec85a3
  -> 1a31ce608336
  -> fe56fa70289e
  -> 002a45a2ab69
  -> future revisions
```

Revision `002a45a2ab69` is a reconstruction from sanitized production DDL. The original migration file was not recovered. It must remain explicitly labeled as reconstructed.

All future shared-platform schema migrations must descend from `002a45a2ab69` unless a separately reviewed migration-baseline change is approved.

## Prohibited change patterns

The following are prohibited as normal operating practice:

- manual production DDL that is not represented by a reviewed migration;
- `alembic stamp` against a live database to hide or bypass schema drift;
- creating parallel Alembic heads without an explicit merge strategy;
- applying a migration from an uncommitted local workspace;
- using production as the first migration test environment;
- treating a repository boundary as proof of database or runtime isolation;
- destructive downgrade of the reconstructed `002a45a2ab69` revision;
- restoring a database directly over an active production database without a tested recovery runbook;
- changing database credentials or shared dependencies without mapping all consumers first.

Emergency actions require explicit owner authorization and must be followed by a Git reconciliation and incident record.

## Required validation for every schema migration

Before merge into a deployable branch, a migration must demonstrate:

1. a single coherent Alembic graph;
2. successful upgrade from an empty PostgreSQL 18 database;
3. correct behavior from the current authoritative revision;
4. deterministic structural comparison against the expected schema;
5. validation of tables, columns, types, nullability, defaults, primary keys, foreign keys, indexes, and extensions where relevant;
6. a documented downgrade or rollback policy;
7. no use of production application rows in validation;
8. no secret values in test artifacts or reports.

For the reconstructed `002a45a2ab69` revision, downgrade is intentionally unsupported because the original downgrade behavior is unknown and a structural downgrade would destroy project-memory data.

## Production gate

A migration being present in Git does not authorize production execution.

Before any production schema change, the following are mandatory:

- a documented backup method;
- a backup restored successfully into an isolated PostgreSQL 18 environment;
- integrity verification of the restored database;
- documented RPO and RTO;
- an approved recovery runbook;
- explicit abort conditions;
- staging or equivalent non-production validation;
- application compatibility checks;
- monitoring and health verification plan;
- explicit owner go/no-go approval.

If any gate is missing, the production change is blocked.

## Backup and rollback policy

Rollback is a data-recovery operation, not merely an Alembic downgrade.

For destructive or historically reconstructed revisions:

- do not rely on downgrade as the primary recovery mechanism;
- restore only from a verified backup using a tested isolated recovery procedure;
- preserve the failed database state when practical for investigation;
- validate schema, revision state, application health, and data integrity after recovery.

A backup file that has never been restored successfully is not considered a verified backup.

## Deployment authority

The existing Jenkins deployment relationship to the legacy repository remains unchanged until a separately approved cutover is completed.

The canonical repository does not gain production deployment authority merely because this migration is merged.

Jenkins cutover requires its own review of:

- repository source;
- migration behavior;
- credentials;
- image provenance;
- rollback path;
- shared database blast radius;
- explicit owner approval.

## Shared-platform boundary

The shared FastAPI/PostgreSQL platform must be managed as one runtime/data boundary even when multiple modules or projects are represented inside it.

Before a change, identify:

```text
repository -> routes -> models -> tables -> migrations -> image -> Jenkins job -> runtime
```

Independent applications with their own PostgreSQL workloads remain separate boundaries unless evidence shows a direct dependency.

## Secret handling

Never commit or publish:

- passwords;
- tokens;
- Docker authentication payloads;
- private keys;
- kubeconfig client material;
- complete credential-bearing connection strings.

Secret names, key names, credential IDs, image tags, digests, database names, schema names, and table names may be documented when required.

## Change workflow

Use this sequence for shared-platform database changes:

```text
Evidence -> isolated branch -> migration/test evidence -> pull request ->
backup/restore proof -> staging validation -> explicit production approval ->
controlled execution -> post-change verification
```

Never commit directly to `dev` or `main`.

## Current status

The reconstructed `002a45a2ab69` migration is an implementation remediation for the previously identified Git/live migration gap.

Its presence in a feature branch or pull request does not authorize:

- production migration;
- database stamp;
- Jenkins cutover;
- credential rotation;
- restore operation;
- Kubernetes change.

Those actions remain separately gated.
