# 06 - What is REST, and what actually makes an API RESTful

Vertical Reel, ~2.3 min. Running example: a Zomato-style restaurants API. Code: Express routes.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Messy endpoint list (/getRestaurants, /createNewRestaurant, /deleteRestaurantById...) | 14 s |
| 2 | Idea | Resources are nouns (URLs), methods are verbs; /restaurants and /restaurants/42 | 18 s |
| 3 | Table | 5 rows: method + path -> meaning | 18 s |
| 4 | Code | Express app.js with the five routes, lines revealed in pairs; FastAPI chip | 24 s |
| 5 | Rules | What makes it RESTful: stateless, real status codes, JSON representations, cacheable GETs, nesting | 20 s |
| 6 | Failure | POST /api {"action": "delete"}: caches, retries and tools all break | 16 s |
| 7 | WhenNot | Non-CRUD actions: POST /orders/42/refund is fine; complex reads -> GraphQL next | 14 s |
| 8 | Recap | Nouns in URLs, verbs in methods, real status codes. Next: designing good endpoints | 10 s |
