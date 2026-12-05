# 34 - Cache invalidation strategies

Vertical Reel, ~2.4 min. Running example: a product price change during a sale.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | "Two hard things in computer science"; price updated in DB, users still see the old one | 14 s |
| 2 | TTL | Expire after N seconds: simple; staleness bounded by TTL; short vs long TTL slider | 18 s |
| 3 | Delete | Write to DB, then delete the cache key; next read refills | 18 s |
| 4 | Race | Delete-then-read race: a slow reader puts the old value back after the delete; fix: delete again after a delay / versioned keys | 22 s |
| 5 | WriteThrough | Write-through (write cache + DB together) vs write-behind (cache now, DB later; risk of loss) | 20 s |
| 6 | Events | Many caches: publish "price_changed" event (Kafka/Redis pub-sub) so every service drops its copy; CDN purge API | 18 s |
| 7 | WhenNot | Pick by tolerance: seconds of staleness OK -> TTL; money/stock -> delete on write + short TTL as safety net | 12 s |
| 8 | Recap | Next: load balancing algorithms | 10 s |
