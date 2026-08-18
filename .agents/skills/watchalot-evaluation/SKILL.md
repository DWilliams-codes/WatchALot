---
name: watchalot-evaluation
description: Evaluate synthetic Watchalot identification, valuation, and provider-output candidates against application-owned confidence, provenance, uncertainty, and safety contracts.
---

# Watchalot Evaluation

## Scope

This is the narrow scoring authority called by `$ai-generation-evals`. It checks
synthetic fixtures and sanitized candidate output against application-owned
contracts. It does not own release planning, provider execution, model
selection, or external publication.

## Workflow

1. Inspect the approved ExecPlan, the PRD, current identification, valuation,
   provenance, confidence, and semantic-validation contracts.
2. Select sanitized fixtures. Add or revise one only when an approved change
   lacks coverage.
3. Require source provenance, bounded confidence, no claim beyond supplied
   evidence, and user confirmation or manual review for uncertain results.
4. Reject fabricated watch facts, unsupported valuation claims, missing source
   attribution, executable content, prompt leakage, secrets, personal/customer
   data, real IDs/SSNs/payment data, and raw provider payloads.
5. Score only an explicitly authorized sanitized candidate against its approved
   contract; record hard failures and reviewer notes.
6. Run `python scripts/validate-harness.py` and relevant mocked tests. Return
   machine-readable evidence to `$ai-generation-evals`.

## Output contract

Report fixture IDs, contract version, deterministic results, and—when a
candidate run was explicitly authorized—score, hard failures, reviewer notes,
and candidate/tool identity. Otherwise record the candidate run as not run.

## Guardrails

No live provider call by default. Do not retain credentials, tokens, hidden
prompts/reasoning, customer data, real IDs, SSNs, payment data, production
selectors, or raw provider payloads. Never weaken semantic validation or
hard-failure rules to obtain a pass. Real Stripe, KYC, authenticator, external
market, email, push, and AI calls remain prohibited in ordinary local work.
