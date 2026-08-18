---
name: ai-generation-evals
description: Own Watchalot identification, valuation, and provider-output impact analysis, fixture coverage, deterministic validation, and authorized evaluation evidence.
---

# AI Generation and Evaluation Delivery

## Workflow

1. Read `AGENTS.md`, the approved ExecPlan, the PRD, and current identification,
   valuation, confidence, provenance, and provider-output contracts.
2. Record the affected release tuple: prompt/version where present, application
   result contract, semantic validator, provider configuration, and fixture IDs.
   State unknown or unchanged members explicitly.
3. Analyze provider-visible fields, data minimization, trust boundaries,
   compatibility, rollback, observability, and safe failure behavior.
4. Select or update sanitized fixtures. Invoke `$watchalot-evaluation` for
   confidence, provenance, uncertainty, and authorized candidate scoring.
5. Run the deterministic harness and relevant mocked tests without a live
   provider. If a user separately authorizes a candidate run, retain only
   sanitized evidence.
6. Hand the impact statement and evidence to Architect conformance and Reviewer
   evaluation review.

## Output contract

Record fixture IDs, the release tuple, deterministic commands/results, and—only
for an authorized candidate—score, hard-failure status, reviewer notes, and
candidate/tool/commit identity. Record an absent candidate run as not run.

## Guardrails

- Do not store provider keys, hidden prompts/reasoning, customer requirements,
  real IDs, SSNs, payment data, personal data, production selectors, or raw
  provider payloads.
- Never execute generated automation, fabricate watch facts, or weaken
  application-owned validation. Require user confirmation/manual review when
  confidence is low or evidence is incomplete.
- Keep all live provider calls disabled by default pending professional review.
- Do not make live provider calls, installs, or external writes by default.
