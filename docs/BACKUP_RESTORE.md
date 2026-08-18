# Backup and restore rehearsal

Closed-beta operations require explicit persistent, distinct backup and
rehearsal roots plus a dedicated operations HMAC key. The operator—not this
application—chooses a documented backup and rehearsal frequency. Before each
authorized offline operation, run production preflight and capture only the
command result, timestamp, generated request ID (if present), and the signed
artifact identifier in the approved operations record. Then use
`backup_sqlite NAME`, `rehearse_sqlite_restore NAME TARGET`,
`build_media_manifest NAME`, and `verify_media_manifest NAME`.

Names are restricted basenames. Backups use SQLite's backup API, integrity/FK
checks, SHA-256, signed manifests, atomic publication, and no overwrite.
Rehearsal restores only a new isolated target and never modify configured live
database settings. A rehearsal is evidence only after the source backup and
manifest verify, the new target passes integrity/FK/current-migration checks,
and the operator records the generic success/failure outcome. Never treat a
command invocation as fabricated evidence of recovery.

Roots must be private, persistent, outside the repository and temporary paths,
and mutually distinct from database, media, and lock locations. This code does
not itself provide off-host replication, encryption at rest, independent
storage accounts, access governance, or retention. Production operators must
provide those controls, rotate the dedicated HMAC key through approved secret
management, retain old keys only as long as verification policy requires, and
re-sign/re-verify artifacts under the replacement policy. Retention/deletion is
not automated.

`operations_status` is intentionally non-disclosing. It reports media ready
only when `WATCHALOT_OPERATIONS_MEDIA_MANIFEST` names a signed, currently
verifiable manifest; it also checks configured SQLite integrity, migration
leaves, persistent readiness, roots, and HMAC material. Any unavailable value
causes a nonzero command result and must be investigated without adding paths,
counts, filenames, or secrets to tickets.
