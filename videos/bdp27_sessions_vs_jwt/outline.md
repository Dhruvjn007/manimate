# 27 - Sessions vs JWT

Vertical Reel, ~2.4 min. Running example: logging into a food app; staying logged in across requests.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | HTTP forgets you (video 5): every request must prove who you are without resending the password | 12 s |
| 2 | Session | Login -> server stores session row (id -> user 42) in Redis -> cookie session=ab12; each request looks it up | 22 s |
| 3 | JWT | Login -> server signs a token {sub: 42, exp}; client sends Bearer token; server verifies signature, no lookup | 22 s |
| 4 | Anatomy | header.payload.signature coloured; payload is only base64, readable by anyone | 14 s |
| 5 | Code | jwt.sign / jwt.verify in Node | 20 s |
| 6 | Failure | Logout/ban: session -> delete row, instant. JWT -> valid until exp; needs short expiry + refresh tokens or a denylist | 20 s |
| 7 | WhenNot | Typical web app: sessions are simpler. JWT for many services / mobile / third parties. Never put secrets in the payload | 12 s |
| 8 | Recap | Next: OAuth 2.0 | 10 s |
