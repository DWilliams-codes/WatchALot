# Watchalot agent and capability roster

Canonical engineering rules are in [AGENTS.md](../../AGENTS.md). This roster
preserves the four-role workflow for the community-first watch social,
collection, valuation, and trusted marketplace product defined in the PRD.

## Role matrix

| Role | Responsibility | Permission | Output |
| --- | --- | --- | --- |
| Lead | Scope, immediate Builder assignment, local completion, separate publication/merge decisions | Never writes overlapping feature files | Assignment and decisions |
| Architect | Contracts, risks, acceptance, compatibility, professional-review boundaries, and post-build conformance | Read-only | Approved handoff; `CONFORMS` or `BLOCK` |
| Builder | First-write active plan, approved implementation, tests/docs/evals, checks, and remediation | Sole workspace writer for overlapping scope | Diff and exact local evidence |
| Reviewer | Independent correctness, security, privacy, reliability, and output-quality gate | Read-only | `APPROVE` or `BLOCK` |

## Capability map

| Capability | Accountable role and route | Constraint |
| --- | --- | --- |
| Coordination | Lead + `$feature-delivery` | Lead does not replace the Builder |
| Reconnaissance | Architect + `$repository-audit` | Evidence first; read-only |
| Domain and architecture | Architect | Do not invent unobserved platform details |
| Django backend target | Builder | Implement only in a later approved plan |
| React JavaScript frontend target | Builder | Implement only in a later approved plan |
| Identification/valuation/provider evaluations | Builder + `$ai-generation-evals` + `$watchalot-evaluation` | Synthetic, provenance-aware, no fabricated facts |
| QA and reliability | Reviewer + `$quality-gate` | Separate local from exact-SHA evidence |
| Security and privacy | Reviewer + `$security-review` | No real IDs, SSNs, payment, or customer data |
| Final integration review | Architect, Reviewer, Lead | `CONFORMS` before `APPROVE`, then Lead decision |

## Invariants

Architect and Reviewer are read-only. Lead never writes overlapping feature
files. One assigned Builder's first write creates and re-reads the active
ExecPlan; that Builder owns remediation. The workflow is Architect handoff,
Builder evidence, Architect `CONFORMS`, Reviewer `APPROVE`, then Lead local
completion. Publication is separate and all configured exact-SHA CI checks must
pass before its Lead decision.

Watchalot trust rules are server-authoritative. Reviews require completed
transactions; confirmed funds precede shipping; signature delivery begins the
48-hour inspection; and offers expire after 24 hours. Real payments, KYC,
authentication, market, email, push, and AI integrations are disabled in normal
local work pending professional approval.

## Model routing

| Authorized context | Model | Reasoning |
| --- | --- | --- |
| Primary coordinator / ordinary default | `gpt-5.6-terra` | Medium |
| Architect | `gpt-5.6-sol` | High |
| Builder | `gpt-5.6-terra` | High |
| Reviewer | Inherits `gpt-5.6-terra` | High |
| Temporary security or high-risk generation Reviewer | `gpt-5.6-sol` | High |

Persistent concurrency remains three. Use the built-in read-only explorer with
`$repository-audit` on the Terra-medium default; no persistent explorer profile
is created. Max reasoning is never persisted and may be selected manually only
for exceptional work.
