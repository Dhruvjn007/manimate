# Scaling a system from 1 to 1 million users — outline

Target: ~6 min (channel default 3–6). 12 scenes, one idea each. Narration: local Kokoro.

Anchor diagram: an architecture that **grows left to right across the video**.
A user-count badge in the top corner ticks up each scene (1 → 100 → 1K → 10K → 100K → 1M).
Each stage follows the same rhythm: traffic grows → something goes red (the pain) → add one
component → it goes green. Requests are dots; served = green, failed/slow = red.

| # | Scene | Beat | ~Time | On screen |
|---|-------|------|-------|-----------|
| 1 | `Problem` | Problem | 25 s | One laptop-sized server runs everything (app + DB). Badge "1 user" spins up to "10K" → dots pile up, server goes red, requests time out. Label: "Works on day one, dies on launch day" |
| 2 | `FoodStall` | Analogy | 25 s | A one-person food stall: one cook takes orders, cooks, and stores ingredients. Line grows → cook overwhelmed. Fix hints: more cooks, a pantry, prepped food. Morphs into Client → Server |
| 3 | `SplitDB` | Stage 1 (≈100 users) | 25 s | Server splits into Server + Database. Each can be sized on its own. Label: "Separate app and data" |
| 4 | `Vertical` | Stage 2: scale up + its limit | 30 s | Server grows bigger (more CPU/RAM chips). Works for a while, then hits a ceiling bar; cost tag balloons; one box = single point of failure (it goes red, everything goes red). Label: "Bigger box has a ceiling" |
| 5 | `LoadBalancer` | Stage 3 (≈10K): scale out | 35 s | Load balancer appears in front; three servers behind it. Dots round-robin across them. One server dies → LB routes around it, users unaffected (green). Label: "Add servers, not size" |
| 6 | `Stateless` | Failure case: sessions | 30 s | User logs in on server A, next request lands on server B → "who are you?" (red). Fix: move sessions to a shared store (Redis); any server can serve anyone. Label: "Keep servers stateless" |
| 7 | `Replicas` | Stage 4: database bottleneck | 35 s | Now the single DB goes red. Add a primary (writes) + two read replicas (reads); write dots go to primary, read dots spread to replicas. Small note: replicas lag slightly. Label: "Most traffic is reads" |
| 8 | `CacheCDN` | Stage 5 (≈100K) | 40 s | Cache beside the servers: hits flash green and skip the DB. Then a CDN at the edge near users serves images/video from nearby; static dots never reach our servers. Label: "Don't redo work" |
| 9 | `Queue` | Stage 6: async work | 30 s | Upload triggers slow work (thumbnails, emails). Server pushes jobs into a queue, workers drain it; user gets a fast reply. Spike: queue fills, nothing crashes. Label: "Do slow work later" |
| 10 | `Sharding` | Stage 7 (≈1M): split the data | 35 s | Primary DB overflows with writes. Split users A–H / I–P / Q–Z into three shards; each write goes to its shard. Trade-off flashes: cross-shard queries and rebalancing are hard (red). Label: "Shard only when forced" |
| 11 | `Tradeoffs` | Trade-offs | 25 s | Full diagram dims; each added box gets a small cost tag: more moving parts, stale data (cache/replicas), harder debugging, higher bills. Label: "Every box is a cost" |
| 12 | `WhenNotRecap` | When NOT + recap | 35 s | When NOT: don't build the 1M-user architecture for 100 users; measure first, fix the bottleneck that is actually red. Recap: the badge rewinds 1 → 1M while each stage lights up in order: split DB → load balance → stateless → replicas → cache + CDN → queue → shard |

## Notes
- Reuses shared components: Client, Server (`set_status`), Database, Cache (`flash`), Queue, Request dots, `send`, label/title.
- New shared components (reusable): `LoadBalancer(name)` (a splitter box) and `UserCounter` (corner badge with animated count). Possibly `CDN` as a small globe/edge node. Food-stall icon stays video-only in `scenes.py`.
- User counts per stage are rough rules of thumb, not hard thresholds; narration says so.
- Total ≈ 6 min incl. scene fades.
