# 23 - ORMs: what they hide from you

Vertical Reel, ~2.2 min. Running example: counting a user's paid orders.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | len(user.orders) looks cheap; under the hood 10,000 rows travel to the app to be counted; memory meter red | 16 s |
| 2 | Map | Class Order <-> ORM <-> SQL <-> orders table; what it gives you: classes, generated SQL, change tracking | 18 s |
| 3 | Same | Prisma findMany vs the SQL it generates, side by side | 22 s |
| 4 | Hidden | Four hidden costs: SELECT *, lazy loads (N+1), work done in app memory, implicit transactions | 20 s |
| 5 | Fix | len(user.orders) vs .count() -> SELECT count(*); turn on SQL logging (echo=True) | 18 s |
| 6 | WhenNot | Raw SQL for reports, bulk updates, tricky queries; ORM for everyday CRUD | 12 s |
| 7 | Recap | Next: connection pooling | 10 s |
