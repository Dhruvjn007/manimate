# 32 - Rate limiting with token bucket and sliding window

Vertical Reel, ~2.4 min. Running example: an OTP-by-SMS endpoint.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Bot hammers /send-otp 10,000 times; SMS bill counter climbs to Rs 2 lakh | 14 s |
| 2 | Basics | Limit per key (user / phone / IP): "5 per 10 min"; over -> 429 + Retry-After | 16 s |
| 3 | Fixed | Fixed window counter per minute; boundary burst: 10 at 0:59 + 10 at 1:00 = 20 in 2 s | 20 s |
| 4 | Sliding | Sliding window: look back 60 s from now; boundary burst blocked | 18 s |
| 5 | Bucket | Token bucket (capacity 10, refill 1/s): requests take tokens; bursts up to 10, steady rate after | 22 s |
| 6 | Code | Redis INCR + EXPIRE fixed-window limiter, 429 with Retry-After | 20 s |
| 7 | Failure | In-memory counters on 5 servers = 5x the limit -> shared Redis; IP-only limits block a whole college behind one NAT | 16 s |
| 8 | Recap | Part 5 done. Next: caching layers | 10 s |
