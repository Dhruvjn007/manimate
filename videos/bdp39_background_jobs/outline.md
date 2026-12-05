# 39 - Background jobs and workers (Celery / BullMQ)

Vertical Reel, ~2.4 min. Running example: a seller uploads 200 product photos that need resizing.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | API resizes 200 photos inside the request: 40 s spinner, then a timeout | 14 s |
| 2 | Idea | API saves the upload, enqueues a job, replies 202 "processing" in 50 ms; worker pool chews through jobs | 22 s |
| 3 | Code | Celery task with retries + resize.delay(photo_id); BullMQ chip as the Node equivalent | 24 s |
| 4 | Lifecycle | Job states: queued -> running -> done / failed -> retry with backoff; client polls status or gets notified | 20 s |
| 5 | Schedule | Scheduled jobs: nightly sales report, expire carts every 10 min (cron-style beat) | 14 s |
| 6 | Failure | Job retried after a timeout runs twice -> idempotent; queue length growing -> monitor and add workers | 18 s |
| 7 | WhenNot | Quick tasks or when the user needs the result in this response: just do it inline | 10 s |
| 8 | Recap | Part 6 done. Next: monolith vs microservices | 10 s |
