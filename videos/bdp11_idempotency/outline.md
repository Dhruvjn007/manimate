# 11 - Idempotency and why retries break things

Vertical Reel, ~2.4 min. Running example: paying Rs 499 for a food order over a flaky network.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Pay Rs 499 -> server charges -> response lost -> timeout -> user taps again -> charged twice | 18 s |
| 2 | Idea | Lift button pressed 5 times = one trip. Idempotent methods: GET, PUT, DELETE yes; POST no | 18 s |
| 3 | Key | Client makes one UUID per payment, sends Idempotency-Key header; server table key -> result; retry returns saved result | 22 s |
| 4 | Code | Express handler: read key, look up, return saved, else charge and save | 24 s |
| 5 | Race | Two retries arrive together, both miss the lookup -> double charge; fix: insert key first with a unique constraint | 20 s |
| 6 | WhenNot | Reads are already safe; keys expire (24 h); a new payment needs a new key | 12 s |
| 7 | Recap | Next: how a server handles many requests | 10 s |
