# 21 - Normalization vs denormalization

Vertical Reel, ~2.2 min. Running example: orders table that repeats the restaurant's name and address.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Restaurant moves; its address is copied in 10,000 order rows; half get updated -> conflicting addresses | 16 s |
| 2 | Normalize | Split into restaurants + orders with restaurant_id; each fact stored once | 22 s |
| 3 | Rules | Normal forms in plain words: one value per cell, every column depends on the key | 16 s |
| 4 | Cost | Restaurant page needs 4 JOINs across big tables -> slow at scale | 16 s |
| 5 | Denorm | Copy order_count / rating onto restaurants; one read; update copies on write | 20 s |
| 6 | Failure | The copy drifts: rating 4.5 in one place, 4.1 in another; needs a job/trigger to sync | 14 s |
| 7 | WhenNot | Normalize by default; denormalize measured hot reads; writes become harder | 12 s |
| 8 | Recap | Next: the N+1 query problem | 10 s |
