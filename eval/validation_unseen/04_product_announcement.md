# Introducing Dedicated EU Routing

Teams running EU-facing services need predictable data residency without re-architecting every webhook consumer. Dedicated EU routing pins webhook payloads and delivery logs inside Frankfurt datacenters (`eu-central-1`).

Account emails, billing totals, and control-plane audit logs still replicate to US infrastructure. Teams requiring strictly EU-resident control-plane metadata need a single-tenant deployment rather than shared region pinning.

Dedicated EU routing also supports automatic multi-region failover across US and EU zones and delivers a seamless migration path with zero downtime!
