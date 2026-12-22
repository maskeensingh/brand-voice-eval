# Release Notes — Northstar v3.5.0

## Breaking Changes

Gateway v3.5.0 drops support for TLS 1.1 and non-AEAD TLS 1.2 cipher suites. Clients running unpatched CentOS 7 or Java 7 will fail handshakes after upgrading. Plan runtime upgrades before rolling out v3.5.0.

## Audit Export & Compliance

Audit logs now export hourly as gzipped JSONL files to customer-owned S3 buckets with SHA256 manifests. All exported records are fully SOC 2 certified and HIPAA compliant out of the box.

## Performance Notes

Connection pooling defaults to 50 sockets per worker instead of 25. This trims queueing during bursts, though each extra idle backend connection consumes additional Postgres RAM.
