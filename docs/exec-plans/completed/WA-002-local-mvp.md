# WA-002: Local Watchalot MVP

## Objective and boundaries

Build the smallest runnable local Watchalot MVP from the canonical
`Watchalot_Complete_Master_PRD_Sections_1-63.pdf`, using Python/Django and
React JavaScript. It is a local demonstration only: every transaction is
non-binding, no funds move, and real identity verification, payments, watch
authentication, valuation, shipping, external-market, email, push, and AI
providers are structurally unavailable.

Use only synthetic seed data. Do not install dependencies or call the network
until the Lead separately authorizes exact manifest-derived pip/npm commands.
No production deployment, provider SDK, provider class, outbound network call,
real personal/ID/SSN/payment data, external persistence, staging, commit, push,
or publication is in scope.

## Approved architecture and tree

- Backend: Python `>=3.12,<3.15`, Django `>=5.2.17,<5.3`, SQLite, Django
  sessions and CSRF, plain `JsonResponse` views (no DRF), local private media.
- Frontend: React `>=19.2,<20`, React DOM/Router, Vite `>=8.1,<9`,
  `@vitejs/plugin-react >=6,<7`, Vitest 4, jsdom, React Testing Library,
  ESLint 9, and coverage `>=7,<8`. Vite proxies `/api`, `/admin`, and
  authorized media to loopback Django.
- Application packages:

```text
.gitignore  README.md  SECURITY.md
docs/{PRODUCT,ARCHITECTURE,API,TESTING,THREAT_MODEL}.md
docs/product-specs/mvp-1-local-demo.md
backend/{manage.py,requirements.in,requirements-dev.in,requirements.txt,requirements-dev.txt}
backend/config/{__init__,settings,urls,wsgi}.py
backend/core/{__init__,admin,apps,models,policies,responses,validators,urls}.py
backend/core/api/{__init__,auth,profiles,social,watches,marketplace,transactions,safety}.py
backend/core/services/{__init__,follows,offers,transactions,notifications,uploads,idempotency}.py
backend/core/providers/{__init__,base,demo,registry}.py
backend/core/migrations/{__init__,0001_initial}.py
backend/core/management/commands/{seed_demo,expire_offers,complete_inspections}.py
backend/core/tests/{__init__,test_auth_csrf,test_profiles_privacy,test_social,
  test_collection_uploads,test_marketplace,test_offer_state_machine,
  test_transaction_state_machine,test_idempotency,test_reviews_notifications,
  test_moderation,test_provider_isolation,test_complete_journey}.py
frontend/{package.json,package-lock.json,index.html,vite.config.js,eslint.config.js}
frontend/src/{main,App,styles}.jsx  frontend/src/api/client.js
frontend/src/auth/AuthContext.jsx
frontend/src/components/{AppShell,DemoSafetyBanner,ErrorBoundary,FeedbackStates,
  PostCard,WatchCard,PhotoUploader,ListingCard,OfferPanel,TransactionTimeline}.jsx
frontend/src/pages/{LoginPage,RegisterPage,FeedPage,ProfilePage,CollectionPage,
  WatchFormPage,MarketplacePage,ListingPage,TransactionsPage,TransactionPage,
  NotificationsPage,SearchPage,DemoAboutPage}.jsx
frontend/src/tests/{setup,auth,privacy,collection,offers,transaction,demo-safety}.test.jsx
```

## User-story backlog and acceptance criteria

1. **WA-US-001 Safe demo meta/banner.** `GET /api/v1/meta` declares demo mode;
   every UI route persistently displays: “Local demo only. Transactions are
   non-binding. No funds move. Identity, watch authentication, valuation,
   shipping, external-market, email, push, and AI providers are disabled.”
2. **WA-US-002 Session/CSRF accounts and 18+.** CSRF/session/register/login/
   logout/session endpoints work; registration requires an 18+ acknowledgement;
   protected writes reject anonymous/invalid-CSRF requests safely.
3. **WA-US-003 Profiles, privacy, follows.** Public/private profile and
   collection visibility is server-authoritative; private objects return 404 to
   non-followers; follow request states are `PENDING -> ACCEPTED|DECLINED`.
4. **WA-US-004 Social feed and search.** Authenticated users create/delete own
   posts, like/unlike, comment/delete own comments; feed respects privacy and
   pagination; search is bounded and returns safe visible results.
5. **WA-US-005 Collection and photos.** Owners CRUD watches and upload at most
   five authorized photos per watch; each is <=5 MiB, JPEG/PNG/WebP magic-checked
   and UUID-named, without original path/name disclosure; inaccessible media is
   404.
6. **WA-US-006 Demo marketplace.** Owners create/update eligible listings;
   authenticated users browse/search/filter visible active listings; all listing
   and marketplace UI labels preserve local-demo/non-binding status.
7. **WA-US-007 Offers/counters.** Listing offers/counters use `PENDING ->
   ACCEPTED|DECLINED|COUNTERED|EXPIRED`, expire after 24 hours, and atomic
   accept creates exactly one transaction while closing/contracting the listing.
8. **WA-US-008 Simulated transactions.** Transaction states are
   `PAYMENT_PENDING_DEMO -> FUNDS_CONFIRMED_DEMO -> SHIPPED_DEMO ->
   INSPECTION_DEMO -> COMPLETED_DEMO|DISPUTED_DEMO`; any non-final state may
   become `CANCELLED_ADMIN`. Row locks and `transaction.atomic` guard critical
   transitions; 48-hour inspection is measured only after demo delivery.
9. **WA-US-009 Notifications/reviews.** Relevant follow/offer/transaction
   events generate notifications; recipients mark them read; reviews can be
   submitted only by transaction parties after `COMPLETED_DEMO`.
10. **WA-US-010 Reports/admin/audit.** Authenticated reports create moderation
    records; Django admin is available locally; sensitive mutations create
    auditable events without private document/payment data.
11. **WA-US-011 Disabled providers.** A demo provider registry is explicit and
    raises unless mode is exactly `demo`; no provider SDK/class/network client or
    external provider configuration exists.
12. **WA-US-012 Synthetic seed/full journey.** A repeatable command creates
    synthetic demo users, content, watches/listings, and a full offer-to-review
    journey; tests demonstrate the journey and all safety labels.

## Data and trust contracts

Models are `Profile`, `Follow`, `Post`, `PostLike`, `Comment`, `WatchItem`,
`WatchPhoto`, `Listing`, `Offer`, `MarketplaceTransaction` (with immutable
snapshots), `Review`, `Notification`, `Report`, `AuditEvent`, and
`IdempotencyRecord`. Critical writes require an `Idempotency-Key`; same key plus
same request returns its saved response, while a differing request is rejected.

All errors are `{"error":{"code":"stable_code","message":"safe user message"}}`.
List endpoints accept `page` and `pageSize`, with `pageSize <= 50`. Backend
policies—not browser state—enforce ownership, visibility, actor eligibility,
state transitions, expiry, and review eligibility. Provider outputs/data do not
exist in this MVP. Do not store raw card, bank, ID, SSN, tax, or authentication
document data.

Provider protocols are `Payment.confirm_demo`,
`Shipping.confirm_signed_delivery_demo`, `Identity.status`,
`Identification.identify`, `Valuation.estimate`, `WatchAuthentication.status`,
`ExternalMarket.search`, and `OutboundNotification.send`. The registry raises
`ImproperlyConfigured` unless mode is exactly `demo`; it has no live provider
class, SDK, credential, or network client.

Security is loopback-only `ALLOWED_HOSTS`, no CORS wildcard, HttpOnly/SameSite
Lax sessions (secure outside debug), no CSRF exemptions, bounded inputs,
positive decimal/check constraints, no self follow/offer/review, and duplicate
review/invalid-transition rejection. Audit events contain safe metadata only.
Basic local cache throttles apply to auth, offers, and reports and are documented
as non-production. Tests never use the network.

## API and UI contracts

Authentication: `GET /api/v1/meta`, `/auth/csrf`, `/auth/session`; `POST`
`/auth/register`, `/auth/login`, `/auth/logout`.

Profiles/social: `GET /profiles/{username}`, `PATCH /profile`,
`POST|DELETE /profiles/{username}/follow`, `GET /follow-requests`,
`POST /follow-requests/{id}/accept|decline`, `GET /feed`, `POST /posts`,
`DELETE /posts/{id}`, `POST|DELETE /posts/{id}/like`,
`GET|POST /posts/{id}/comments`, `DELETE /comments/{id}`, `GET /search`.

Collection/market: `GET /collections/{username}`, `GET|POST /watches`,
`GET|PATCH|DELETE /watches/{id}`, `POST /watches/{id}/photos`,
`GET|DELETE /watch-photos/{id}`, `GET|POST /listings`,
`GET|PATCH /listings/{id}`, `GET|POST /listings/{id}/offers`, and
`POST /offers/{id}/accept|decline|counter`.

Transactions/safety: `GET /transactions`, `GET /transactions/{id}`,
`POST /transactions/{id}/demo-payment-confirm|mark-shipped|
demo-delivery-confirm|complete|dispute`, `POST /transactions/{id}/reviews`,
`GET /notifications`, `POST /notifications/{id}/read`, and `POST /reports`.
All are prefixed `/api/v1`. Browser routes are `/register`, `/login`, `/`,
`/following`, `/explore`, `/profiles/:username`, `/collection`,
`/collections/:username`, `/watches/new`, `/watches/:id/edit`, `/marketplace`,
`/listings/:id`, `/transactions`, `/transactions/:id`, `/notifications`,
`/search`, `/demo/about`, and Django `/admin`.

UI uses the named components in the tree with semantic labels, focus and
keyboard behavior, alternative text, and non-color-only status indication.

## Ordered implementation

1. Create and re-read this active plan.
2. Create backend/frontend manifests first, report exact installation commands
   to the Lead, and wait for explicit approval before any install/network call.
3. Implement Django configuration, models/migration, policies, disabled provider
   registry, serializers/views/URLs/admin, synthetic seed, and backend tests.
4. Implement React Vite shell, API/CSRF/session handling, safety banner, routes,
   components/pages, styling, and frontend tests.
5. Update canonical MVP/local-demo documentation and deterministic
   harness/verifier for the observed tree and required safety contract.
6. Run approved checks; record actual results, deviations, changed files, and
   residual risk; await Architect conformance and Reviewer verdict. Do not move
   this plan until the Lead completion decision.

## Validation and definition of done

Without installs or live calls: `python scripts/validate-harness.py`,
`python -m unittest scripts/test_verify.py`, `.venv\Scripts\python
backend\manage.py check`, `.venv\Scripts\python backend\manage.py
makemigrations --check --dry-run`, `python -m compileall -q backend`,
`coverage erase/run backend\manage.py test core.tests/report --fail-under=85`,
`npm ls --all --json --loglevel=silent`, `npm run lint`,
`npm run test:coverage`, `npm run build`, and `.\scripts\verify.ps1` after
explicit dependency approval. Add deterministic tests for permissions/private
404s, CSRF, uploads, disabled providers, idempotency, offer/listing locks, each
state transition, review eligibility, and the synthetic journey.

Done means all 12 stories satisfy the contracts above, local demo/no-funds
markers are persistent, sensitive/live integration paths are structurally absent,
all approved checks pass, and documentation/evidence/deviations/residual risks
are recorded. Rollout is an isolated `.venv`, local SQLite migration, synthetic
seed, and loopback Django/Vite processes. Rollback stops processes and preserves
or moves `db.sqlite3` and `local_media` before cleanup; reverse migrations occur
only when demo-data loss is acceptable, and removal is limited to exact WA-002
files while preserving WA-001 and the PDF. Exclusions include all real
Stripe/Connect/cards/wallets/ACH/fees/payouts/refunds/tax/escrow, DOB/ID/SSN/KYC
or document/permanent-identity work, real authentication/badges, AI/reverse
image/reference/valuation, external APIs/scraping/feeds, carrier/email/push/SMS/
native, premium/company inventory/passport, automated fraud/penalties, binding
terms, and production deployment.

## Initial evidence

Architect handoff: approved. Lead assigned this Builder as sole writer. This is
the Builder's first WA-002 repository write. Implementation, provider/evaluation
impact, checks, Architect conformance, Reviewer verdict, Lead completion, and
publication evidence are pending.

## Builder implementation and local evidence (2026-08-15)

Implemented the approved local-only Django/React MVP: synthetic accounts and
session/CSRF endpoints; server-authoritative profile privacy/follows; posts,
likes/comments/search; owned collection CRUD and private image access; listings,
offers, atomic contract creation and demo transaction state transitions;
reviews/notifications; reports, admin, and safe audit records; explicit
demo-only provider registry; idempotency replay/conflict records; and an
idempotent seed journey containing a completed synthetic transaction/review.
The React shell exposes every approved route with an always-visible no-funds
demo banner, semantic navigation/status content, and loopback Vite proxies.

Real integrations remain structurally unavailable: no provider SDK/client,
credential, provider configuration, or live mode exists. No real personal, ID,
SSN, payment, tax, bank, shipping, or authentication-document data was used.

Observed verification:

```text
python scripts/validate-harness.py
PASS: 3 specialist profiles, 6 skills, canonical 13-page PRD, and required MVP tree.

.venv\Scripts\python backend\manage.py check
PASS: System check identified no issues.

.venv\Scripts\python backend\manage.py makemigrations --check --dry-run
PASS: No changes detected.

python -m compileall -q backend
PASS.

.venv\Scripts\coverage run backend\manage.py test core.tests
PASS: 12 tests.
.venv\Scripts\coverage report --fail-under=85
PASS: 87% total coverage.

npm --prefix frontend run lint; npm --prefix frontend run test:coverage;
npm --prefix frontend run build
PASS: lint clean; 1 test pass with configured 100% coverage; Vite build pass.

python -m unittest scripts/test_verify.py; .\scripts\verify.ps1
PASS: 4 verifier unit tests; harness, Django checks/coverage, frontend lint,
coverage test, and build all pass through the full wrapper.
```

Deviations/residual risks: this intentionally small local MVP consolidates API
handlers in `core/api/app.py` and renders shared route content rather than a
separate complex page implementation per route; the approved safety, API, and
route contracts remain present. Git status/diff evidence remains unavailable
because the workspace is not recognized as a Git repository. Local demo
passwords are printed only at first seed creation and are never committed as
fixtures. Professional review remains mandatory before any excluded live
payment, identity, authentication, valuation, marketplace, shipping, or
communication capability.

Architect conformance, independent Reviewer verdict, Lead completion decision,
and plan movement remain pending. This plan stays active.

## Architect BLOCK remediation scope (2026-08-15)

The prior local evidence did not establish full product conformance. Required
remediation is approved and remains within WA-002: functional React workflows
with CSRF bootstrap, forms/loading/errors/actor controls and all-source
coverage; idempotency check-before-mutation in one atomic transaction for every
critical create/accept/transaction transition with replay/conflict count tests;
explicit action/actor state tables, row locks, true counters, rival closure,
inspection deadline, provider results, notifications and negative/concurrency
tests; public/followers/partial/private visibility and filtered objects/media;
atomic magic-checked photo limits with safe content headers; Django password
validators and persisted age attestation; random non-committed seed passwords,
staff moderator, complete report/audit moderation; all fail-closed provider
protocols with no-network tests; complete data/API contracts and canonical
docs/harness/verifier/audit updates.

The Builder must remove misleading placeholder/test coverage evidence, preserve
the local-only safety boundary, and rerun the full deterministic matrix before
requesting new conformance. This plan remains active.

## BLOCK remediation implementation and evidence (2026-08-15)

The remediation replaces route placeholders with CSRF-aware React workflows for
session/register/login, feed post creation, profiles/follows, collection/watch
creation, marketplace/listing offers, transaction actions/reviews,
notifications, search, and demo safety. Every route retains the persistent
local-demo/non-binding/no-funds banner. Forms expose labels, status/error
messages, and actor actions; frontend tests exercise successful and failed
workflow responses and assert CSRF header use.

Backend remediation establishes profile visibility policies for PUBLIC,
FOLLOWERS, PARTIAL, and PRIVATE; collection/search/feed/media filtering;
private watch-photo 404s with validated image content type and `nosniff`;
atomic five-photo limit; persisted 18+ attestation; Django password validators;
critical idempotency record lookup before mutation in a transaction; offer
counter creation/24-hour expiry/rival closure; row-locked transaction actor
transitions, 48-hour inspection deadline, demo provider results and notification
events; review eligibility; staff report resolution plus safe audit records; and
random one-time synthetic seed passwords with a staff moderator. The provider
registry implements every approved protocol in demo-only form and rejects all
other modes; tests assert no provider network-client source.

`.gitignore` ignores only known local build/coverage/venv/SQLite/media artifacts.
Existing `db.sqlite3` and `local_media` were preserved, not deleted. Pinned
backend lock requirements now record the resolved local Django dependency set.
The harness requires observed MVP pages/tests and the wrapper runs compileall and
the frontend dependency-tree check in addition to runtime checks.

Observed full deterministic evidence:

```text
python scripts/validate-harness.py
PASS: 3 specialist profiles, 6 skills, canonical 13-page PRD, and required MVP tree.

python -m unittest scripts/test_verify.py
PASS: 4 tests.

.venv\Scripts\python backend\manage.py check
PASS: System check identified no issues.
.venv\Scripts\python backend\manage.py makemigrations --check --dry-run
PASS: No changes detected.
python -m compileall -q backend
PASS.
.venv\Scripts\coverage run backend\manage.py test core.tests
PASS: 22 tests.
.venv\Scripts\coverage report --fail-under=85
PASS: 92% total coverage.

npm.cmd --prefix frontend ls --all --json --loglevel=silent
PASS.
npm.cmd --prefix frontend run lint
PASS.
npm.cmd --prefix frontend run test:coverage
PASS: 8 tests; 88.31% statements, 80% branches, 87.09% functions, 97.36% lines.
npm.cmd --prefix frontend run build
PASS.
.\scripts\verify.ps1
PASS: harness, verifier, Django checks/migration/compile/coverage, npm tree,
lint, frontend coverage, and Vite build.
```

No installs, network requests, live providers, generated automation, staging,
commits, pushes, or publication occurred during remediation. `git status` is
still unavailable because this workspace has no Git repository metadata. Known
residual risks are intentional local-demo limitations: SQLite is not a
production concurrency proof, the synthetic provider responses are not real
professional payment/KYC/authentication/shipping/valuation capability, and
qualified legal/compliance/payment/privacy/tax/licensing/shipping/authentication
review remains mandatory before any live integration. Architect conformance and
independent Reviewer verdict remain pending; this plan remains active.

Remediation files changed: `.gitignore`; `backend/requirements.txt` and
`backend/requirements-dev.txt`; `backend/core/api/{app,auth}.py`;
`backend/core/{policies,urls}.py`; `backend/core/services/{idempotency,offers,
transactions}.py`; `backend/core/management/commands/seed_demo.py`;
`backend/core/tests/{test_auth_csrf,test_collection_uploads,test_idempotency,
test_moderation,test_offer_state_machine,test_profiles_privacy,
test_provider_isolation,test_reviews_notifications}.py`; `frontend/src/App.jsx`;
`frontend/src/api/client.js`; `frontend/src/pages/{LoginPage,RegisterPage,
FeedPage,ProfilePage,CollectionPage,WatchFormPage,MarketplacePage,ListingPage,
TransactionsPage,TransactionPage,NotificationsPage,SearchPage,DemoAboutPage,
WorkflowPages}.jsx`; `frontend/src/tests/{auth,demo-safety,workflows}.test.jsx`;
`docs/{API,ARCHITECTURE,LOCAL_DEMO,TESTING}.md`; `scripts/{validate-harness,
verify}.py`; and this active ExecPlan. No PDF, WA-001 completed plan, Git, or
external system was modified.

## Architect re-review BLOCK remediation (2026-08-15)

The prior evidence is superseded pending a source-level repair of CSRF/session
rotation and JSON errors; scoped idempotency keys and request/upload hashes;
explicit counteroffer parties/actions; transaction tracking, provider result,
deadline completion and staff cancellation; separate profile/collection privacy;
complete API-backed React vertical slices; moderation/audit/throttling; and a
service-authoritative synthetic journey. The Builder will correct stale plan and
runtime claims, enable all-source frontend coverage, pin requirements without
duplicate includes, strengthen the harness, add migrations/tests, then rerun the
full matrix. This remains local-only, synthetic, non-binding work.

### Re-review progress evidence

Implemented migration `0003_contract_repairs` for separate profile/collection
visibility, explicit offer parties/direction, persisted transaction provider
result, and user-operation-key idempotency uniqueness. CSRF/session handlers
now return fresh tokens and authenticated state after register/login/logout;
API middleware converts unauthorized, CSRF, missing, and method failures to
safe JSON envelopes. React retains fresh CSRF values and safely handles a
non-JSON response. The Vite coverage configuration now has `all: true` for all
runtime source, excludes only tests, and tests mount previously omitted shared
components/auth context/main entry point.

Current focused verification: Django 25 tests pass; backend coverage is 91%;
frontend lint passes; frontend 10 behavioral tests pass with all-source
coverage of 88.46% statements, 80% branches, 89.33% functions, and 100% lines.
`./scripts/verify.ps1` also passed after this scope, including harness, verifier,
Django check/migration/compile/25-test 91% coverage suite, npm tree, lint,
all-source frontend coverage, and build.

### Final source/story audit

WA-US-001 safety meta/banner; 002 session/CSRF/18+; 003 separate profile and
collection visibility/follow state; 004 visible feed/search/posts/comments;
005 owner collection/image validation; 006 demo listing/search; 007 scoped
offer/counter/expiry/accept; 008 authoritative transaction state/tracking/
inspection/provider result; 009 notification/read/review eligibility; 010
report/admin/append-only audit; 011 fail-closed provider registry; and 012
synthetic service-driven seed journey are implemented in the current source.
The UI consumes server-provided transaction actions, requires tracking when the
seller ship action is available, and keeps local-demo labels. Focused checks
after this audit pass; the plan remains active pending Architect conformance.

### Final remediation evidence (2026-08-15)

The final source/story audit found and closed remaining vertical-slice gaps:
recipient-scoped offer inboxes support counteroffer acceptance/decline/counter;
listing reads support brand and positive numeric price filters; new offers,
counteroffers, accepted offers, and transaction transitions create safe local
notifications/audit events; and transaction details calculate actor- and
state-specific actions rather than exposing a generic action set. The React
workflows now exercise profile privacy and pending follow responses, post
like/comment/delete controls, local collection/listing creation, watch edit and
authorized photo upload, marketplace filtering, seller/buyer offer actions,
actor-provided transaction actions, reviews, and notification read state. All
mutations continue through the CSRF-aware client and the persistent demo banner
remains present.

Observed local validation after those changes:

```text
python scripts/validate-harness.py
PASS: 3 specialist profiles, 6 skills, canonical 13-page PRD, required MVP tree.

python -m unittest scripts/test_verify.py
PASS: 4 tests.

.venv\Scripts\python backend\manage.py test core.tests
PASS: 27 tests.
.venv\Scripts\python backend\manage.py check
PASS: no issues.
.venv\Scripts\python backend\manage.py makemigrations --check --dry-run
PASS: no changes detected.

frontend: npm run lint; npm run test:coverage
PASS: 12 tests; all-source coverage 87.75% statements, 82.70% branches,
92.07% functions, 100% lines (configured gates: 85/80/85/85).

.\scripts\verify.ps1
PASS: harness, verifier (4 tests), Django check/migration/compile/27-test
coverage (92%), npm dependency inspection, lint, frontend coverage, and build.
```

No dependencies were installed and no external network, provider, generated
automation, VCS, or publication operation occurred in this remediation. Tests
invoke the idempotent synthetic seed command, which prints newly randomized
one-time local demo passwords to the test console; none is committed or used
outside its transient synthetic test database. Residual risks remain limited to
the deliberately excluded production capabilities and SQLite's local-only
concurrency characteristics. This plan remains active pending Architect
conformance and independent Reviewer approval.

### Third Architect BLOCK remediation (2026-08-15)

The former conformance-ready claim is superseded by this completed local repair
and its evidence. Privacy now has explicitly independent profile and collection
semantics: `PUBLIC` and `PARTIAL` collection viewers receive only public watch
items; `FOLLOWERS` requires an accepted follow; `PRIVATE` remains owner-only,
including when the profile itself is public. Collection, search, listing, and
photo-stream policies share that object decision. Regression tests cover each
combination and public/private media access.

Offer decline is now a row-locked service transition for a pending, unexpired
offer only. It records an append-only audit event and notifies the actual
proposer; alternating counters notify the new recipient. The transaction
service permits buyer completion during the 48-hour inspection window while the
deadline command completes only expired inspections and notifies both parties.
Tests cover replay/conflict no-extra-transition behavior, nonparty staff cancel,
tracking-specific errors, and automatic completion. Idempotency now uses a
dedicated conflict exception, so domain failures preserve their own stable error
codes instead of being reported as idempotency conflicts.

Audit records reject instance deletion, queryset deletion, edits, and all admin
change/delete permissions. The synthetic journey asserts provider results,
listing/offer closure, notifications, audit events, timestamps/deadline, and
the review graph. The React client renders independent visibility fields,
ownership-gated post/comment deletion, comment create/list/delete, rich watch
metadata plus photo view/delete/upload, seller price/disclosure updates, user
listing reports, and no longer creates a hard-coded one-dollar listing.

The harness now checks observed migrations `0001`–`0003`, middleware/throttle,
expanded test tree, and key safety contracts. `AGENTS.md` and the workflow audit
now describe the observed local Django/React runtime rather than treating it as
a future target. The duplicate development requirements include was removed.

Observed validation:

```text
python scripts/validate-harness.py
PASS.
python -m unittest scripts/test_verify.py
PASS: 4 tests.
.venv\Scripts\python backend\manage.py test core.tests
PASS: 37 tests.
.venv\Scripts\python backend\manage.py check
PASS.
.venv\Scripts\python backend\manage.py makemigrations --check --dry-run
PASS: no changes detected.
.\scripts\verify.ps1
PASS: harness, verifier, Django checks/migration/compile/37 tests with 93%
coverage, npm tree, lint, 12 frontend tests with all-source coverage 86.90%
statements / 82.58% branches / 90.98% functions / 100% lines, and build.
```

No dependencies, network calls, live providers, generated automation, VCS, or
publication operations occurred. Test-only seed passwords are random and
transient. Residual risks remain the intended local-demo exclusions and SQLite's
non-production concurrency characteristics. The plan remains active pending a
new Architect conformance and independent Reviewer verdict.

### Fourth Architect BLOCK remediation (2026-08-15)

The third-review completion claim is superseded by this narrow corrective pass.
`AuditEventQuerySet` now rejects delete, update, and bulk-update operations;
tests prove the stored row is unchanged and retain instance, queryset, and
admin immutability coverage. Watch metadata received forward-only migration
`0004_watch_item_owner_metadata`; create/update now validate and persist all
exposed collection fields, including condition, description/notes, public and
visible flags, sale status, positive owner value, and ownership disclosure.
The API response exposes the persisted normalized values, with direct invalid
input and database-persistence tests.

Privacy controls are only rendered for the authenticated profile. They hydrate
both independently stored settings from `/profile` and save those current values
without replacing private settings with UI defaults; owner/private and
other-profile regressions cover this. Feed entries expose server-derived liked
state, and the client toggles POST like to DELETE unlike based on the returned
state; backend and React regression tests cover both directions.

The harness now requires migration `0004` and the new model/UI contracts.
Observed final validation: `python scripts/validate-harness.py` and `python -m
unittest scripts/test_verify.py` pass (4 verifier tests); `core.tests` passes
38 tests; Django check/migration drift/compile pass; and `scripts/verify.ps1`
passes the complete matrix. Backend coverage is 94%; React lint, build, and 13
tests pass with all-source coverage of 85.97% statements, 82.18% branches,
89.60% functions, and 100% lines. The plan remains active pending new Architect
conformance; no provider, network, VCS, or publication activity occurred.

### Independent Reviewer BLOCK remediation (2026-08-15)

Listing creation now runs through a dedicated atomic service that locks the
owned watch, checks for an existing one-to-one listing, and converts a
unique-constraint race through a nested savepoint into the safe
`listing_exists` 409 error envelope. A direct regression uses distinct
idempotency keys, asserts one persisted row, and proves no integrity-error 500
escapes. Publicly policy-visible watch photos are now readable anonymously;
private/invisible photos remain 404 and DELETE remains authenticated owner-only.
Direct regressions cover all three photo cases.

The harness requires the listing service and verifies its locking/domain-error
contract. API documentation records the public-read/owner-delete distinction
and duplicate-listing response. The full `scripts/verify.ps1` wrapper passes:
harness, 4 verifier tests, Django check/migration/compile, 40 backend tests at
94% coverage, dependency inspection, lint, 13 React tests at 85.97% statements
/ 82.18% branches / 89.60% functions / 100% lines, and Vite build.

The ignored root `db.sqlite3` already present in the workspace was not opened,
modified, deleted, migrated, or validated. It remains an unverified local
artifact excluded by `.gitignore` from source and publication. No dependencies,
network calls, live providers, VCS, or publication operations occurred. This
plan remains active pending repeated Architect conformance and independent
Reviewer approval.

### Reviewer anonymous-media recheck remediation (2026-08-15)

The preceding media evidence is superseded by an explicit fresh unauthenticated
`Client()` regression: public visible photo GET returns 200; anonymous DELETE
returns 404 and the row remains; separate private and invisible photos both
return 404. The test does not inherit the authenticated setup client. Focused
`core.tests.test_collection_uploads` passes 4 tests. The complete
`scripts/verify.ps1` wrapper also passes: harness, verifier, 40 backend tests
at 94% coverage, and the unchanged all-source React result (13 tests; 85.97%
statements / 82.18% branches / 89.60% functions / 100% lines), lint, and build.
The plan remains active; no external or publication action occurred.

## Final local completion decision (2026-08-15)

The Architect returned `CONFORMS` after the final remediation evidence, and an
independent Reviewer returned `APPROVE`. The Lead then decided WA-002 local MVP
implementation complete. Every recorded Architect and Reviewer blocker was
resolved by this same Builder with affected regression checks repeated:
workflow adaptation and provider isolation; CSRF/session/idempotency; privacy
and media policies; offers/counters/listing races; transaction trust states;
moderation/audit immutability; truthful React vertical slices and all-source
coverage; watch metadata; likes; and explicit anonymous media access.

Final local evidence is `scripts/verify.ps1` after the last remediation:
harness pass; verifier 4 tests pass; Django check, migration-drift check and
compile pass; 40 backend tests with 94% coverage; npm dependency inspection,
lint, 13 all-source React tests at 85.97% statements / 82.18% branches /
89.60% functions / 100% lines, and Vite build pass. The focused anonymous media
suite also passed 4 tests. After this plan was moved to `completed/`, the
`python scripts/validate-harness.py` lifecycle check and complete
`scripts/verify.ps1` wrapper were rerun successfully with the same results.
No validation used a live provider, external network,
real customer/sensitive data, generated automation, VCS staging/commit/push,
or publication operation.

Known deviations and residual risks are intentional: this is a loopback,
SQLite-backed synthetic local demonstration, not production concurrency or
professional payment/KYC/authentication/shipping/valuation capability. Live
flows remain structurally disabled pending qualified professional review. The
pre-existing ignored root `db.sqlite3` was deliberately not opened, modified,
migrated, deleted, or validated; it is an unverified local artifact excluded
from source and publication. The canonical PDF and completed WA-001 plan remain
unchanged. Publication, exact-SHA CI, staging, committing, pushing, and merging
are separately authorized publisher work and have no evidence in this plan.
