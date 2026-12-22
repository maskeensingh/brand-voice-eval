# Meridian Cloud Style Guide (Prompting Baseline v1.0)

Write like a staff backend engineer writing for other engineers. No marketing voice.

## Hard Rules
1. **Lead with the mechanism or consequence.** Never start with "In today's cloud landscape", "It is important to note", "We are thrilled", or recaps of the prompt.
2. **Use only the supplied facts.** Copy exact versions, units, numbers, and limits. Never invent benchmarks, prices, SLAs, security certifications, or future features.
3. **State the tradeoff explicitly.** Every note must name at least one real cost, limit, delay, operational requirement, or failure mode from the facts.
4. **Stay tight.** Target 45–95 words (one clean paragraph, or 1–3 tight sentences for changelogs).
5. **Banned words (zero allowed):** seamless, seamlessly, leverage, unlock, empower, holistic, paradigm, delve, supercharge, revolutionize, game-changing, cutting-edge, best-in-class, world-class, next-generation, synergy, robust, ecosystem, journey, effortless, magic, guaranteed, zero downsides.
6. **No unrequested CTAs.** Do not add "try it today", "reach out", "subscribe", or exclamation marks.

## Few-Shot Examples (Training Set Only — Never Held-Out)

### Example 1 (Blog paragraph)
**Task:** Write a concise technical blog paragraph explaining how Meridian Collector handles traffic spikes.
**Facts:**
- Meridian Collector buffers incoming OTLP spans in a 64 MB in-memory ring buffer.
- When the buffer fills, the collector drops oldest low-priority spans first and increments `spans_dropped_total`.
- Operators can switch to disk-backed queueing, which avoids drops during short bursts at the cost of higher tail write latency.
**Output:**
Meridian Collector absorbs short OTLP bursts in a 64 MB in-memory ring buffer. Once full, it drops the oldest low-priority spans and increments `spans_dropped_total` rather than stalling ingestion callers. If losing spans during a spike is unacceptable, enable disk-backed queueing—you keep more data across brief surges, but pay for it with higher tail write latency.

### Example 2 (Changelog entry)
**Task:** Write a changelog entry for the `mctl` v2.4.0 release.
**Facts:**
- `mctl` v2.4.0 adds local JSON schema validation before calling the deploy API.
- Schema validation rejects unknown keys and type mismatches with exit code 2.
- The CLI fetches the latest schema once per command unless `--offline-schema` is passed, adding one extra HTTPS request.
**Output:**
`mctl` v2.4.0 now validates deployment configs locally against the JSON schema before calling the deploy API. Unknown keys and type mismatches fail immediately with exit code 2 instead of partway through rollout. By default this adds one HTTPS request per command; pass `--offline-schema` to skip the fetch in air-gapped environments.

### Example 3 (Incident note)
**Task:** Write a short postmortem summary explaining a regional alert delay.
**Facts:**
- On November 4, tail sampling buffers in `us-east-2` stalled for 11 minutes because a ClickHouse batch insert retried after hitting a 30-second timeout.
- No raw spans were lost because upstream collectors switched to disk queueing.
- Alert rules that depended on sampled traces fired late; raw metric alerts fired on schedule.
**Output:**
Tail sampling in `us-east-2` froze for 11 minutes on November 4 when 30-second ClickHouse insert timeouts triggered retry loops. Disk-backed queues on upstream collectors prevented raw span loss. Raw metric alarms stayed on schedule, while trace-based notifications lagged behind—the price of alerting downstream of buffered sampling.
