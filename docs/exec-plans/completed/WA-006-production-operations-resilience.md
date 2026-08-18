# WA-006: Production operations resilience

## Objective

Add a fail-closed, stdlib/Django-only operational foundation for the closed-beta
profile: privacy-minimized request observability and authenticated offline
SQLite/media backup verification. This is not a production deployment,
publication, provider activation, or change to product trust states.

## Approved scope

- Add generated request IDs, context-local request correlation, allowlisted
  one-line JSON stdout events, response correlation headers, and safe fallback
  logging that never emits request content or confidential operational data.
- Add offline operations helpers and management commands for authenticated SQLite
  backups, isolated restore rehearsals, private-media manifests, and fixed-shape
  operations status; production preflight must validate roots/keys/access without
  creating files or directories.
- Preserve the closed-beta single-instance boundary except for the exact
  read-only/backup command allowlist. Validate SQLite integrity/FKs/migrations,
  HMAC/SHA manifests, media traversal/symlink/change defenses, atomic writes,
  fsync, and no-overwrite/no-live-restore rules.
- Add adversarial local tests, deterministic harness checks, and operator
  runbooks for observability, backup/restore, and incident response.

## Bounds and trust contracts

Do not modify models, migrations, frontend, dependencies, providers, PRD, root
database/media, WA-004, or completed plans. Do not install dependencies, call
external services, use real data, stage/commit/push/publish/deploy, or configure
external applications. Operations output must minimize confidential data:
logs/status/verification failures exclude paths, filenames, counts, keys,
secrets, request content, identities, IPs, SQL, exceptions, and versions.

Backups require explicit strong HMAC material and persistent distinct roots
outside repository and temporary paths. Restore rehearsal targets must be new
isolated files and never replace configured/live databases. No retention or
automatic deletion is authorized.

## Acceptance and validation

1. Every response has a generated 32-hex request ID and only allowlisted JSON
   observability fields reach stdout.
2. Offline operations reject unsafe/tampered/corrupt/stale/path-escape inputs
   without touching live configured state.
3. Preflight/status stay fail-closed and non-disclosing; command lock bypass is
   constrained to the approved operation commands.
4. Adversarial tests, harness, full wrapper, and disposable production backup,
   restore rehearsal, manifest verification, deliberate corruption failures, and
   cleanup all pass with exact evidence recorded.

## Handoff and lifecycle

Architect handoff: approved. The Lead assigned this sole Builder. This is the
first WA-006 repository write and must be re-read before implementation. Keep
this plan active until Architect `CONFORMS`, independent Reviewer `APPROVE`, and
the Lead completion decision. Exact-SHA CI, publication, and deployment remain
separate authorization.

## Builder implementation evidence (pending review)

Implemented the approved bounded foundation in `backend/core/observability.py`,
`backend/core/operations/`, the five management commands, production settings,
preflight/lock handling, focused resilience tests, the validation harness, and
the three operator runbooks. No model, migration, frontend, dependency,
provider, PRD, root-database/media, WA-004, or completed-plan change was made.

### Commands and exact local outcomes

- `.venv\\Scripts\\python.exe scripts\\validate-harness.py` — passed.
- `.venv\\Scripts\\python.exe -m unittest scripts\\test_verify.py` — passed,
  4 tests.
- `.venv\\Scripts\\python.exe backend\\manage.py test core.tests` — passed,
  54 tests (including the four new resilience tests).
- `npm run lint`, `npm run test:coverage`, and `npm run build` in `frontend/` —
  passed. Frontend coverage: 87.29% statements, 86.18% branches, 89.74%
  functions, and 100% lines; 21 tests passed.
- `./scripts/verify.ps1` — exit 0. It repeated the deterministic harness,
  verifier, Django checks/migration drift/tests, frontend dependency/lint/
  coverage/build checks; the wrapper reported 54 backend and 21 frontend tests.
- An isolated synthetic production-root sequence (outside the repository and
  outside temporary paths) ran `migrate --noinput`, `production_preflight`,
  `backup_sqlite localcheck`, `rehearse_sqlite_restore localcheck
  isolatedrestore`, `build_media_manifest localmedia`, and
  `verify_media_manifest localmedia`; each exited 0. `operations_status`
  returned only the fixed readiness values. Deliberately replacing the media
  manifest made `verify_media_manifest` fail nonzero with the generic
  `media_manifest_verification_failed` result. The exact isolated root was
  inspected and removed afterward; no server process was started.

### Deviations and residual risks

- Django `check --deploy` during the isolated preflight emitted the existing
  `security.W021` warning because HSTS preload is unset. This is documented
  deployment hardening work, not a relaxed runtime check; preflight otherwise
  passed.
- Local verification is not exact-candidate-SHA CI, deployment, a restore into
  a real environment, or an operational approval. Operators must provision
  secret-managed HMAC material and independent, durable encrypted backup and
  rehearsal storage before any production use.
- The implementation is ready only for Architect conformance and independent
  review. This plan remains active; no publication, staging, commit, push, or
  external interaction occurred.

## Builder remediation evidence (Architect BLOCK follow-up; pending re-review)

The backup/restore path now validates SQLite quick-check, foreign keys, and the
current migration leaf set on both source and verified temporary copy; failures
clean only the exact partial/final artifacts owned by that invocation. Restore
rehearsals validate into a new partial then atomically publish. Artifact roots
now reject `lexists`/broken symlinks, containment in either direction, and
database/media/lock collisions; private POSIX modes are enforced where the
platform supports them. Media manifests publish through exclusive private,
fsynced atomic writes and compare the complete verified file set, rejecting
extra, missing, changed, symlinked, escaped, or mutating entries.

Operations status now verifies readiness, private roots/HMAC, configured SQLite
integrity/migration leaves, and the explicitly configured media manifest before
returning a fixed non-disclosing shape. Observability bounds malformed method,
resolver, status, and duration values; generated IDs are context-safe and
production logger propagation is disabled to prevent raw-record bypasses. The
operator runbooks now cover cadence ownership, rehearsal evidence, key rotation,
containment/recovery/escalation, and the off-host/encrypted independent-storage
limits that this local implementation cannot supply.

### Remediation validation

- `.venv\\Scripts\\python.exe backend\\manage.py test
  core.tests.test_operations_resilience` — passed: 8 tests, one symlink test
  skipped because this Windows environment does not permit creation of a
  synthetic symlink. All non-platform-specific traversal, tamper, extra/missing
  media, stale migration, FK-invalid, corrupt SQLite, HMAC, status, cleanup,
  and observability cases passed.
- `.venv\\Scripts\\python.exe scripts\\validate-harness.py`,
  `.venv\\Scripts\\python.exe -m unittest scripts\\test_verify.py`, and
  `.venv\\Scripts\\python.exe backend\\manage.py test core.tests` — passed;
  58 backend tests, one platform-specific symlink skip. The pre-existing
  test-only W008/W021 Django warnings remain as above.
- Isolated synthetic production sequence passed: migrate, preflight, backup,
  verified new-target restore rehearsal, private-media manifest build/verify,
  and `operations_status` (all ready). Adding an extra synthetic media file made
  manifest verification fail nonzero and made `operations_status` return its
  fixed `media=unavailable` value with a nonzero command result. The exact
  isolated root was removed after inspection.
- `./scripts/verify.ps1` — exit 0 after remediation: deterministic harness,
  unit verifier, migration drift/checks, 58 backend tests (one platform skip),
  and frontend lint/coverage/build. Frontend remained 21 tests with 87.29%
  statements, 86.18% branches, 89.74% functions, and 100% lines.

The Windows symlink-creation privilege limitation is a bounded residual test
environment deviation; the implementation explicitly uses `lstat`/`lexists`
and rejects symlink entries and roots. This active plan remains pending repeat
Architect conformance and independent Reviewer approval; no publication action
occurred.

## Builder remediation evidence (atomic claim follow-up; pending re-review)

Each backup SQLite artifact and its manifest, each restore target, and each
media manifest now acquires its own private tokenized `O_EXCL` claim before any
partial is written. Publication uses a hard-link publish step that fails if the
final name exists; it never uses overwrite-capable replacement. Cleanup first
proves the marker token belongs to the current invocation, so a loser cannot
remove another invocation's partial, claim, or final artifact.

Configured persistent paths now inspect every original path component with
`lexists`/`lstat` before resolve, rejecting live or broken symlinks for database,
media, backup, rehearsal, and lock configurations. The runtime root/lock path
checks apply the same policy. The exact operational allowlist remains the five
backup/read-only commands; ordinary and unknown production commands acquire the
single-instance lock and a pre-existing lock fails closed.

### Atomic-claim validation

- Focused resilience test suite passed: 11 tests, with one Windows-only actual
  symlink creation skip. It includes same-name concurrent backup, restore, and
  manifest races: exactly one succeeds, the winner remains valid, and the
  second invocation fails without cleanup of winner artifacts. Synthetic
  `lexists`/`islink` parser tests cover link rejection without relying on that
  Windows privilege.
- Harness and verifier passed; full `backend\\manage.py test core.tests` passed
  61 tests with the single platform symlink skip. An initial retry exposed a
  pre-existing concurrent-invite throttle-state flake (`[429, 429]`); a clean
  rerun passed without application change.
- A disposable production process-level same-name backup race exited `0,1`;
  the winning backup and signed manifest supported a successful isolated restore
  rehearsal. The exact disposable root was inspected and removed afterward.
- `./scripts/verify.ps1` passed with exit 0: full Django/harness checks and
  frontend lint/coverage/build (21 frontend tests; 87.29% statements, 86.18%
  branches, 89.74% functions, 100% lines).

The active plan is ready only for repeat Architect conformance and independent
Reviewer approval. No staging, commit, push, provider interaction, deployment,
or publication occurred.

## Builder remediation evidence (Reviewer BLOCK follow-up; pending re-review)

The production preflight now checks the *original configured* SQLite spelling
component-by-component before any Django connection: it rejects live/broken
symlinks and Windows junction/reparse points, requires an existing regular
file, and then performs read-only SQLite integrity, foreign-key, and migration
leaf validation. Artifact claims, partials, and finals apply the same reparse
check before use. The operational lock bypass is limited to an argv resolved to
the repository `backend/manage.py` with exactly one of the five approved
operations commands; WSGI/non-management lookalikes and all ordinary commands
take the lock.

The concurrent invitation regression isolates cache and persisted throttle
state per test and gives each worker a distinct request identity. SQLite write
contention is retried within the bounded throttle operation rather than being
reported as a spurious throttling result. This does not relax production rate
limits or any invite validation/transaction boundary.

### Reviewer-remediation validation

- `.venv\\Scripts\\python.exe backend\\manage.py test
  core.tests.test_operations_resilience core.tests.test_closed_beta_foundation`
  — passed: 22 tests, 1 Windows-only actual-symlink skip. It covers missing
  original DB paths without a connection or parent creation, mocked junction
  rejection, exact management-entrypoint lock bypass, existing-lock failure,
  and concurrent invite isolation.
- Three consecutive clean invocations of
  `.venv\\Scripts\\python.exe backend\\manage.py test core.tests` each passed
  on their first attempt: 62 tests, 1 platform symlink skip (23.625 s,
  23.626 s, and 24.689 s). No retry-dependent successful run was used.
- A disposable synthetic production-root sequence first ran
  `production_preflight` with a missing database. It failed nonzero with the
  generic database error and the missing parent remained absent. After creating
  only disposable roots and migrating a synthetic SQLite file, preflight,
  backup, isolated restore rehearsal, media-manifest build, and verification
  succeeded. Adding one synthetic extra media file made verification and
  `operations_status` fail nonzero with fixed non-disclosing output. The exact
  disposable root was then removed and its absence confirmed.
- `./scripts/verify.ps1` — exit 0 after this remediation. It passed the
  deterministic harness, 4 verifier tests, Django checks/migration drift and
  62 backend tests (one platform skip), followed by the existing frontend
  dependency, lint, coverage, and build checks.

### Residual risks and deviations

- One initial disposable command used deliberately synthetic secrets that did
  not satisfy the production entropy validator; it aborted before application
  initialization and its exact root was removed. The recorded sequence above
  reran with validator-compliant synthetic material.
- Windows did not grant actual symlink-creation privilege, so that one
  adversarial case remains skipped; explicit `lstat`/`lexists` checks plus
  synthetic `isjunction` coverage execute on this platform.
- The disposable production preflight retains the existing Django `security.W004`
  HSTS warning where HSTS is intentionally not enabled. No deployment,
  publication, real operational storage, secret-manager integration, or
  provider interaction was performed. This active plan remains pending repeat
  Architect conformance and independent Reviewer approval.

## Builder remediation evidence (final narrow Reviewer follow-up; pending re-review)

`management_entrypoint()` now resolves only
`settings.BASE_DIR / "backend" / "manage.py"`, which is the real repository
management entrypoint; it no longer treats a nonexistent repository-root
`manage.py` as authoritative. The exact-lock regression asserts that this real
path is a file. For every approved command, an already-existing lock remains
byte-for-byte unchanged while the command bypasses it. Ordinary/unknown
commands and both bare and backend `wsgi.py` lookalikes fail closed against the
same pre-existing lock.

### Final narrow validation

- Focused operations/closed-beta tests passed: 22 tests, 1 Windows-only
  actual-symlink skip.
- Three clean first-attempt backend runs passed: 62 tests, 1 platform skip
  each (25.983 s, 27.495 s, and 27.213 s). No full-suite retry was needed.
- Captured interactive `./scripts/verify.ps1` rerun after this source/test
  change exited explicitly as `VERIFY_EXIT=0`; its final success line was
  `Watchalot agent-kit verification passed.` It ran the deterministic harness,
  4 verifier tests, Django checks/migration drift and 62 backend tests (one
  platform skip), then frontend dependency tree, lint, 21 coverage tests, and
  build.

No scope beyond `backend/core/single_instance.py`, its focused test, and this
active evidence plan changed in this final follow-up. The plan stays active
pending Architect `CONFORMS`, independent Reviewer `APPROVE`, and Lead decision;
no staging, commit, push, deployment, or external interaction occurred.

## Final local completion decision

- Architect final verdict: `CONFORMS`.
- Independent Reviewer final verdict: `APPROVE`.
- Lead decision: WA-006 local implementation is complete. This record may now
  move from `active/` to `completed/`.

Completion is strictly local evidence. Publication remains unauthorized and
blocked on separately authorized candidate-SHA staging/commit/push, configured
exact-SHA CI, and a later Lead publication decision. Deployment remains blocked
on provisioned and reviewed secret management, durable encrypted off-host
backup/rehearsal storage, real operational ownership/runbooks, and the required
security/compliance review; none of those external actions occurred here.
