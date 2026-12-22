# Tail Sampling Overview

Meridian Trace supports tail sampling so teams can store complete error traces while dropping routine healthy requests. Tail sampling buffers spans in memory for up to 15 seconds before evaluating rules.

This introduces a clear tradeoff: storage volume drops when healthy traffic is sampled down, but trace-derived alerts cannot fire until the buffer closes. If an alert must fire within seconds of a symptom, route it from raw Prometheus metrics instead.

For regulatory compliance, Meridian Trace is fully HIPAA and FedRAMP certified out of the box.
