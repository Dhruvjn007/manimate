# 24 - Connection pooling

Vertical Reel, ~2.2 min. Running example: a sale-day traffic spike on an e-commerce API.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Spike: every request opens a fresh DB connection; DB hits max_connections -> "too many connections" errors | 16 s |
| 2 | Cost | Opening a connection: TCP + TLS + auth handshake (~30 ms), and a process + memory on the DB side | 16 s |
| 3 | Pool | A pool of 10 open connections (taxi stand analogy); requests borrow one, return it; extra requests queue | 24 s |
| 4 | Code | node-postgres Pool({ max: 10 }) + pool.query | 14 s |
| 5 | Sizing | 20 app instances x pool 10 = 200 > DB max 100 -> still fails; PgBouncer in the middle | 20 s |
| 6 | Failure | Connection leak: borrowed, never returned; pool empties, requests time out | 14 s |
| 7 | WhenNot | Serverless: each function has its own pool -> use a proxy (PgBouncer / RDS Proxy) | 10 s |
| 8 | Recap | Next: database migrations | 10 s |
