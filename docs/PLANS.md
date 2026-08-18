# Watchalot execution plans

Significant Watchalot work uses an ExecPlan so product scope, trust contracts,
decisions, verification, and completion evidence survive individual sessions.
The PRD (`../Watchalot_Complete_Master_PRD_Sections_1-63.pdf`) is the
canonical product source.

Use `docs/exec-plans/active/WA-###-short-kebab-name.md` before implementation
for behavior, API/persistence, authentication/authorization, payment/KYC,
security, marketplace trust, provider/generation, or shared architecture work.
An ExecPlan includes objective/non-goals, acceptance criteria, inspected
contracts and unknowns, affected files/interfaces, trust/privacy constraints,
compatibility/rollback, ordered work, validation, actual evidence, deviations,
and residual risks.

Architect returns an approved read-only handoff. Lead immediately assigns one
Builder, who makes the first repository write by materializing the active plan
and re-reading it. Architect returns `CONFORMS` or `BLOCK`; only after
`CONFORMS` can the independent Reviewer return `APPROVE` or `BLOCK`. After both
verdicts, the Lead decides completion and the Builder moves the plan from
`active/` to `completed/`.

Keep ordinary verification synthetic and offline. Real payments, KYC,
authentication, market feeds, email, push, and AI providers are prohibited
unless separately authorized after professional review. Publication is separate
from local completion: every configured CI job must pass the exact published
candidate SHA before the Lead decides publication or merge.
