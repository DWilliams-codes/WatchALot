# Observability

The closed-beta profile generates a fresh 32-hex request ID for every response
and returns it in `X-Request-ID`. Client correlation headers are ignored. The
only stdout request event fields are timestamp, level, event, ID, method,
resolver template, status, and duration. Paths, query strings, bodies, headers,
cookies, IP addresses, users, sessions, invite tokens, filenames, keys, SQL, and
exception text are never operational log fields.

Use an ID only to correlate a report with a controlled operator log stream. Do
not add log enrichments without privacy/security review. Methods, resolver
templates, statuses, and durations are bounded before serialization; malformed
values fall back to fixed safe values. Production logger propagation is disabled
so framework raw records do not bypass the allowlisted event writer.
