# Design a rate limiter — outline

Target: ~6 min (channel default 3–6). 12 scenes, one idea each. Narration: local Kokoro.

Anchor diagram: **Clients → Rate limiter → API servers**, with a **Redis** counter store
added later under the limiter. Requests are dots; allowed = green, rejected (429) = red.

| # | Scene | Beat | ~Time | On screen |
|---|-------|------|-------|-----------|
| 1 | `Problem` | Problem | 25 s | Many clients → one API server. One client (a buggy script / scraper) floods it: queue fills, server goes red, everyone else's requests fail too. Label: "One client, everyone suffers" |
| 2 | `Bouncer` | Analogy | 20 s | A club door with a bouncer: lets people in at a steady pace, turns extras away ("come back later"). Morphs into Clients → Limiter → Servers |
| 3 | `Requirements` | What we need | 25 s | Four short chips appear: "Limit per user / IP / key", "Fast: < 1 ms per check", "Works across many servers", "Tell clients when to retry". |
| 4 | `TokenBucket` | Algorithm 1 | 40 s | A bucket with token dots refilling at a steady rate (e.g. 5/s, capacity 10). Each request takes a token → green. Burst of 12: first 10 pass, last 2 red. Bucket refills. Label: "Allows bursts, smooth average" |
| 5 | `LeakyBucket` | Algorithm 2 | 30 s | Requests drop into a funnel (Queue component) and leak out at a fixed rate; when the queue is full, new ones go red. Label: "Perfectly smooth output, bursts wait or drop" |
| 6 | `FixedWindow` | Algorithm 3 + its flaw | 40 s | Timeline split into 1-minute windows with a counter (limit 5). Count resets each minute. Failure: 5 requests at 0:59 + 5 at 1:00 → 10 in two seconds, all allowed (red highlight on the boundary). Label: "Burst at the edge" |
| 7 | `SlidingWindow` | Algorithm 4 & 5 | 45 s | Sliding log: keep a timestamp per request, count those in the last 60 s; exact but memory-heavy. Sliding counter: previous window count × overlap % + current count; tiny memory, close enough. Small formula on screen: `prev × 0.7 + curr` |
| 8 | `Compare` | Trade-offs | 25 s | Table/cards of the 5 algorithms: memory, burst handling, accuracy. Token bucket + sliding counter highlighted as common defaults |
| 9 | `WhereToPut` | Placement | 25 s | Options: inside each server (per-server counts, wrong totals), in an API gateway / middleware in front (one place, the usual answer), on the client (can't be trusted, red) |
| 10 | `Distributed` | Scaling + failure | 50 s | Three limiter instances each with their own counter → user gets 3× the limit (red). Fix: shared Redis counter. Race condition: two instances read 4, both write 5 → one request too many. Fix: atomic `INCR` (or a Lua script). Snippet: `count = r.incr(key); r.expire(key, 60)` |
| 11 | `Responses` | Client experience + failure case | 35 s | Rejected request gets **429 Too Many Requests** with headers `Retry-After: 12`, `X-RateLimit-Remaining: 0`. Redis goes down: choose fail-open (allow all, stay up, red risk) vs fail-closed (block all, safe, outage). Most APIs fail open with a local fallback limit |
| 12 | `WhenNotRecap` | When NOT + recap | 35 s | When NOT: internal trusted service calls with their own backpressure; a single tiny app where a load balancer + autoscaling already suffices; don't use it as your only DDoS defense (that belongs at the network/CDN edge). Recap: the anchor diagram lights up — pick an algorithm, put it at the gateway, share state in Redis atomically, return 429 + Retry-After |

## Notes
- Reuses shared components: Client, Server, Queue, Database (as Redis), Cache-style counters, Request dots, Step, CodeSnippet, ToolCard.
- New shared component (reusable): `Bucket(capacity)` – a container holding token dots with `.take()` / `.refill()` animations.
- One tiny code snippet (Redis INCR + EXPIRE). Numbers like 5/s, capacity 10 are illustrative.
