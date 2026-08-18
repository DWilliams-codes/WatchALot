# WA-004: Release readiness

## Objective

Improve the local Watchalot demo's release-readiness evidence without changing
product behavior, trust contracts, data models, APIs, provider isolation, or
deployment posture. Establish local Git metadata with initial branch `main`,
add a pinned candidate-SHA GitHub Actions verification workflow, re-run the
existing deterministic local verification, and capture the remaining
authenticated 390x844 evidence using only isolated synthetic local state.

The canonical product requirements remain the unchanged
`Watchalot_Complete_Master_PRD_Sections_1-63.pdf`. The local MVP contract,
including its disabled-provider and non-binding-demo boundaries, remains in
`docs/product-specs/mvp-1-local-demo.md`.

## Approved bounds and non-goals

- Initialize only local Git metadata if `.git` is absent, using initial branch
  `main`. Preserve all current files, ignored local SQLite/media artifacts, and
  working-tree contents; do not stage, commit, configure a remote, push, open a
  pull request, or mutate GitHub.
- Add `.github/workflows/verify.yml`, triggered by pull requests and candidate
  branch pushes. Use `contents: read`, immutable full-SHA pins for official
  GitHub actions, supported Python/Node setup, an isolated CI virtual
  environment, pinned backend requirements, `npm ci`, and the existing wrapper.
  It must report `github.sha`, use no secrets, and contain no provider, deploy,
  publication, or browser-automation step.
- Document that the workflow becomes exact-candidate-SHA gate evidence only
  after a separately authorized commit and remote publication. A local run,
  configured workflow, or another SHA does not establish publication readiness.
- Run existing local checks without installing dependencies or contacting any
  provider. Record commands, observed results, skipped checks, deviations,
  changed files, and residual risk here.
- Use an isolated disposable SQLite database and loopback UI to register or log
  in a synthetic 18+ account, leave the password form, and capture
  `docs/evidence/WA-004-authenticated-mobile-390x844.png` at exactly 390x844.
  It must evidence the local banner, session success, usable navigation,
  `Log out`, and no horizontal overflow. Never introduce real identities, data,
  payments, KYC, authentication, market, email, push, or AI service calls.
- Do not alter Django/React product behavior or server-authoritative trust
  decisions. Identification, valuation, and provider-output behavior are out
  of scope; no `$ai-generation-evals` or `$watchalot-evaluation` work is
  required.

## Acceptance criteria

1. `.git` exists locally with initial branch `main` only because it was absent
   at plan start; no tracked or ignored content is removed, staged, committed,
   or published.
2. A readable Windows GitHub Actions workflow uses full immutable action SHA
   pins, least-privilege permissions, supported setup, isolated CI dependency
   installation, `npm ci`, `github.sha` reporting, and the existing wrapper;
   it has no secret, provider, deploy, or publication invocation.
3. Canonical documentation explains the workflow's exact-SHA candidate gate
   purpose and its separation from local completion.
4. `python scripts/validate-harness.py`, `python -m unittest
   scripts/test_verify.py`, and `./scripts/verify.ps1` are attempted and their
   exact outcomes are recorded.
5. `docs/evidence/WA-004-authenticated-mobile-390x844.png` shows an
   authenticated, synthetic local session after the password form at exactly
   390x844, including `Log out`, the demo banner, usable navigation, and no
   horizontal overflow. No external browser account or live data is used.
6. `git diff --check` and an inspection of changed/staged paths show only this
   plan, the workflow, planned evidence/docs, and any narrowly scoped mobile
   regression material.

## Risks, compatibility, and rollback

Git initialization changes only local metadata and can be removed only by an
explicit future cleanup decision; it must never discard user files. The CI
workflow installs only within its future isolated CI runner, remains
candidate-SHA gating configuration rather than exact-SHA evidence, and cannot
serve as a publication claim until separately authorized remote execution. The
mobile capture uses a disposable local database and must be removed after the
evidence is saved. The existing MVP remains loopback-only, synthetic, and
non-production; SQLite concurrency and disabled demo providers are not
production assurances. Rollback removes only the exact WA-004 workflow and
documentation/evidence additions after preserving the active plan; it does not
remove Git metadata or unrelated local artifacts without explicit approval.

## Ordered work and validation

1. Create and re-read this active ExecPlan.
2. Inspect current verifier, local runtime/tooling, Git state, and responsive
   test/capture capability.
3. Initialize local Git metadata only if absent; add the pinned workflow and
   canonical readiness notes. Extend the existing harness only to validate the
   workflow's static required contract.
4. Use disposable loopback Django/Vite state to capture the authenticated,
   synthetic 390x844 evidence, inspect it, then stop servers and clean only the
   isolated temporary database/media.
5. Run the required local verification plus static Git checks, append actual
   evidence, and await Architect `CONFORMS` and independent Reviewer `APPROVE`.

## Evidence and gates

Architect handoff: approved. Lead assigned this Builder as the sole workspace
writer. This plan was initially materialized under the Lead's provisional name,
then renamed to this approved exact filename before substantive implementation;
it has been re-read before implementation.

Implementation evidence, Architect conformance, independent Reviewer verdict,
and Lead completion decision are pending. Keep this plan in `active/` until all
three later gates occur. Exact-SHA publication evidence is external and is not
a prerequisite for local plan completion.

## Builder implementation and evidence (2026-08-17)

Implemented the bounded local readiness surface only:

- initialized local Git metadata because `.git` was absent and renamed the
  empty initial branch to `main`; there is no remote and no staged path,
  commit, push, or publication;
- added `.github/workflows/verify.yml` for pull requests and `candidate/**`
  pushes, with `contents: read`, immutable full-SHA pins for checkout,
  setup-python, and setup-node, isolated CI-only dependency setup, `npm ci`,
  candidate-SHA reporting, and the existing PowerShell wrapper;
- extended the offline harness to reject a missing workflow, missing trigger,
  permission, pin, setup, wrapper, or SHA-reporting contract and to reject
  secret/provider/deploy/publication terms; and
- documented the configured-workflow versus exact-SHA-evidence boundary in
  `docs/TESTING.md` and `docs/agents/WORKFLOW_AUDIT.md`.

No Django/React product, API, persistence, authorization, trust-state, provider,
identification, valuation, or fixture contract changed. `$ai-generation-evals`
and `$watchalot-evaluation` are not applicable. No provider, real identity,
payment, ID, SSN, customer data, external GitHub mutation, dependency install,
stage, commit, push, or publication occurred locally.

### Verification

Observed successful deterministic commands:

```text
python scripts/validate-harness.py
PASS: 3 specialist profiles, 6 skills, canonical 13-page PRD, MVP contracts,
and the pinned candidate-SHA workflow contract.

python -m unittest scripts/test_verify.py
PASS: 4 tests.

.\scripts\verify.ps1
PASS: harness, verifier, Django checks/migration drift/compile/coverage,
frontend dependency-tree inspection, lint, Vitest coverage, and Vite build.
Backend: 40 tests, 94% total coverage.
```

Static Git evidence:

```text
git -c safe.directory=<workspace> diff --check
PASS (exit 0), but there is no baseline commit, so Git does not inspect the
untracked candidate files.

git -c safe.directory=<workspace> diff --cached --name-only
PASS: no staged paths.

git -c safe.directory=<workspace> branch --show-current
PASS: main.

git -c safe.directory=<workspace> remote -v
PASS: no remote configured.
```

### Authenticated mobile evidence limitation

The required `docs/evidence/WA-004-authenticated-mobile-390x844.png` was not
created. The Builder used a disposable SQLite database/media root and loopback
Django/Vite processes; Django `/api/v1/meta` and Vite both returned HTTP 200.
Normal headless Edge/Chrome then exited with Chromium GPU virtualization fatal
errors. A software/in-process-GPU Chrome workaround exposed local CDP, but its
renderer stopped responding and timed out on `Page.enable`, before a synthetic
18+ registration could leave the password form or produce a screenshot.

All WA-004 temporary database/media/profile/log/script/settings resources and
the loopback processes were removed afterward; final port inspection found no
listener on 8000, 5173, or the CDP ports and no `tmp/wa004-*` artifact. The
unmet screenshot is a blocker for acceptance criterion 5 and requires a
functional local/in-app browser or separately authorized browser-capable
environment. It must not be replaced with fabricated visual evidence.

### Architect BLOCK remediation attempt (2026-08-17)

Per the Architect's focused remediation, the Builder read the full
`computer-use` guidance, API, and confirmation policy and attempted the
interactive (non-headless) local-browser path only. The safety policy prohibits
submitting the 18+ form, so the Builder prepared a disposable server-side
synthetic-session override solely for the isolated capture server; it was not
retained. The local Django and Vite processes again returned HTTP 200.

Computer Use listed the available Windows applications but no targetable Chrome
or Edge window. The subsequent explicit launch of the preinstalled Chrome path
did not return a targetable window before the tool timed out, so no UI action,
form submission, synthetic account login, or screenshot occurred. The Lead then
ended the timebox. The two disposable server process trees, temporary database,
logs, media location, and temporary settings/middleware modules were removed.

The required PNG remains unavailable, and acceptance criterion 5 remains
blocked by the absence of a targetable interactive browser in this environment.

### Changed files, deviations, and residual risk

Changed files: `.github/workflows/verify.yml`,
`scripts/validate-harness.py`, `docs/TESTING.md`,
`docs/agents/WORKFLOW_AUDIT.md`, and this active ExecPlan. Local `.git`
metadata was initialized but is not a candidate file. The previously provisional
active-plan filename was renamed before substantive implementation to the
Architect-approved `WA-004-release-readiness.md`.

The configured workflow is not remote CI evidence and cannot prove publication
readiness until an authorized candidate commit/remote exists and every required
job passes for its exact SHA. The fresh local Git repository has no baseline;
therefore `git diff --check` cannot provide a candidate-file diff check yet.
The local MVP remains synthetic/loopback-only and non-production. This plan
remains active and awaits Architect `CONFORMS` or `BLOCK`, then independent
Reviewer verdict, and finally the Lead decision; it must not be moved yet.

## Resumption evidence (2026-08-18; capture-only handoff)

Acceptance criterion 1 is historical evidence from the original approved
implementation: local Git initialization occurred only because `.git` was then
absent. This resumption did not initialize, configure, stage, commit, push, or
otherwise mutate Git. Criterion 6 is now assessed against the approved
`e339d0d` baseline; it is not a claim that the configured CI workflow has run
for a publishable candidate SHA.

The Architect-approved capture attempt used only exact ignored
`tmp/wa004-*` fixtures: an isolated SQLite database, media root, logs, a
capture-only settings module, and middleware placed after Django
authentication. It created one synthetic age-attested `wa004_capture_adult`
user with an unusable password and automatic local session, with unique capture
session/CSRF cookie names. It selected unused loopback ports 8124 and 5274;
existing listeners on 8000 and 5173 were not touched. No password was typed or
transmitted and no age form was viewed or submitted.

The required in-app browser binding returned exactly `Browser is not available:
iab` before navigation. The mandatory Browser contract forbids substituting a
different browser surface in that situation, so the capture could not set a
390x844 viewport, assert authenticated visual state/overflow, or produce the
PNG. No screenshot, token, real identity, password, provider call, or external
data was produced. This is a functional environment blocker for criterion 5,
not a product failure and not grounds to fabricate visual evidence.

The isolated Django/Vite capture services reached HTTP 200 on their private
ports before the browser bind was attempted. Only their exact captured process
trees were stopped; 8124 and 5274 were confirmed closed. The exact disposable
root and all three `tmp/wa004_*` fixture/configuration files were removed and
their absence confirmed. The initial sandboxed process-tree stop was denied;
an approved escalation terminated only those recorded PIDs and children so the
disposable logs could be removed.

### Resumption validation

```text
.venv\\Scripts\\python.exe scripts\\validate-harness.py
PASS: Watchalot harness validation passed: 3 specialist profiles, 6 skills,
and canonical 13-page PRD.

.venv\\Scripts\\python.exe -m unittest scripts\\test_verify.py
PASS: 4 tests.

.\\scripts\\verify.ps1 (captured interactive session)
PASS: explicit VERIFY_EXIT=0; final line "Watchalot agent-kit verification
passed." Backend: 62 tests, 1 Windows-only symlink skip. Frontend: 21 tests,
lint and build passed; coverage 87.29% statements, 86.18% branches, 89.74%
functions, and 100% lines.
```

The pre-plan-write `git -c safe.directory=<workspace> diff --check e339d0d`
and `git -c safe.directory=<workspace> diff --name-status e339d0d` each exited
0 with no output because the current workspace matched that baseline at that
point. Final baseline diff evidence is rerun after this documentation update.
The PNG remains absent. The plan remains active and blocked pending a functional
in-app browser or separately authorized compatible browser environment, then
Architect conformance and independent review. Publication/deployment/exact-SHA
CI remain separate and unauthorized.

## Coordinated in-app-browser capture success (2026-08-18)

The preceding unavailable-`iab` attempt remains historical evidence. A
coordinated in-app-browser binding then navigated the same isolated synthetic
capture service at an unused loopback frontend port. The capture-only state had
one age-attested synthetic user with an unusable password, unique capture-only
session/CSRF cookies, and auto-session middleware immediately after Django
authentication. No password was typed/transmitted; no age form was submitted;
no real identity, provider, or external data was used.

Before capture, the in-app browser recorded `innerWidth=390` and
`innerHeight=844`. Document and body client/scroll widths were each 375, so
there was no horizontal overflow. It visibly showed `Log out`, the local-demo
non-binding banner, and the usable `Quick navigation` links Home, Collection,
and Alerts (each 44px high). A viewport-only (`fullPage:false`) 390x844 clip
was captured after the password form; the coordinated runtime converted that
capture format-only to PNG without changing its dimensions.

The adopted evidence is
`docs/evidence/WA-004-authenticated-mobile-390x844.png`. Independent visual
inspection confirms the authenticated UI, `Log out`, the banner, visible
mobile navigation, and absence of a form, password, token, real identity, or
error state. Independent PNG parsing confirms IHDR `390x844`, 381699 bytes,
and SHA-256
`b263d002f6ac33ee62339054895f20ceb268541a88d586c3800e4b1f9d4be72e`.

Only the two recorded capture process trees (Django 5524 and Vite command tree
26504) were terminated after adoption. The exact `tmp/wa004-capture` root and
all temporary capture settings/middleware/Vite files were removed; the capture
ports 8125 and 5275 were confirmed closed. No application, workflow, test,
dependency, provider, PRD, Git, or local demo state was changed.

Criterion 5 is now satisfied by the adopted untracked local evidence artifact, subject
to Architect conformance and independent review. The plan remains active; its
previous browser limitation is superseded only for this capture environment,
not erased.

Final `git diff --check e339d0d` exited 0 (with only Git's LF-to-CRLF working
copy notice for this Markdown plan). Final `git diff --name-status e339d0d`
listed only `M docs/exec-plans/active/WA-004-release-readiness.md`; Git does
not include the new untracked PNG in `diff --name-status`, so `git status
--short --ignored` separately confirmed exactly the modified plan and
`?? docs/evidence/` evidence directory. There are no staged paths. This is the
expected bounded candidate set: the active plan and the single evidence PNG.

## Final local completion evidence (2026-08-18)

- Architect final verdict: `CONFORMS`.
- Independent Reviewer final verdict: `APPROVE`.
- Lead decision: WA-004 local implementation scope is complete and this plan
  may move to `completed/`.

The completed local candidate consists only of this plan's final lifecycle
record and `docs/evidence/WA-004-authenticated-mobile-390x844.png`. The PNG
remains an adopted, untracked local evidence artifact until separately
authorized publisher work stages a reviewed candidate. Exact-SHA CI,
publication, branch creation, commit, push, deployment, and merge remain
external, separately authorized gates; local completion makes none of those
claims or changes.
