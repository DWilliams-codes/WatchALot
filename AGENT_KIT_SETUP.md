# Watchalot agent-kit adaptation notes

This repository received a portable agent kit on 2026-08-15. WA-001 adapts it
to Watchalot while preserving the four-role workflow: Lead coordination,
read-only Architect planning/conformance, one workspace-write Builder, and an
independent read-only Reviewer.

The canonical source is `Watchalot_Complete_Master_PRD_Sections_1-63.pdf`.
Keep it unchanged. The selected future stack is Python/Django plus React
JavaScript; application infrastructure and providers are not yet observed.

Preserve the safety model: active ExecPlan as Builder's first write, one writer
for overlapping files, Architect `CONFORMS` before Reviewer `APPROVE`, Lead
completion decision, and separately authorized publication. Local work uses
synthetic data and disabled adapters; it must not call Stripe, KYC,
authenticators, external markets, email, push, or AI services.
