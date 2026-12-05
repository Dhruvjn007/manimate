# 41 - API gateway and service discovery

Vertical Reel, ~2.4 min. Running example: a mobile app talking to 6 microservices.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | App knows 6 service URLs; each service re-implements auth and rate limits; moving a service breaks old apps | 16 s |
| 2 | Gateway | One front door: api.app.in -> gateway routes /orders -> orders svc, /menu -> menu svc | 20 s |
| 3 | Jobs | Gateway does cross-cutting work once: auth, rate limiting, TLS, logging; can merge responses (BFF) | 18 s |
| 4 | Discovery | Service instances come and go (autoscaling): hard-coded IPs go stale | 14 s |
| 5 | Registry | Instances register + heartbeat in a registry (Consul / k8s); callers look up "orders" -> healthy IPs | 22 s |
| 6 | Failure | Gateway is a single point of failure and a bottleneck: run several; keep business logic out of it | 16 s |
| 7 | WhenNot | A monolith or 2 services: a load balancer is enough; in Kubernetes, discovery comes built in (DNS) | 12 s |
| 8 | Recap | Next: Docker for backend devs | 10 s |
