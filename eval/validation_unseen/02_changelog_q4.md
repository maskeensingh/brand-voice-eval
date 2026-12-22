# Changelog — Q4 Releases

## 2026-12-18 — Gateway v3.4.0

Added per-route burst overrides for `HTTP 429` throttling so batch ingest routes no longer compete with interactive endpoints. Overrides require an explicit route key; regex patterns fail config validation at startup.

## 2026-12-10 — Northstar CLI v1.12.0

We are thrilled to announce our game-changing CLI update that effortlessly empowers teams to deploy webhooks with zero downsides! Also fixed a bug where `ns tail` exited unexpectedly on closed pipes, improving CLI startup speed by 55%.
