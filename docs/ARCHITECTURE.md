# Local MVP architecture

Django JSON endpoints and SQLite run on loopback. React/Vite proxies local API,
admin, and authorized media paths. Provider isolation rejects every non-demo
mode, so no external network integration is available.

Server policies decide profile/collection/watch visibility (PUBLIC, FOLLOWERS,
PARTIAL, or PRIVATE), object ownership, transaction actors, review eligibility,
and provider use. Critical mutations use one atomic idempotency record lookup
before their producer; offers/listings and transaction transitions use row locks.
Demo provider results are deterministic local values only and never call a
socket, SDK, credential, webhook, or external endpoint.

## Closed-beta production boundary

The separate production settings parse only explicit environment values and put
capability denial before API handlers. Production throttling stores a hashed
scope/IP key in SQLite; the local demo retains its in-memory throttle. Metadata
is informational only and never authorizes a disabled capability.

## Frontend appearance and preview assets

The React shell stores only a strict `light`, `dark`, or `system` visual
preference under `watchalot-theme`; it is applied before application mount and
cannot affect identity, authorization, payments, offers, reviews, or any other
server-authoritative state. Curated preview content and six re-encoded,
metadata-free JPEG files are bundled by Vite in `frontend/src/assets/demo/`.
They are static imports, not external requests, API responses, or `local_media`
uploads. Photo provenance is application-owned in `frontend/src/demo/media.js`
and rendered at `/demo/about`.
