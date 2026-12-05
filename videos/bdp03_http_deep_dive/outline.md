# 03 - HTTP deep dive: methods, status codes, headers

Vertical Reel, ~2.3 min. Running example: a Flipkart-style shopping cart API.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | `GET /cart/delete?id=7` link; a crawler "clicks" every link and carts empty out | 14 s |
| 2 | Anatomy | Raw request built line by line: request line, headers, blank line, JSON body; brackets name each part | 22 s |
| 3 | Methods | Table GET/POST/PUT/PATCH/DELETE with meaning; GET marked "safe: never changes data" | 22 s |
| 4 | Status | Five families as stacked chips 1xx-5xx; example codes pop next to each; 4xx = you, 5xx = us | 24 s |
| 5 | Headers | Raw response panel; Content-Type, Cache-Control, Set-Cookie highlighted in turn | 18 s |
| 6 | Failure | `200 OK {"error": "out of stock"}`: dashboard stays green while users fail | 16 s |
| 7 | When NOT | Don't invent codes, don't agonise over 4xx nuances; pick the obvious one | 12 s |
| 8 | Recap | Method says what, status says how it went, headers carry the details. Next: HTTP versions | 10 s |
