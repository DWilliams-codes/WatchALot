# Watchalot workflow package audit

## Observed repository facts

The repository contains the agent kit, canonical 13-page
`Watchalot_Complete_Master_PRD_Sections_1-63.pdf`, and an observed local MVP:
Python/Django JSON endpoints with SQLite, Django session/CSRF authentication,
manual migrations `0001`–`0003`, and a React JavaScript/Vite frontend. The
frontend proxies loopback API/admin/authorized media requests. The provider
registry is demo-only and fails closed; no live provider configuration,
deployment topology, queue, external search, or webhook is present. WA-004
adds a Windows candidate-SHA verification workflow only: it has read-only
contents permission, immutable official action pins, CI-local dependency setup,
and the existing deterministic wrapper. It does not establish a remote run,
publication, or deployment topology.

The PRD describes a community-first watch social network with collections and
valuation plus a trusted peer-to-peer marketplace. It requires server-side trust
rules, strict sensitive-data separation, authorized external data with
provenance, and professional review before payment, KYC, or authentication
launches.

## Existing role and safety coverage

The durable profiles remain Architect, Builder, and Reviewer; Lead remains the
coordinator. Architect and Reviewer are read-only. One Builder is the sole
writer for overlapping work, materializes the active ExecPlan first, and owns
remediation. Architect `CONFORMS` precedes Reviewer `APPROVE`, then the Lead
decides local completion. Publication remains separately authorized and depends
on every configured CI check for the exact candidate SHA.

## WA-001 adaptation and WA-002 local MVP

WA-001 removes unsupported fixed runtime, database, migration, evaluation,
container, fixture, and CI-count claims. It establishes the PRD as canonical,
records Django/React JavaScript as targets only, and redirects the narrow
evaluation skill to synthetic watch-identification confidence, provenance,
valuation, and provider-output checks.

The deterministic harness continues strict profile/skill discovery, duplicate
checks, model routing and workflow invariants. It validates the PDF header,
EOF marker, 13-page object count, required local-MVP tree, migration files,
middleware/throttle presence, and Watchalot-specific guidance. The local wrapper
runs the harness, unit verifier, Django check/migration drift/compile/coverage,
and React dependency inspection/lint/all-source coverage/build without live
network or provider calls.

The configured CI workflow reports the candidate SHA and runs only on pull
requests and `candidate/**` pushes after an authorized future publication. It
must pass for the exact candidate SHA before a separate Lead publication or
merge decision; local verification and configuration alone remain local
evidence.

## Risks and follow-up

Payment/Stripe Connect design, ACH settlement, KYC, tax, money-transmission,
marketplace/escrow terminology, consumer protection, terms, privacy/retention,
SSN/identity handling, external-listing licenses, disputes, shipping liability,
and authenticator liability require qualified professional decisions. Ordinary
local work uses synthetic data and must not call live Stripe, KYC,
authentication, market, email, push, or AI providers.

The active WA-002 plan owns the local-demo authorization/privacy model, API
contracts, provider isolation, synthetic seed, and tests. Production payment,
identity, authentication, shipping, valuation, market, messaging, fraud, legal,
and compliance decisions remain excluded pending qualified professional review.
