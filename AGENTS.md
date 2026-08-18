# Watchalot Agent Guide

## Mission and source of truth

Watchalot is a community-first, watch-focused social network for watch content,
digital collections and valuations, and trusted peer-to-peer marketplace
transactions. Product behavior must remain evidence-based, reviewable, and safe
around high-value transactions and sensitive data.

The canonical product source is
`Watchalot_Complete_Master_PRD_Sections_1-63.pdf` (13 pages). Preserve it
unchanged. It defines accounts/privacy, social activity, collections,
identification, valuation, listings/search, offers/counters, transactions,
payment, shipping, inspection, authentication, reviews, notifications,
reporting, fraud controls, and administration.

The local MVP is an observed Python/Django JSON backend with SQLite, Django
sessions and CSRF, manual migrations, and a React JavaScript/Vite frontend.
It is loopback-only and synthetic. Do not infer production deployment, queue,
search service, storage service, CI topology, or live provider/webhook support
from this local implementation.

Read the PRD, `PLANS.md`, `docs/PLANS.md`, `docs/exec-plans/README.md`,
`docs/agents/AGENT_ROSTER.md`, and `docs/agents/WORKFLOW_AUDIT.md` before
editing. Link to canonical material rather than duplicating its contracts.

## Capability routing

- Lead coordination and significant delivery: `$feature-delivery`.
- Read-only repository reconnaissance: `$repository-audit`.
- Architecture, contracts, acceptance criteria, and compatibility: read-only
  Architect profile.
- Backend and frontend implementation: single workspace-write Builder.
- AI/watch-identification, valuation, and provider-output impact:
  `$ai-generation-evals`, with `$watchalot-evaluation` for narrow synthetic
  fixture and candidate scoring.
- Local checks and exact-SHA publication evidence: `$quality-gate`.
- Threat, authorization, privacy, secret, provider, and supply-chain review:
  `$security-review`.
- Final integration: Architect `CONFORMS`, independent Reviewer `APPROVE`, Lead
  implementation-completion decision, then optional separately authorized
  publication.

### Model-routing overlay

Model routing applies only after this workflow authorizes a role; it creates no
role, capability, permission, or gate. The primary coordinator and ordinary
review inherit `gpt-5.6-terra` at medium and high reasoning respectively;
Builder uses Terra high and Architect uses `gpt-5.6-sol` high. A temporary
security or high-risk generation Reviewer may use Sol high. Persistent
concurrency remains three.

Repository exploration uses the built-in read-only explorer with
`$repository-audit` on the Terra-medium default, never a persistent explorer
profile. Max reasoning is never persisted and may be selected manually only for
exceptional work. This overlay does not claim an already-running thread changes
models.

## Trust, data, and integration boundaries

- server-authoritative trust states are required. Never authorize from browser
  claims or let a client decide payment, identity, authentication, inspection,
  or review eligibility.
- A review requires a completed qualifying transaction. No shipping occurs
  before confirmed funds. Signature-confirmed delivery begins the 48-hour buyer
  inspection period. Offers and counteroffers expire after 24 hours.
- Separate and minimize legal name, date of birth, SSN, government ID, payment,
  bank, shipping, tax, and authentication documentation. Never use real
  identities, IDs, SSNs, payment data, or customer data in code, fixtures, or
  evidence. Avoid raw card storage; tokenized payment methods only.
- External listing data must be authorized/licensed and retain source
  provenance. Identification, valuation, and provider output must show
  confidence/uncertainty and request user confirmation or manual review rather
  than fabricate facts.
- Ordinary local work must not call Stripe, KYC, authenticators, external
  marketplaces, email, push, or AI providers. Adapters stay stubbed/disabled.
  No live payment, KYC, or authentication flow may be enabled until qualified legal,
  compliance, payment, privacy, tax, licensing, shipping, and
  authentication review approves it.
- Apply encryption, secure authentication, RBAC/MFA, document-access controls,
  audit/fraud controls, and secure backups when implementation is approved.

## Delivery workflow

For a significant feature, security change, architecture change, or generation
change:

1. Architect returns an approved read-only plan handoff covering contracts,
   risks, acceptance criteria, compatibility, rollback, files, and validation.
2. Lead immediately assigns one Builder and never writes overlapping feature
   files.
3. Builder's first repository write materializes the handoff in
   `docs/exec-plans/active/`; Builder re-reads it before implementation.
4. Builder performs only approved work and deterministic local verification.
5. Architect returns `CONFORMS` or `BLOCK`; only then does the independent
   Reviewer return `APPROVE` or `BLOCK`.
6. The same Builder resolves blockers and repeats affected checks.
7. After `CONFORMS` and `APPROVE`, the Lead decides implementation completion;
   the Builder records final evidence and moves the plan to `completed/`.
8. Publication is a separate authorization after local plan completion. An
   authorized publisher may stage/commit/push; every configured CI job must pass
   the exact candidate SHA before the Lead decides publication or merge.

## Commands and evidence

Run `python scripts/validate-harness.py`, `python -m unittest
scripts/test_verify.py`, `./scripts/verify.sh`, or `./scripts/verify.ps1` as
applicable to the plan. The local-MVP wrapper validates the harness, Django
checks/migration drift/coverage, frontend dependency tree/lint/coverage/build;
it never calls a live provider. Record exact commands, results, skipped checks, deviations, changed
files, evaluation impact, and residual risks. Local verification supports local
completion, not publication readiness.

## Engineering guardrails

- Make the smallest complete change. Update tests, evaluations, and canonical
  documentation whenever approved contracts change.
- Do not install dependencies, call live providers, execute generated
  automation, stage, commit, push, open a PR, merge, deploy, publish, or mutate
  connectors/apps without separate authorization.
- Generated output and provider output are untrusted. Validate structure,
  provenance, confidence, uncertainty, and semantic bounds before using it.
- Keep synthetic fixtures free of credentials, customer data, real IDs, SSNs,
  payment information, production selectors, raw provider payloads, and hidden
  reasoning.
- Do not weaken typing, validation, authorization, security controls, tests, or
  configured CI thresholds.
