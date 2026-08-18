# API

All endpoints are under `/api/v1` and return safe
`{"error":{"code":"stable_code","message":"safe user message"}}` envelopes.
`GET /meta` announces demo mode; `/auth/csrf`, `/auth/session`, registration,
login and logout use Django session authentication and CSRF.

Profiles, follows, feed, posts/comments/likes, collections/watches/photos,
listings/offers, transactions/reviews, notifications, search, and reports use
the routes in the active WA-002 ExecPlan. List endpoints accept `page` and
`pageSize` (maximum 50). Critical creates and state actions require an
`Idempotency-Key`; replay returns the original response and a conflicting reuse
returns 409 without a second mutation. Staff-only local moderation uses
`POST /reports/{id}/resolve` and appends a safe audit event.

Marketplace listing reads also accept bounded `brand`, `minPrice`, and
`maxPrice` filters. Offer inbox reads are recipient-scoped, including a buyer
receiving a seller counteroffer. Transaction detail returns only the actions
available to the signed-in actor in its current server-authoritative state; the
shipping action accepts a local tracking value, and all resulting states remain
non-binding demo data.

Watch photo streams are authorized object-by-object, return 404 when not
visible, preserve their validated content type, and include `X-Content-Type-
Options: nosniff`. No API accepts payment, identity, ID, SSN, tax, bank, or
shipping-document data.

Photo `GET` follows object visibility and therefore works without a session for
a publicly visible watch; non-visible/private objects still return 404. Photo
`DELETE` remains session-authenticated and owner-only. Listing creation locks
the owned watch and allows one listing only; a distinct idempotency key that
tries a duplicate receives `409 listing_exists` with the standard error
envelope, never an integrity-error response.

Profile and collection visibility are independent: `PUBLIC` profiles may have
`PRIVATE` collections, `FOLLOWERS` collections require an accepted follow,
`PRIVATE` collections are owner-only, and public viewers of a `PARTIAL`
collection receive only items marked `isPublic`. The same object policy applies
to collection, search, listing, and media paths. Stable error codes distinguish
idempotency conflict from domain failures such as `tracking_required`,
`invalid_transition`, and `photo_limit`.

Watch creates and owner updates accept brand, model, reference, box/papers,
visibility, public visibility, bounded condition and notes/description, sale
status, positive owner value, and bounded ownership disclosure. The API returns
those values in a stable watch representation. Feed entries include actor-owned
deletion capability and current `liked` state; `POST`/`DELETE` on the like
route return the resulting boolean state.
