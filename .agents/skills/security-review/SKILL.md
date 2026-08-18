---
name: security-review
description: Perform a read-only Watchalot threat and security review across authorization, sensitive data, provider boundaries, secrets, generated output, dependencies, and supply chain.
---

# Security Review

## Workflow

1. Read `AGENTS.md`, the canonical PRD, the ExecPlan, relevant observed
   contracts, and the full changed-file surface.
2. Trace identity, authorization, server-authoritative trust states, private ID,
   SSN, payment, shipping, tax, and authentication data, provider outputs,
   validation, logs, audit records, fraud controls, and errors. Never accept
   browser claims as authorization.
3. Inspect secrets, prompt injection/data exfiltration, provenance, confidence
   and uncertainty, tokenization, document controls, dependencies, CI
   permissions, backups, and rollback.
4. Confirm fixtures/evidence are synthetic and exclude keys, tokens, customer
   data, real IDs, SSNs, payment data, production selectors, and hidden reasoning.
5. Return findings to the Builder and verify remediation read-only before the
   Reviewer verdict.

## Output contract

Order findings by severity. Include the affected path, evidence, plausible
impact, exact remediation, and verification method. Separate confirmed findings,
missing evidence, and residual risk.

## Guardrails

- Do not modify files, dependencies, credentials, CI, production, connectors,
  apps, or other external state.
- Do not disclose sensitive payloads; call Stripe, KYC, authenticators, external
  markets, email, push, or AI providers; execute generated automation; or weaken
  controls. Flag any live payment/KYC/authentication work lacking qualified
  professional review.
- Scanner success alone does not prove authorization or data boundaries.
