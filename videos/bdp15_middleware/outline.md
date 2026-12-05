# 15 - Middleware: the request pipeline pattern

Vertical Reel, ~2.2 min. Running example: an orders API in Express. Analogy: airport checks before the gate.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | 40 route handlers, each copy-pasting the same auth/logging lines; one forgets -> data leak | 14 s |
| 2 | Airport | Check-in -> security -> boarding pass -> gate: each check can stop you or pass you on | 14 s |
| 3 | Pipeline | Request flows through logger -> CORS -> auth -> rate limit -> handler, response flows back out | 22 s |
| 4 | Code | app.use chain + requireAuth(req, res, next) function; next() passes on, res.status(401) stops | 26 s |
| 5 | Failure | Order matters (auth after the route = unprotected); forgetting next() hangs the request | 20 s |
| 6 | WhenNot | Business rules belong in handlers/services; heavy middleware runs on every request | 12 s |
| 7 | Recap | Next: MVC and layered architecture | 10 s |
