# 22 - The N+1 query problem

Vertical Reel, ~2.2 min. Running example: listing 50 restaurants with their top dish, using an ORM.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Page fast on a laptop with 5 rows; 3 s in prod with 50 rows; query counter shows 51 | 16 s |
| 2 | Code | Innocent ORM loop (SQLAlchemy): for r in restaurants: r.dishes -> lazy loading | 20 s |
| 3 | Queries | App -> DB arrow: 1 query, then 50 small ones stream down; round-trip cost adds up | 20 s |
| 4 | Fix | Eager loading: selectinload / joinedload -> 2 queries total; counter 51 -> 2 | 22 s |
| 5 | Detect | Log SQL in dev; query count per request; tools flag N+1 | 14 s |
| 6 | WhenNot | Eager-loading everything over-fetches; load what the page shows | 12 s |
| 7 | Recap | Next: what ORMs hide from you | 10 s |
