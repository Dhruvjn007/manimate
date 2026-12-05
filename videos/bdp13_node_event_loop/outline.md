# 13 - Node.js event loop visualized

Vertical Reel, ~2.4 min. Built around the classic async ordering puzzle.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | 4-line puzzle (log 1, setTimeout 2, Promise.then 3, log 4). "What prints?" Most guess 1 2 3 4 | 16 s |
| 2 | Parts | Diagram built one box at a time: call stack, Node APIs (libuv), microtask queue, task queue, loop arrow | 22 s |
| 3 | Walk | Step through: 1 printed; timer handed to APIs, callback to task queue; then() to microtasks; 4 printed | 26 s |
| 4 | Drain | Stack empty -> microtasks drain first (3), then one task (2). Output 1 4 3 2 | 18 s |
| 5 | Failure | A 2 s sync loop: the 0 ms timer fires after 2 s; on a server, one big JSON.parse stalls every request | 20 s |
| 6 | WhenNot | Offload CPU to worker_threads or another service; keep handlers async | 12 s |
| 7 | Recap | Next: sync vs async, blocking vs non-blocking I/O | 10 s |
