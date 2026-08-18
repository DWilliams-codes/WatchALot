# WA-003 Modern Demo UI

## Objective

Deliver a polished, social-first Watchalot visual experience across current routes with cohesive responsive navigation/cards/forms/feedback/transaction presentation; light, dark, system-derived themes; real licensed watch photography bundled locally; synthetic presentation content sufficient for a production-like preview even when API is unavailable/sparse; exact preservation of local-demo, no-funds, privacy, authorization, and server-authoritative trust contracts.

## Repository evidence

Django 5.2.17/Python 3.14, SQLite, session/CSRF JSON APIs, React 19/Vite 8. No active ExecPlan; WA-003 next. Git metadata absent. Current desktop UI essentially unstyled and mobile broken. Vite at 127.0.0.1:5173, local API currently unavailable. `local_media/watch_photos` contains 318 ignored images without provenance and is excluded. Seed has three synthetic users, one post, one watch/listing, one completed transaction, no photos. Existing tests lack theme/responsive/image provenance/contrast coverage. WORKFLOW_AUDIT migrations drift is pre-existing/out of scope.

## Non-goals

No database/migration/model/endpoint/auth/provider/payment/KYC/search/deployment/storage/queue/CI changes; no runtime external image requests/CDN fonts/analytics/tracking/hotlinks; no AI-generated imagery/tooling; no real customer/personal/credential/address/payment/ID/SSN/production data; no claims photo watch authentic/identified/owned/accurately valued; no production payment/shipping/identity/authentication/marketplace capability.

## Acceptance

### Visual and navigation

Balanced desktop shell with brand/current nav/search/theme/session; mobile >=320 no overflow and usable compact/bottom nav; routes compatible; CSS-variable design tokens; all existing surfaces deliberate; API failure visibly disclosed and sample content never masks outage.

### Theme

Default valid saved pref else `prefers-color-scheme`; strict light/dark/system; corrupt storage ignored; pre-paint application; keyboard accessible named control indicates active; storage only theme string; color-scheme/focus/WCAG AA.

### Responsive and accessibility

Validate 390x844, 768x1024, 1440x900 in both themes; practical 44x44 targets; skip link/landmarks/one h1/logical headings/`aria-current`/labeled controls/live regions/focus/non-color states; reduced motion; factual alt; reserved aspect ratio/object-fit.

### Photography and content

Only user-authorized or public-domain/CC0/redistribution-permitted CC BY authoritative sources; prefer unbranded macros, no identifiable people/addresses/serials/receipts/EXIF; no `local_media`; bundle locally; provenance local filename/source page/creator/license+URL/retrieval date/SHA256/alt; strip EXIF; credits `/demo/about`; invented profiles/copy, generic watch descriptions; prices labeled synthetic asking prices not valuations; every sample surface says photography illustrative and identity/ownership/condition/authenticity/reference/price unverified; omit if license uncertain.

### Trust

Exact persistent safety warning every route; preview records read-only/sample; no preview offer/review/transaction/report/notification mutations; real offer actions server controlled and expiresAt/24h; transaction actions only `availableActions`; shipping only `mark-shipped` server action after confirmed demo funds; signature-confirmed delivery begins 48h; reviews only server-returned `COMPLETED_DEMO`; no theme/fixture/route/localStorage authorizes trust.

## Approved photography

The Pexels License is `https://www.pexels.com/license/`; use is for a local website/app demonstration and must not imply creator or Pexels endorsement. Use only this approved set after retrieval, re-encode to metadata-stripped JPEG, and record the final SHA-256 and factual alt text:

| Local asset | Creator | Source page | Direct retrieval URL |
| --- | --- | --- | --- |
| `watch-hero.jpg` | Huguenot Horology | `https://www.pexels.com/photo/wristwatch-time-watch-business-9131684/` | `https://images.pexels.com/photos/9131684/pexels-photo-9131684.jpeg?cs=srgb&dl=pexels-huguenot-horology-91945942-9131684.jpg&fm=jpg` |
| `watch-collection.jpg` | Huguenot Horology | `https://www.pexels.com/photo/close-up-of-old-fashioned-wristwatches-9131685/` | `https://images.pexels.com/photos/9131685/pexels-photo-9131685.jpeg?cs=srgb&dl=pexels-huguenot-horology-91945942-9131685.jpg&fm=jpg` |
| `watch-wrist.jpg` | Huguenot Horology | `https://www.pexels.com/photo/person-wearing-brown-wristwatch-while-holding-a-steering-wheel-9131840/` | `https://images.pexels.com/photos/9131840/pexels-photo-9131840.jpeg?cs=srgb&dl=pexels-huguenot-horology-91945942-9131840.jpg&fm=jpg` |
| `watch-dial.jpg` | Ahmad Kh | `https://www.pexels.com/photo/close-up-shot-of-a-watch-9453448/` | `https://images.pexels.com/photos/9453448/pexels-photo-9453448.jpeg?cs=srgb&dl=pexels-ahmadkh5-9453448.jpg&fm=jpg` |
| `watch-workbench.jpg` | Huguenot Horology | `https://www.pexels.com/photo/a-wristwatch-with-leather-strap-10688097/` | `https://images.pexels.com/photos/10688097/pexels-photo-9131684.jpeg?cs=srgb&dl=pexels-huguenot-horology-91945942-10688097.jpg&fm=jpg` |
| `watch-marketplace.jpg` | Huguenot Horology | `https://www.pexels.com/photo/gold-and-white-analog-watch-with-brown-leather-strap-10688098/` | `https://images.pexels.com/photos/10688098/pexels-photo-10688098.png?cs=srgb&dl=pexels-huguenot-horology-91945942-10688098.jpg&fm=jpg` |

## Files

- First: `docs/exec-plans/active/WA-003-modern-demo-ui.md`.
- New: `frontend/src/theme/ThemeProvider.jsx`; `frontend/src/components/ThemeToggle.jsx`, `Icon.jsx`, `DemoPreviewGallery.jsx`; `frontend/src/demo/content.js`, `media.js`; `frontend/src/assets/demo/watch-hero.jpg`, `watch-collection.jpg`, `watch-wrist.jpg`, `watch-dial.jpg`, `watch-workbench.jpg`, `watch-marketplace.jpg`; `frontend/src/tests/theme-demo-content.test.jsx`.
- Modify: `frontend/index.html`, `frontend/src/App.jsx`, `frontend/src/styles.css`, `frontend/src/components/AppShell.jsx`, `DemoSafetyBanner.jsx`, `FeedbackStates.jsx`, `ErrorBoundary.jsx`, `PostCard.jsx`, `WatchCard.jsx`, `ListingCard.jsx`, `OfferPanel.jsx`, `TransactionTimeline.jsx`, `PhotoUploader.jsx`, `frontend/src/pages/WorkflowPages.jsx`, `pages/AuthPage.jsx`, tests `auth.test.jsx`, `demo-safety.test.jsx`, `workflows.test.jsx`, `components.test.jsx`; `docs/PRODUCT.md`, `ARCHITECTURE.md`, `LOCAL_DEMO.md`, `TESTING.md`.

Do not modify backend, `db.sqlite3`, `local_media`, manifests/lockfiles, providers, or the canonical PDF.

## Ordered work

1. Materialize and re-read this plan.
2. Establish photo rights; normalize metadata/SHA/provenance.
3. Theme bootstrap/provider/toggle.
4. CSS reset/shell; App shell routes/session/CSRF/safety.
5. Cards/forms/feedback/offers/timeline; read-only presentation content for signed-out/sparse/error with separate error.
6. Restyle pages and trust gating.
7. Tests and documentation.
8. Deterministic validation and evidence.

## Compatibility and rollback

No dependencies or API changes; system fonts and local assets only; storage safe failure; revert listed files/remove six assets; no migration/data rollback; preserve `db.sqlite3` and `local_media`.

## Validation

`python scripts/validate-harness.py`; `python -m unittest scripts/test_verify.py`; `npm.cmd --prefix frontend ls --all --json --loglevel=silent`; `npm.cmd --prefix frontend run lint`; `npm.cmd --prefix frontend run test:coverage`; `npm.cmd --prefix frontend run build`; `.\scripts\verify.ps1`; `Get-FileHash frontend\src\assets\demo\*.jpg -Algorithm SHA256`.

Browser validation: routes `/`, `/marketplace`, `/collection`, `/listings/7`, `/transactions/7`, `/login`, `/demo/about` at 390x844, 768x1024, 1440x900, light/dark/system/keyboard/reduced motion; no overflow; warning; error explicit; sample no mutation; credits safe `rel`; local assets only.

## Evaluation impact

No identification/valuation/provider/generated-output contracts. AI-generated image is a blocker.

## Residual risks

Licenses can change; copyright license may not resolve trademark/privacy/property/model release; strip EXIF; sample mistaken real inventory hence disclaimers; bootstrap whitelist; current API outage; no git evidence; excluded `local_media`; no exact-SHA CI/publication.

## Actual evidence

### Implementation

- Added a responsive, local-font visual system with CSS-variable light and dark
  palettes, a pre-paint `light`/`dark`/`system` bootstrap, and an accessible
  named theme selector. Only the whitelisted visual preference is stored under
  `watchalot-theme`; it does not communicate with the API or decide a trust
  state.
- Reworked the shell with a skip link, desktop navigation, compact mobile
  bottom navigation, current-route indication, search route entry point,
  persistent exact demo safety message, responsive cards/forms, visible focus,
  reduced-motion support, and local system fonts.
- Added three explicitly fictional, read-only sample collector accounts
  (Aster Vale, Juniper Coil, and Rowan Hart) with different locally bundled
  real-photo posts. All preview actions are disabled and every preview surface
  states that the images and generic descriptions are illustrative/unverified.
  API failures remain separately visible and are never replaced by sample
  content.
- Added six approved Pexels photographs to `frontend/src/assets/demo/`,
  re-encoded as JPEG with zero EXIF entries. `frontend/src/demo/media.js`
  records creator, source page, retrieval URL/date, Pexels License URL,
  factual alt text, and final SHA-256; `/demo/about` renders the credits with
  safe `rel="noreferrer noopener"` external links.
- Preserved all API/CSRF/idempotency paths. The client now only exposes Leave
  review when the server response is `COMPLETED_DEMO`; transaction actions are
  still limited to the server-returned `availableActions`.

### Changed implementation/documentation files

- `frontend/index.html`; `frontend/src/App.jsx`; `frontend/src/styles.css`.
- `frontend/src/theme/ThemeProvider.jsx`; `frontend/src/demo/content.js`;
  `frontend/src/demo/media.js`; all six files in `frontend/src/assets/demo/`.
- `frontend/src/components/AppShell.jsx`, `ThemeToggle.jsx`, `Icon.jsx`,
  `DemoPreviewGallery.jsx`, `DemoSafetyBanner.jsx`, `FeedbackStates.jsx`,
  `ErrorBoundary.jsx`, `PostCard.jsx`, `WatchCard.jsx`, `ListingCard.jsx`,
  `OfferPanel.jsx`, `TransactionTimeline.jsx`, and `PhotoUploader.jsx`.
- `frontend/src/pages/WorkflowPages.jsx` and `AuthPage.jsx`.
- `frontend/src/tests/theme-demo-content.test.jsx`, `auth.test.jsx`,
  `components.test.jsx`, and `workflows.test.jsx`.
- `docs/PRODUCT.md`, `docs/ARCHITECTURE.md`, `docs/LOCAL_DEMO.md`, and
  `docs/TESTING.md`.

### Photo integrity and provenance check

`Get-FileHash frontend\\src\\assets\\demo\\*.jpg -Algorithm SHA256` passed;
all six files opened as `JPEG` with EXIF count `0`:

| Asset | SHA-256 |
| --- | --- |
| `watch-collection.jpg` | `3F1CE8FBA00BA759980F99331F112A4158EDF50AB8A6B9A2ACF6B9CCC8CAA715` |
| `watch-dial.jpg` | `5B4F0557380D55EC4B114933DFB115F77CE00F02E6A35D2AD040D046DCC7F38E` |
| `watch-hero.jpg` | `E63C43CE1F6F02C6E78D3C2550C04966BEF2CA6660C30EFC8B6B83A0185FF9C6` |
| `watch-marketplace.jpg` | `2096B24CF2195D7825918D773693B8BB0764AB208F5771FF0F5D28332C502A73` |
| `watch-workbench.jpg` | `437634EA494C270EEFCD3533C592340620A3B6539F79474F525F46C0E03DBD26` |
| `watch-wrist.jpg` | `E755A3DAEDC0846E4E83C859CE7DC4D977BD8E5F1D333B234A5E1419CFDAD76F` |

### Deterministic local checks

| Command | Result |
| --- | --- |
| `python scripts/validate-harness.py` | Passed: 3 specialist profiles, 6 skills, canonical 13-page PRD. |
| `python -m unittest scripts/test_verify.py` | Passed: 4 tests. |
| `npm.cmd --prefix frontend ls --all --json --loglevel=silent` | Passed: existing dependency tree only; no install or manifest/lockfile change. |
| `npm.cmd --prefix frontend run lint` | Passed with no warnings/errors; repeated after Architect remediation. |
| `npm.cmd --prefix frontend run test:coverage` | Passed after Architect remediation: 5 files, 17 tests; 86.90% statements, 83.33% branches, 90.06% functions, 100% lines. Includes authenticated compact-session regression. |
| `npm.cmd --prefix frontend run build` | Passed: Vite build completed; repeated after Architect remediation. |
| `.\\scripts\\verify.ps1` | Passed, exit 0: harness/unit checks; Django 40 tests, 94% coverage; frontend 5 files/16 tests and Vite build. |

Browser validation used only the local loopback app. At 1440x900, 768x1024,
and 390x844, `scrollWidth === clientWidth`; the light and dark selections set
the expected document theme, system remained available, the mobile bottom nav
was present, and all preview action buttons were disabled. The persistent exact
safety warning, visible local API outage notice, factual alt text, source
credits, and safe external-link rel values were confirmed. A mobile hero
heading/caption clipping issue found during inspection was fixed and rechecked.

#### Architect-block remediation evidence

- The narrow-screen session control now renders its actual stateful text: an
  authenticated session visibly says `Log out`; an unauthenticated session
  visibly says `Log in`. The prior CSS-generated `Log in` pseudo-label was
  removed, so CSS cannot contradict the action or its accessible name.
- `LoginPage.jsx` and `RegisterPage.jsx` were restored to their original
  minimal `AuthPage` wrappers. The `main.auth-main` landmark and all visual
  presentation remain in the approved `AuthPage.jsx` and `styles.css` scope.
- The local API was unavailable during the earlier loopback browser pass, so a
  real authenticated browser session could not be created without writing
  database state. The compact authenticated state is covered by the focused
  React regression test. A requested repeat 390x844 browser inspection could
  not be captured because the in-app browser connection was unavailable after
  the prior handoff; this is an explicit outstanding browser-evidence gap for
  review, not a fabricated result. No synthetic credentials, browser-state
  injection, or database mutation is used to manufacture that evidence.

### Deviations and skipped checks

- `$ai-generation-evals` and `$watchalot-evaluation` were not run: no
  identification, valuation, provider-output, or generated-output contract
  changed. No AI-generated image or AI provider was used.
- `git diff --check` could not run because the workspace has no Git metadata;
  the native Git command returned exit 129 with `Not a git repository`.
- The handoff's `watch-workbench.jpg` table had a mismatched direct-image
  filename; the asset was retrieved from the separately supplied approved
  10688097 Pexels URL and the exact actual retrieval URL is recorded in
  `frontend/src/demo/media.js` and `docs/LOCAL_DEMO.md`.
- The approved `.\\scripts\\verify.ps1` wrapper reported its `seed_demo`
  exercise inside an isolated Django `TestCase`; it did not run a standalone
  seed against the root database. No `db.sqlite3` mutation was observed, and
  no database mutation or rollback action was performed by this implementation.
  The exercise used only the test suite's synthetic accounts; no real data or
  providers were involved.

### Final review and completion evidence

- Architect verdict: `CONFORMS`.
- Independent Reviewer verdict: `APPROVE`.
- Lead decision: local implementation complete.

Final local evidence is the deterministic validation and focused remediation
evidence recorded above: the harness and wrapper checks passed, frontend lint
passed, the frontend suite passed with 17 tests and required coverage, and the
production build passed. The six locally bundled real-photography assets passed
SHA-256/JPEG/EXIF verification. No backend, `db.sqlite3`, `local_media`,
providers, manifests, lockfiles, or canonical PDF were modified.

The authenticated 390x844 browser capture remains a documented non-blocking
evidence gap: the local API was unavailable and the in-app browser connection
could not be re-established after the initial responsive pass. The direct
authenticated compact-session regression test passed, and no credentials,
browser-state injection, or database mutation was used to fabricate a capture.

Residual risks: Pexels licensing or third-party privacy/property/trademark
conditions may change; illustrative sample content can be mistaken for actual
inventory despite persistent labels; and no exact-SHA publication CI or
publication verification exists because publication was not authorized.

This plan records local completion only. It does not authorize staging,
committing, pushing, publishing, deployment, or external-provider use.
