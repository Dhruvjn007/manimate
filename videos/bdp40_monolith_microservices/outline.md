# 40 - Monolith vs microservices

Vertical Reel, ~2.4 min. Running example: a food delivery app growing from 5 to 300 engineers.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | 300 engineers, one codebase: a menu typo fix waits for a 2-hour deploy; one bug in payments crashes everything | 16 s |
| 2 | Monolith | One deployable box with modules (users, menu, orders, payments) sharing one DB; function calls | 18 s |
| 3 | Pros | Monolith pros: simple deploy, easy debugging, fast local calls, one transaction | 14 s |
| 4 | Micro | Split into services, each with its own DB and team, talking over the network (HTTP/gRPC/queues) | 22 s |
| 5 | MicroPros | Deploy independently, scale the hot service only, isolate failures, pick tech per service | 14 s |
| 6 | Cost | Network calls fail and add latency; data spread out (no joins, no single transaction); tracing, ops, versioning | 22 s |
| 7 | WhenNot | Start as a modular monolith; extract services when team size or scaling needs force it. "Distributed monolith" trap | 14 s |
| 8 | Recap | Next: API gateway and service discovery | 10 s |
