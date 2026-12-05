# 12 - How a web server handles many requests: threads vs event loop

Vertical Reel, ~2.3 min. Analogy: waiters in a busy restaurant at Saturday dinner.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | One server, 3 requests; it handles #1, waits 200 ms on the DB doing nothing; #2 and #3 queue | 16 s |
| 2 | Waiting | Most of a request's time is waiting (DB, APIs, disk): a timeline bar mostly yellow "waiting" | 14 s |
| 3 | Threads | One waiter per table: thread per request, each blocks on the DB. Simple code. Memory per thread meter rises with 10k connections | 24 s |
| 4 | EventLoop | One waiter who never waits: loop circle, hands work to the kitchen (OS), picks up callbacks when ready | 26 s |
| 5 | Failure | Event loop: one CPU-heavy task (image resize) freezes everyone. Threads: pool exhausted when DB is slow | 20 s |
| 6 | WhenNot | Many slow I/O connections -> event loop; heavy CPU -> threads/processes; modern runtimes blend both (Go, Java virtual threads) | 14 s |
| 7 | Recap | Next: Node.js event loop visualized | 10 s |
