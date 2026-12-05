# 14 - Sync vs async, blocking vs non-blocking I/O (Python asyncio)

Vertical Reel, ~2.3 min. Running example: a price-comparison endpoint calling Amazon, Flipkart and Myntra APIs (1 s each).

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Endpoint calls 3 store APIs one after another: 3 s total, user stares at a spinner | 14 s |
| 2 | Terms | Blocking = the thread stops until the answer comes. Non-blocking = start it, get control back. Chai analogy: stand at the stove vs set a timer | 18 s |
| 3 | SyncCode | requests.get x3 code; timeline: three bars end to end = 3 s | 18 s |
| 4 | AsyncCode | async def + await asyncio.gather code; timeline: three bars overlapping = 1 s | 26 s |
| 5 | Failure | One blocking call (time.sleep / requests.get) inside async code freezes the event loop; async all the way down | 20 s |
| 6 | WhenNot | Async helps I/O waits, not CPU; one quick DB call doesn't need it; it adds complexity | 14 s |
| 7 | Recap | Next: middleware | 10 s |
