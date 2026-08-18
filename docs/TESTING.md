# Testing

Run `python scripts/validate-harness.py`, `python -m unittest
scripts/test_verify.py`, and `./scripts/verify.ps1`. The full wrapper runs
Django checks, migration drift, compileall, backend coverage (85% minimum),
frontend dependency-tree inspection, ESLint, Vitest coverage (85/85/80/85),
and Vite build. Tests use no network, SDK, provider, customer, or non-synthetic
identity/payment fixture.

Focused tests cover enforced CSRF, private 404s, photo magic/limits/headers,
idempotency replay/conflict, offer counter/accept/rival closure, transaction
actors/deadlines, review eligibility, moderation audit, provider fail-closed
mode, and the idempotent synthetic journey.

Frontend coverage also verifies the persistent exact local safety warning,
theme preference validation and selection, read-only fictional preview gating,
locally bundled photo provenance, and safe external credit links. Browser
smoke validation for the modern preview should cover 390x844, 768x1024, and
1440x900 in light, dark, and system themes, with keyboard focus and reduced
motion enabled; it must confirm that a visible local API error remains distinct
from any static sample content.

## Candidate-SHA CI configuration

`.github/workflows/verify.yml` is a least-privilege Windows workflow for pull
requests and `candidate/**` pushes. It pins official GitHub actions by immutable
full SHA, creates its dependency environment only inside CI, runs `npm ci`, and
then invokes the same deterministic PowerShell wrapper used locally. It reports
the evaluated `github.sha` and has no configured secret, provider, deployment,
or publication step.

The local harness uses a dependency-free, narrow structural check for the
approved indented block-scalar `Report candidate SHA` command. It supplements
but cannot replace GitHub Actions' authoritative YAML parser or an exact-SHA
remote workflow run.

The workflow is configuration, not CI evidence. After separate authorization to
create and publish a candidate, every configured job must pass for that exact
candidate SHA before the Lead can make a publication or merge decision. Local
checks, a workflow run for another SHA, or a queued run do not establish
publication readiness; exact-SHA CI is also not required for local plan
completion.

Closed-beta tests cover fail-closed metadata and direct-route denial, digest-only
single-use invitations, and database-backed hashed throttling. Run deploy checks
and production preflight only against disposable persistent paths outside the
repository and temporary locations.
