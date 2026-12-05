# 33 - Caching layers: browser, CDN, Redis, DB

Vertical Reel, ~2.4 min. Running example: a product page on a sale day.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Same product page requested 1 lakh times a minute; DB recomputes it every time; DB CPU red | 14 s |
| 2 | Layers | Stack built top-down: browser cache -> CDN -> app cache (Redis) -> DB buffer cache; each catches some traffic | 26 s |
| 3 | Headers | Browser/CDN controlled by Cache-Control: max-age=60, public; ETag + 304 | 18 s |
| 4 | Aside | Cache-aside with Redis: get -> miss -> DB -> set with TTL -> return | 24 s |
| 5 | HitRate | Hit rate meter: 95% hits = DB sees 1 in 20 requests | 12 s |
| 6 | Failure | Stale data (price changed, cache still old); cache stampede when a hot key expires | 18 s |
| 7 | WhenNot | Don't cache per-user private data in shared layers; don't cache what's cheap or changes every second | 12 s |
| 8 | Recap | Next: cache invalidation strategies | 10 s |
