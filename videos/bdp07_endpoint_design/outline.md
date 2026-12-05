# 07 - Designing good endpoints: naming, versioning, pagination

Vertical Reel, ~2.4 min. Running example: a Myntra-style products API.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | GET /products returns 2 million items; server memory bar goes red, app freezes | 12 s |
| 2 | Naming | Bad -> good pairs: /getProducts -> /products, /Product_List -> /products, filters as query params | 22 s |
| 3 | Versioning | Old app (v1) and new app (v2) phones; renaming a field breaks the old one; /v1 and /v2 side by side | 22 s |
| 4 | Offset | ?page=3&limit=20 -> OFFSET 40; deep pages slow (DB skips rows); new item inserted -> duplicate on next page | 24 s |
| 5 | Cursor | ?after=p_981&limit=20; response JSON with next_cursor; SQL WHERE id > ... ORDER BY id LIMIT 20 | 24 s |
| 6 | WhenNot | Cursor can't jump to page 50: offset fine for small admin tables; additive changes don't need a new version | 14 s |
| 7 | Recap | Plural nouns + query filters, version for breaking changes, cursor pagination. Next: GraphQL vs REST | 10 s |
