# 49 - Build a URL shortener (2/3): cache and rate limiting

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Influencer posts a link; 50k clicks/min on one code; DB CPU red | 14 s |
| 2 | Cache | Cache-aside on redirect: redis get url:code -> hit -> 302; miss -> DB -> set EX 86400 | 26 s |
| 3 | HitRate | Hot links stay in Redis; DB sees almost nothing; links rarely change so long TTL is safe; delete key on edit | 18 s |
| 4 | Abuse | Spam bot creates 1M links to phishing pages | 12 s |
| 5 | Limit | Rate limit POST /urls: 10 per minute per user via Redis INCR; 429 | 22 s |
| 6 | Safety | Check new URLs against a blocklist; clicks counted async through a queue, not in the redirect | 18 s |
| 7 | Recap | Next: deploy | 10 s |
