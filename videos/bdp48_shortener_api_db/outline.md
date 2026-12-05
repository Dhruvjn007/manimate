# 48 - Build a URL shortener (1/3): API and database

Vertical Reel, ~2.5 min. Capstone part 1: sho.rt turns long links into 7-character codes.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Long Flipkart link -> sho.rt/aZ3k9x2; we'll build it using everything from this series | 14 s |
| 2 | API | Two endpoints: POST /urls (create) -> 201 {short}; GET /:code -> 302 redirect. Reads >> writes (100:1) | 20 s |
| 3 | Schema | urls table: id BIGSERIAL, code UNIQUE, long_url, created_at; index on code (video 18) | 20 s |
| 4 | Codes | Base62 of the id: 125 -> "21"; 7 chars = 3.5 trillion codes; predictable -> optionally shuffle/random + collision check | 24 s |
| 5 | Create | POST handler: validate URL (http/https only), insert, encode id, return 201 | 20 s |
| 6 | Redirect | GET handler: find by code, 404 or 302; why 302 not 301 (count clicks, change target) | 20 s |
| 7 | Recap | Next: caching and rate limiting | 10 s |
