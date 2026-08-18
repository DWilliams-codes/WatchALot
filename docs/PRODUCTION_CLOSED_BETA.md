# Closed-beta production foundation

WA-005 provides a fail-closed Django configuration profile only. It requires an
explicit strong non-demo secret, non-wildcard hosts, HTTPS CSRF origins, and
absolute persistent database, private-media, and instance-lock paths outside
this repository and temporary locations.

The profile disables admin, public registration, marketplace, search results,
uploads, payments, KYC, watch authentication, valuation, external market data,
email, push, and AI. Expiring single-use beta invites store only a SHA-256
digest. This is not deployment, provider activation, or publication readiness.

## Operational blockers before any deployment

This repository does not supply a production deployment. Before an authorized
operator deploys the profile, they must provide a WSGI process manager with one
worker for the SQLite beta, TLS termination, and a proxy boundary that sets
forwarded TLS headers only from an explicitly configured proxy IP/CIDR. HSTS is
deliberately opt-in and must be enabled only after the whole canonical host is
HTTPS-only.

The database and private media require encrypted persistent storage outside the
repository, tested backup and restore procedures, access monitoring, and secret
management outside source control. The readiness endpoint is intentionally
non-disclosing; operators must use monitoring that distinguishes liveness from
database/media/lock readiness without exposing filesystem paths or secrets.

Any multi-instance deployment requires a separately designed PostgreSQL,
shared-cache throttling/locking, private object storage, and safe photo
processing pipeline. None of those systems, nor background workers, are present
here. Public listing, offers, transactions, reviews, shipping, search results,
uploads, payments, KYC, authentication, valuation, external market data, email,
push, and AI remain disabled.

Legal/privacy approval is also required for terms, privacy notice, retention,
deletion, and incident-response procedures. Administrative access stays disabled
until a separately approved MFA/RBAC, audit, and document-access design exists.
