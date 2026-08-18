# Planning contract

Use an ExecPlan for significant Watchalot work: product behavior, shared
architecture, APIs, persistence, authentication/authorization, security,
payments, KYC, marketplace trust, generated/provider output, or multi-component
changes. See [docs/PLANS.md](docs/PLANS.md) and
[ExecPlan lifecycle](docs/exec-plans/README.md).

The Lead owns scope and implementation-completion decisions. Architect creates
an approved read-only handoff; Lead immediately assigns one Builder and makes
no overlapping feature writes. The Builder's first repository write creates the
active plan and is re-read before implementation. Architect `CONFORMS` precedes
independent Reviewer `APPROVE`; blockers return to the same Builder.

After `CONFORMS` and `APPROVE`, the Lead decides local completion and the
Builder records evidence and moves the plan. Publication is separately
authorized afterward: an authorized publisher may create a candidate and every
configured CI job must pass that exact SHA before the Lead decides publication
or merge. Never install dependencies, make live provider calls, execute
generated automation, or mutate external state merely to finish a plan.
