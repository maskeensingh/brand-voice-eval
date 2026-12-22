# Webhook Delivery Guide

Northstar signs every outgoing webhook request with `X-Northstar-Signature` using HMAC-SHA256 over the timestamp and raw request bytes. Always verify the signature against the unparsed body; re-serializing JSON alters whitespace and breaks validation.

```python
import hmac, hashlib
digest = hmac.new(secret, f"{ts}.".encode() + raw_body, hashlib.sha256).hexdigest()
```

## Retry Schedule and Timeouts

Failed deliveries retry up to 6 times across 4 hours with exponential backoff and random jitter. Webhook endpoints must reply with any `2xx` status within 10 seconds before Northstar marks the attempt timed out.

| Attempt | Typical Delay |
|---|---|
| 1 | 30 seconds |
| 2 | 2 minutes |

## Dead-Letter Queue

Deliveries that still fail after all 6 retries move to the dead-letter queue for 14 days so operators can inspect payloads and replay them manually. Dead-letter retention does not support automatic replay without explicit operator action.
