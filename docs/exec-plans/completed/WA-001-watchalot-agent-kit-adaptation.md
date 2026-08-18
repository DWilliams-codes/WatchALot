# WA-001: Watchalot agent-kit adaptation

## Objective and source

Adapt the portable legacy agent kit to the Watchalot product without
changing its four-role delivery function, its three specialist profiles, or its
approval gates. The canonical product source is
`Watchalot_Complete_Master_PRD_Sections_1-63.pdf` (13 pages); it is read-only
source material and must remain byte-for-byte untouched.

The target implementation stack selected by the user is Python/Django for the
backend and React JavaScript for the frontend. This plan records target
technology only: no application implementation, inferred implementation, or
unobserved infrastructure claim is in scope.

## Approved scope

- Replace legacy product, stack, source, evaluation, harness, and fixed
  seven-CI assumptions in the agent kit with evidence-backed Watchalot guidance.
- Preserve the community-first watch social network, digital collection and
  valuation, and trusted peer-to-peer marketplace domains from the PRD.
- Preserve core trust invariants: server-authoritative trust states; reviews
  only after a completed transaction; no shipping before confirmed funds;
  signature-confirmed delivery starts the 48-hour inspection period; and offers
  and counteroffers expire after 24 hours.
- Preserve strict protection of private identity, government ID, SSN, payment,
  shipping, tax, and authentication data. Ordinary local work uses synthetic
  data only. Live Stripe, KYC, authentication, external market, email, push,
  or AI integrations are disabled/prohibited pending professional approval.
- Atomically rename the legacy narrow evaluation skill to
  `$watchalot-evaluation`, keeping
  its narrow synthetic evaluation role for watch-identification confidence,
  provenance, valuation, provider outputs, uncertainty confirmation, and
  prevention of fabricated facts.
- Retain strict harness discovery and workflow/model invariants, while adding
  source-PDF integrity checks and removing obsolete product/runtime/CI claims.

## Explicit non-goals

- Do not implement Django, React, APIs, databases, authentication, payments,
  KYC, AI, market feeds, email, push, webhooks, migrations, storage, queues,
  search, deployment, or CI topology.
- Do not alter `.codex/config.toml`, `scripts/verify.ps1`, `scripts/verify.sh`,
  the source PDF, dependency manifests, or external state.
- Do not install dependencies, call live providers, execute generated
  automation, stage, commit, push, publish, deploy, or mutate connectors/apps.

## Contracts and compatibility

Watchalot is a community-first, watch-focused social network that supports
accounts/privacy, social content, collections, identification, valuation,
listings/search, offers/counters, transactions, payment, shipping, inspection,
authentication, reviews, notifications, reporting, fraud prevention, and
administration. External data must be authorized/licensed and retain
provenance. Security expectations include encryption, secure authentication,
RBAC/MFA, tokenized payments, document controls, audit/fraud controls, and
backups; raw card data must not be stored.

The PRD requires qualified legal, compliance, payment, privacy, tax, licensing,
shipping, and authentication review before any live payment/KYC/authentication
flow. Unknowns remain unknown: database, API library, auth mechanism, React
tooling, deployment, storage, queue, search, providers/webhooks, migrations,
and configured CI topology.

Compatibility is limited to the workflow: retain Lead, Architect, Builder, and
Reviewer boundaries; Architect and Reviewer remain read-only; one Builder owns
overlapping edits; the Builder's first write is the active plan; Architect
conformance precedes independent Reviewer approval; the Lead decides local
completion; and publication remains separately authorized and requires every
configured exact-SHA check. Rollback is a reversible documentation/tooling
revert, leaving the PDF and runtime implementation untouched.

## Files and ordered implementation

1. Materialize and re-read this active plan before any other repository write.
2. Update root/project planning and workflow documentation: `AGENTS.md`,
   `AGENT_KIT_SETUP.md`, `PLANS.md`, `docs/PLANS.md`,
   `docs/exec-plans/README.md`, `docs/agents/AGENT_ROSTER.md`,
   `docs/agents/WORKFLOW_AUDIT.md`, and `.github/pull_request_template.md`.
3. Update the three specialist profiles:
   `.codex/agents/{architect,builder,reviewer}.toml`; do not change
   `.codex/config.toml`.
4. Update `feature-delivery`, `repository-audit`, `ai-generation-evals`,
   `quality-gate`, and `security-review`, including their `agents/openai.yaml`.
   Atomically rename the legacy narrow-evaluation directory to
   `.agents/skills/watchalot-evaluation` and update its frontmatter, manifest,
   content, and every reference.
5. Adapt `scripts/validate-harness.py` and `scripts/{verify,test_verify}.py`.
   Preserve strict discovery, duplicate, model, workflow, PDF header/EOF, and
   13-page checks; remove obsolete runtime, source, container, and
   seven-CI claims.
6. Run the approved deterministic checks and search adapted surfaces for stale
   legacy terms. Record actual results, deviations, skipped checks, changed
   files, and residual risks here for Architect conformance and independent
   Reviewer review. Do not move this plan yet.

## Acceptance criteria

- All adapted instructions identify Watchalot and cite the PRD as canonical.
- The PDF is unchanged; its professional-review launch prohibition is retained.
- Python/Django and React JavaScript are identified as target technologies, not
  observed implementation.
- No database, provider, auth, CI-count, or other unobserved architecture is
  invented; live integrations are impossible in ordinary local workflow.
- No sensitive fixtures or real SSN/ID/payment/customer data are permitted.
- `$watchalot-evaluation` replaces the legacy narrow evaluation skill atomically and
  preserves narrow synthetic scoring responsibilities.
- Four role boundaries, three specialist profiles, routing/concurrency of
  three, single-writer lifecycle, conformance-before-review, Lead completion,
  and separately authorized publication remain intact.
- Harness and approved local checks pass without installing dependencies or
  contacting a live integration.

## Validation plan

Run, without dependency installation or live integrations:

```text
python scripts/validate-harness.py
python -m unittest scripts/test_verify.py
.\scripts\verify.ps1 -HarnessOnly
.\scripts\verify.ps1
rg stale terms across adapted surfaces
```

The first four checks are adaptation-stage checks only; application runtime
checks are deferred until a later approved MVP plan exists.

## Risks and evidence status

Residual product risks remain the PRD's unapproved payment, KYC, tax, legal,
licensing, shipping, and authenticator decisions. No live providers, sensitive
data, customer data, or generated automation will be used. Completion evidence,
Architect conformance, Reviewer verdict, and Lead completion decision are
pending.

## Builder implementation and local evidence (2026-08-15)

Implemented the approved agent-kit adaptation only. The canonical PDF was read
and validated but never written. The evaluation skill was atomically renamed to
`watchalot-evaluation`; its legacy directory was removed after its files moved.
The six-skill set, three specialist profiles, role permissions, models,
concurrency of three, first-write plan rule, Architect-before-Reviewer gate, and
separate publication gate are retained.

Changed files:

- `AGENTS.md`, `AGENT_KIT_SETUP.md`, `PLANS.md`, `docs/PLANS.md`,
  `docs/exec-plans/README.md`, `docs/agents/AGENT_ROSTER.md`, and
  `docs/agents/WORKFLOW_AUDIT.md`.
- `.codex/agents/architect.toml`, `.codex/agents/builder.toml`, and
  `.codex/agents/reviewer.toml`; `.codex/config.toml` is unchanged.
- `SKILL.md` and `agents/openai.yaml` for `feature-delivery`,
  `repository-audit`, `ai-generation-evals`, `quality-gate`, and
  `security-review`; renamed counterparts under
  `.agents/skills/watchalot-evaluation/`.
- `.github/pull_request_template.md`, `scripts/validate-harness.py`,
  `scripts/verify.py`, and `scripts/test_verify.py`.

Observed deterministic verification:

```text
python scripts/validate-harness.py
PASS: Watchalot harness validation passed: 3 specialist profiles, 6 skills,
and canonical 13-page PRD.

python -m unittest scripts/test_verify.py
PASS: Ran 4 tests in 0.001s; OK.

.\scripts\verify.ps1 -HarnessOnly
PASS: Watchalot harness validation passed; harness-only verification passed.

.\scripts\verify.ps1
PASS: harness passed; Ran 4 tests in 0.001s; agent-kit verification passed.

rg stale terms across adapted guidance surfaces
SUPERSEDED: this scan omitted the bare legacy `TF-` plan-name prefix and did
not detect a remaining reference in `feature-delivery`.
```

The harness specifically verifies the source PDF header, EOF marker, and 13
page objects; exact 13-page rendering was also read during pre-build review.
No dependency installation, provider call, generated-automation execution,
external mutation, staging, commit, push, publication, or application runtime
check occurred.

Deviations and residual risks:

- This workspace is not recognized by `git` (`fatal: not a git repository`), so
  `git status` and `git diff --check` evidence is unavailable.
- There is no observed Django/React runtime, package manifest, service, or CI
  topology; this adaptation intentionally validates the agent kit only.
- Professional approval remains required before any real payment, KYC,
  authentication, tax, privacy, licensing, shipping, or external-provider work.

Architect conformance, independent Reviewer verdict, and Lead completion
decision remain pending. This plan stays active.

## Architect BLOCK remediation (2026-08-15)

Architect identified a legacy `TF-###-short-name.md` example in
`feature-delivery`. It is corrected to
`docs/exec-plans/active/WA-###-short-kebab-name.md`. The harness stale-term
allowlist now includes `TF-`, preventing recurrence. The prior stale-term scan
evidence above is superseded because it did not include this prefix.

Observed remediation verification:

```text
python scripts/validate-harness.py
PASS: Watchalot harness validation passed: 3 specialist profiles, 6 skills,
and canonical 13-page PRD.

python -m unittest scripts/test_verify.py
PASS: Ran 4 tests in 0.001s; OK.

.\scripts\verify.ps1 -HarnessOnly
PASS: Watchalot harness validation passed; harness-only verification passed.

.\scripts\verify.ps1
PASS: harness passed; Ran 4 tests in 0.001s; agent-kit verification passed.

rg including TF- and prior stale terms across adapted guidance surfaces
PASS: No stale terms found in adapted guidance surfaces.
```

This plan remains active pending new Architect conformance and independent
Reviewer review.

## Final local completion evidence (2026-08-15)

External workflow verdicts received after the remediation checks:

- Architect post-build conformance: `CONFORMS`.
- Independent Reviewer verdict: `APPROVE`.
- Lead implementation-completion decision: complete.

The same sole Builder recorded this evidence after the Lead decision. The
verified local result remains: harness pass; 4 verifier unit tests pass;
PowerShell harness-only and full agent-kit wrappers pass; and the stale-term
scan including `TF-` finds no match in adapted guidance surfaces. The PDF
remains unmodified, provider adapters remain disabled, no live integration or
sensitive data was used, and no staging, commit, push, publication, deployment,
or external mutation occurred.

Final deviations and residual risks are unchanged: this workspace is not
recognized by `git`, so Git diff/status evidence is unavailable; no Django/React
runtime or CI topology has been implemented or inferred; and qualified
professional approval remains required before live payment, KYC,
authentication, tax, privacy, licensing, shipping, or external-provider work.
Publication is not authorized or required for this local completion.

Post-move lifecycle verification:

```text
python scripts/validate-harness.py
PASS: Watchalot harness validation passed: 3 specialist profiles, 6 skills,
and canonical 13-page PRD.
```
