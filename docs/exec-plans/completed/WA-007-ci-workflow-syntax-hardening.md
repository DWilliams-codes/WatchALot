# WA-007: CI workflow syntax hardening

## Objective

Correct the GitHub Actions `Report candidate SHA` PowerShell `run` syntax that
blocked external workflow run `32157985234`, while preserving the existing
least-privilege candidate-SHA CI contract and all local-product behavior.

## Approved bounds

- Change only the report command to a correctly indented YAML block scalar:
  `run: |` followed by `Write-Host "Candidate SHA: ${{ github.sha }}"`.
- Add a dependency-free, deliberately narrow structural check for that form;
  it is not a general YAML parser. Add tests proving the tracked workflow
  passes and plain-scalar, missing-command, and mis-indented variants fail.
- Update testing documentation to distinguish local structural validation from
  the authoritative GitHub Actions parser and exact-SHA execution.
- Preserve the workflow triggers, permissions, immutable action pins, runtime
  versions, wrapper, and prohibition of secrets, providers, deployment, and
  publication steps. Do not alter application code, dependencies, PRD, or
  completed WA-004 evidence.

## Acceptance and risks

The tracked workflow uses the specified block scalar and retains every prior
candidate-SHA safety contract. The static validator/test rejects the three
known malformed forms. Harness, verifier, wrapper, baseline diff/scope checks
pass. Local success does not demonstrate that GitHub parsed a future candidate
or replace exact-SHA CI evidence.

External historical context: GitHub Actions run `32157985234` failed at
workflow parsing because the `run` scalar form was invalid. This plan repairs
the local candidate configuration only; no new remote run is authorized or
required for local completion.

## Validation and lifecycle

Run `python scripts/validate-harness.py`, `python -m unittest
scripts/test_verify.py`, `./scripts/verify.ps1`, `git diff --check
88c97f9d81330930f8ad30067caabda4bcc08cda`, plus exact changed/cached-path
checks. Record outcomes, skipped external CI, changed files, and residual
risk. Keep this plan active until Architect `CONFORMS`, independent Reviewer
`APPROVE`, and Lead completion decision; publication remains separate.

## Builder implementation and local evidence (2026-08-18)

The `Report candidate SHA` step now uses exactly the approved PowerShell YAML
block scalar and indentation. `scripts/validate-harness.py` gained a
dependency-free, deliberately narrow structural predicate for this one fragment
only; it does not parse YAML. `scripts/test_verify.py` proves the tracked form
passes and a plain scalar, a missing command, and a mis-indented command fail.
`docs/TESTING.md` states that this local check supplements rather than replaces
GitHub Actions' parser and exact-SHA execution.

The workflow's triggers, `contents: read` permission, immutable full-SHA action
pins, Python/Node versions, isolated CI setup, `npm ci`, deterministic wrapper,
and no-secret/provider/deploy/publication boundary were preserved. No product,
dependency, PRD, completed WA-004, evidence PNG, Git branch, staged path,
commit, push, deployment, or provider was changed.

### Local validation

- `.venv\\Scripts\\python.exe scripts\\validate-harness.py` — passed.
- `.venv\\Scripts\\python.exe -m unittest scripts\\test_verify.py` — passed:
  5 tests, including the three malformed workflow variants.
- Captured `./scripts/verify.ps1` — explicit `VERIFY_EXIT=0`; final line
  `Watchalot agent-kit verification passed.` Frontend lint, coverage, and build
  completed within the wrapper.
- `git diff --check 88c97f9d81330930f8ad30067caabda4bcc08cda` — exit 0.
  `git diff --name-status` at that baseline listed only the four tracked scoped
  files: `.github/workflows/verify.yml`, `scripts/validate-harness.py`,
  `scripts/test_verify.py`, and `docs/TESTING.md`; the active plan is untracked
  and therefore appears only in `git status`. `git diff --cached --name-only`
  was empty.

The historical run `32157985234` remains the external parse-failure annotation.
No replacement GitHub run was triggered: local structural validation supports
local implementation review only and cannot establish publication readiness.
This plan remains active pending Architect conformance and independent review.

## Final local completion decision

- Architect final verdict: `CONFORMS`.
- Independent Reviewer final verdict: `APPROVE`.
- Lead decision: WA-007 local implementation is complete and this plan may move
  to `completed/`.

The historical GitHub parser failure remains run `32157985234`. Exact-SHA CI,
candidate publication, commit, push, deployment, and merge remain separate
external authorization and evidence; this local completion does not claim a
replacement remote run.
