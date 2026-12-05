# 30 - CORS explained properly

Vertical Reel, ~2.4 min. Running example: frontend at app.shop.in calling API at api.shop.in.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Works in Postman, fails in browser: red console "blocked by CORS policy" | 14 s |
| 2 | Origin | Origin = scheme + host + port; app.shop.in vs api.shop.in are different origins | 16 s |
| 3 | SOP | Same-origin policy: an evil site could read your bank API with your cookies; the browser blocks reading cross-origin responses | 20 s |
| 4 | Headers | Request carries Origin; server replies Access-Control-Allow-Origin: https://app.shop.in -> browser lets JS read it | 20 s |
| 5 | Preflight | Non-simple request (PUT, JSON, Authorization): browser sends OPTIONS first; server answers allowed methods/headers; then the real request | 24 s |
| 6 | Failure | Allow-Origin: * with credentials is rejected; reflecting any Origin is a hole; CORS isn't server-side security (curl ignores it) | 18 s |
| 7 | Recap | Next: SQL injection, XSS, CSRF | 10 s |
