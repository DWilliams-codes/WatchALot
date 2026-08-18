# WA-005: Closed-beta production foundation

## Objective

Add the smallest fail-closed production foundation for a closed Watchalot beta
while preserving the synthetic local-demo contract and its server-authoritative
trust controls. The production profile is a configuration/operational boundary,
not authorization to activate payments, KYC, watch authentication, valuation,
market data, communications, marketplace transactions, public registration, or
any external provider.

The unchanged `Watchalot_Complete_Master_PRD_Sections_1-63.pdf` remains the
canonical product source. This plan does not change its requirements or claim
production readiness for high-risk marketplace capabilities.

## Approved scope

- Add fail-closed environment parsing and a production settings profile with
  explicit non-wildcard hosts/HTTPS origins, a strong non-demo secret, `DEBUG`
  disabled, persistent absolute SQLite/private-media paths outside the repository
  and temp locations, secure cookies/redirect/nosniff/frame/referrer policy,
  and HSTS/proxy behavior only when explicitly enabled.
- Add application-owned feature flags, checks, live/ready health endpoints,
  production preflight, and single-instance enforcement.
- Add an expiring, single-use, digest-only `BetaInvite` and disabled-by-default
  admin. Production permits closed-beta invitation registration only; all
  marketplace, search results, uploads, providers, and high-risk workflows must
  fail closed in direct backend routes and be exposed accurately in metadata.
- Add database-backed, hashed throttle buckets with cleanup in production while
  retaining the current in-memory local-demo throttle unchanged.
- Add only the approved migration, management commands, focused tests, minimal
  capability-aware UI/banner, documentation, and harness coverage.

## Non-goals and trust boundaries

Do not alter dependency manifests/lockfiles, provider implementations, PRD,
root SQLite/media, WA-004 evidence, or completed plans. Do not install
dependencies, call external services, use live data, stage, commit, push,
publish, deploy, configure a remote, or mutate connectors/apps.

Production remains server-authoritative. No browser capability claim authorizes
payments, identities, KYC, authentication, valuations, listings, offers,
transactions, reviews, shipping, search results, uploads, providers, or
communications. Invites store only a one-way digest; no customer, payment, ID,
SSN, tax, or authentication-document fixture is introduced.

## Acceptance criteria

1. A production profile fails closed without all required explicit environment
   values and passes Django deployment checks/preflight only with a disposable,
   isolated configuration.
2. Production metadata and direct routes accurately deny every excluded
   capability; local demo behavior remains unchanged.
3. Invitation registration requires an unexpired single-use digest match, and
   admin/public registration are disabled by default in production.
4. Production throttling is database-backed and hashed, with cleanup; local
   demo retains its in-memory throttle.
5. Tests, documentation, UI gating, and the harness cover the profile and its
   fail-closed contract. Local verification and focused disposable production
   checks pass without external calls.

## Validation and residual risk

Run the harness, verifier, full wrapper, focused backend/frontend tests, and
production `check --deploy`/preflight against a disposable absolute database and
private-media path outside the repository/temp. Stop and remove only the exact
disposable resources afterward. Exact-SHA CI, deployment, real provider calls,
and legal/compliance approval remain separate.

SQLite/single-instance enforcement is a bounded closed-beta safeguard, not a
high-availability architecture. The plan remains active until Architect
`CONFORMS`, independent Reviewer `APPROVE`, and the Lead completion decision.

## Handoff and evidence

Architect handoff: approved. Lead assigned this Builder as sole workspace
writer and explicitly deferred active blocked WA-004. This is the Builder's
first WA-005 repository write; it must be re-read before implementation.

### Builder implementation evidence (2026-08-17)

Implemented the approved closed-beta boundary only. New production settings
fail closed on missing/weak configuration, keep provider capabilities disabled,
and expose the disabled capability map through metadata. Direct production
routes for marketplace/search/upload operations return `capability_disabled`;
closed-beta registration consumes an unexpired one-way-digest invitation while
holding its database row lock. The local demo retains the prior in-memory
throttle and its existing provider isolation.

Changed files:

- `backend/config/env.py`, `backend/config/settings_production.py`, and
  `backend/config/urls.py` for explicit production configuration and disabled
  admin routing;
- `backend/core/{apps.py,checks.py,feature_flags.py,models.py,single_instance.py,
  throttle.py,urls.py}` plus `api/{auth.py,safety.py}`, migration
  `0005_closed_beta_foundation.py`, management commands
  `create_beta_invite`, `production_preflight`, and
  `purge_throttle_buckets`;
- focused `backend/core/tests/test_closed_beta_foundation.py` and the existing
  frontend demo-safety test for the closed-beta navigation banner/gating;
- `frontend/src/{App.jsx,components/AppShell.jsx,components/DemoSafetyBanner.jsx}`;
- `scripts/validate-harness.py`, `README.md`, `SECURITY.md`,
  `docs/ARCHITECTURE.md`, `docs/TESTING.md`, and
  `docs/PRODUCTION_CLOSED_BETA.md`.

Commands/results (all local; no install, external call, server, staging, commit,
or publication):

- `python scripts/validate-harness.py`: passed.
- `python -m unittest scripts/test_verify.py`: passed (4 tests).
- `backend/manage.py test core.tests.test_closed_beta_foundation`: passed (3
  tests). `backend/manage.py makemigrations --check --dry-run`: no changes.
- Full backend `backend/manage.py test core.tests`: passed (43 tests).
- `npm.cmd --prefix frontend run lint`: passed.
- `npm.cmd --prefix frontend run test:coverage`: passed (5 files, 18 tests;
  87% statements, 83.94% branches, 90.13% functions, 100% lines).
- `npm.cmd --prefix frontend run build`: passed.
- `./scripts/verify.ps1`: passed, exit 0; it reran the deterministic harness,
  verifier, Django checks/migration drift/backend suite, frontend lint/coverage,
  and Vite build.
- With disposable external paths and explicit synthetic environment values,
  `DJANGO_SETTINGS_MODULE=config.settings_production backend/manage.py check
  --deploy`: exit 0; `backend/manage.py production_preflight`: passed.

The disposable `wa005-production-check` directory (only an empty SQLite file)
was verified at its exact workspace-external path and removed after checks. No
server was started. `git diff --check` exited 0, but this newly initialized
repository has no baseline commit and all repository files are untracked, so it
cannot provide a reviewable source diff yet.

### Deviations and residual risks

- `check --deploy` emitted the expected `security.W004` warning because HSTS is
  deliberately disabled unless an explicit production environment setting
  enables it. A real deployment must explicitly enable and validate HSTS (and
  proxy SSL headers only where its trusted proxy is configured).
- SQLite plus a filesystem lock is suitable only for the bounded single-instance
  beta; it is not a high-availability or multi-instance production design.
- No exact-SHA CI run, deploy, legal/compliance approval, real provider call, or
  high-risk marketplace capability is implied by this local result.

Architect conformance, independent Reviewer verdict, and Lead completion
decision remain pending; keep this plan active.

### Builder remediation evidence (2026-08-17)

Addressed the Architect BLOCK findings without changing product scope. Closed-beta
registration now validates username/password before opening one atomic invite
transaction; it locks the invite, creates User/Profile, marks `used_at`, and
rolls back the invite on failed user/profile creation. Bounded SQLite lock
contention retries before a fail-closed response. Tests cover invalid, expired,
replayed, concurrent, username-conflict, weak-password, and CSRF cases.

The browser treats metadata as unverified until it receives explicit server
capabilities. Marketplace/listing/transaction/search routes then render a
non-mutating unavailable surface unless explicitly enabled; the local-demo test
fixtures now provide verified demo metadata. Closed-beta registration includes
an invitation field, while backend capability middleware remains authoritative.

Production middleware now follows `SecurityMiddleware`; proxy TLS headers are
accepted only from explicit configured IP/CIDR boundaries. Environment parsing
rejects weak/repetitive secrets, wildcards/leading-dot hosts, and invalid HTTPS
origins. Production throttling uses a dedicated HMAC secret, plural endpoint
scopes, database rows, bounded race handling, and cleanup. Transaction services
and the provider registry reject production mode directly. Readiness is
non-disclosing and checks database plus persistent media/lock paths; preflight
runs deploy checks, migration state, paths, disabled capabilities, and the
single-instance boundary. The operational runbook now records WSGI/TLS/proxy,
encrypted persistence, backup/restore, monitoring, secret, multi-instance,
photo processing, privacy, incident, and admin MFA/RBAC blockers.

Additional changed files are `backend/core/{proxy_trust.py,readiness.py}`, the
expanded closed-beta tests and frontend workflow/auth fixtures, plus this plan.
The harness now statically checks the additional production contracts.

Remediation validation (all local; no install, provider call, server, stage,
commit, push, or publication):

- Focused `backend/manage.py test core.tests.test_closed_beta_foundation`:
  passed, 10 tests.
- `python scripts/validate-harness.py`: passed; `python -m unittest
  scripts/test_verify.py`: passed, 4 tests; migration drift: no changes.
- Full `backend/manage.py test core.tests`: passed, 50 tests, 92% backend
  coverage.
- Frontend lint/build passed; coverage passed, 5 files/19 tests, 87.1%
  statements, 84.23% branches, 89.74% functions, and 100% lines.
- Full `./scripts/verify.ps1`: passed, exit 0.
- A disposable external SQLite/private-media directory was migrated under
  `config.settings_production`; `check --deploy` and `production_preflight`
  both exited 0. The exact disposable directory was then removed.

`check --deploy` reports only `security.W021` because HSTS preload remains off;
preload is deliberately not enabled by this bounded profile. The isolated
test-only preflight negative case also emits deployment warnings because it
intentionally disables redirect to exercise failure paths; neither warning
changes the actual production settings, which require redirect and secure
cookies. The remaining operational risks are unchanged: an explicit deployment
must select HSTS policy, use durable encrypted persistence and backup/restore,
and replace SQLite locking before multi-instance operation. This plan remains
active awaiting repeat Architect conformance and independent Reviewer approval.

### Narrow frontend conformance remediation (2026-08-17)

Production metadata now explicitly exposes `community: true` and
`collections: true` while retaining closed-beta marketplace/search/upload
denials. The UI treats every optional capability as disabled until verified
metadata explicitly enables it. Navigation is filtered item-by-item: an enabled
closed beta retains Home, Collection, Alerts, profile/session access, but has no
Marketplace, Transactions, Explore-marketplace, or Search controls. Collection
and watch routes receive the verified capability map; listing creation and photo
upload controls are absent unless their exact capability is true.

Changed files for this narrow remediation: `backend/core/feature_flags.py`,
`backend/core/tests/test_closed_beta_foundation.py`, `frontend/src/App.jsx`,
`frontend/src/components/AppShell.jsx`,
`frontend/src/pages/WorkflowPages.jsx` (therefore the Collection/Watch page
exports), `frontend/src/pages/AuthPage.jsx` from the prior closed-beta invite
surface, and frontend auth/workflow/theme/demo-safety tests. No provider,
database, migration, or external integration changed.

Focused frontend coverage passed: 5 files/21 tests; 87.29% statements, 86.18%
branches, 89.74% functions, 100% lines. Vite build passed. The full
`./scripts/verify.ps1` wrapper then passed with exit 0 (backend 50 tests and
frontend 21 tests). No server was started. This active plan still awaits
Architect `CONFORMS`, independent Reviewer `APPROVE`, and Lead completion.

## Final local completion verdict

Architect returned `CONFORMS` after the production-boundary and narrow frontend
remediations. The independent Reviewer returned `APPROVE`. The Lead decided
that WA-005 local implementation is complete on 2026-08-17.

Final evidence remains the deterministic local verification recorded above:
the lifecycle harness, verifier, backend suite (50 tests), frontend coverage
(21 tests), Vite build, and full `./scripts/verify.ps1` wrapper all passed.
The disposable production database/media validation was removed after use; no
server, provider, or external service was used.

This verdict does not authorize publication. There is no staged or committed
candidate, remote publication, exact-SHA CI evidence, deployment, real provider
activation, or legal/compliance approval. HSTS policy selection, durable
encrypted persistence/backup-restore operations, and a multi-instance
replacement for SQLite locking remain external operational blockers.
