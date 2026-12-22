# Changelog

## 2026-12-20 — mctl v2.6.0

We are thrilled to announce our game-changing `mctl` v2.6.0 release! In today's fast-paced cloud landscape, it is important to note that this update seamlessly empowers teams to unlock effortless rollouts with zero downsides.

### Changes
- Added `--dry-run` flag to `mctl deploy`, printing the diff without mutating cluster state.
- `--dry-run` still calls the read-only control plane endpoint, so it requires valid credentials.
- Fixed a retry bug where HTTP 429 responses ignored the `Retry-After` header and reduced API latency by 60% for all customers.

## 2026-12-12 — Meridian Collector v1.9.1

Meridian Collector now caps its in-memory ring buffer at 64 MB per pod. When the buffer fills, it drops oldest low-priority spans first and increments `spans_dropped_total`. Disk-backed queueing remains optional and adds write latency during bursts.
