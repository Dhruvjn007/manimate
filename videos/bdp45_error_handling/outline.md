# 45 - Error handling and graceful failures

Vertical Reel, ~2.4 min. Running example: a checkout API.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Unhandled exception: user sees a stack trace with file paths and SQL; or the process crashes | 14 s |
| 2 | Kinds | Expected errors (validation, not found, out of stock) vs unexpected (bug, DB down) | 18 s |
| 3 | Global | Global error handler middleware: AppError -> its status + safe message; else log + 500 "something went wrong" | 26 s |
| 4 | Shape | Consistent error JSON: code, message, request_id | 14 s |
| 5 | Graceful | Dependency down: timeout, retry with backoff, fallback (cached recommendations), circuit breaker | 22 s |
| 6 | Failure | Swallowing errors (empty catch), leaking internals, retrying non-idempotent writes | 16 s |
| 7 | Recap | Next: testing backend code | 10 s |
