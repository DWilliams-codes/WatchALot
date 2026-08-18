# Local-demo security boundary

No real customer, ID, SSN, payment, bank, tax, shipping, or authentication data
is permitted. Django sessions are HttpOnly/SameSite=Lax, CSRF is enabled, hosts
are loopback-only, and providers are demo-only. This is not production-ready.

The closed-beta profile requires explicit hosts, HTTPS origins, persistent
paths, a strong non-demo secret, and secure headers/cookies. It keeps admin,
public registration, marketplace, uploads, search results, and all external
capabilities disabled pending qualified review.
