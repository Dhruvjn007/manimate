# 26 - Authentication vs authorization

Vertical Reel, ~2.2 min. Running example: a food app's orders API.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Logged-in user edits URL /orders/1001 -> /orders/1002 and sees a stranger's address and phone | 16 s |
| 2 | Office | Gate badge = who are you (authN); floor access = what can you do (authZ) | 16 s |
| 3 | Pipeline | Request -> authN step (fail: 401) -> authZ step (fail: 403) -> handler | 20 s |
| 4 | Code | Handler: 401 if no user, load order, 403 if order.userId != user.id | 22 s |
| 5 | Roles | RBAC table: customer / restaurant owner / admin -> permissions | 16 s |
| 6 | Failure | Hiding the button in the UI isn't authorization; anyone can call the API | 14 s |
| 7 | WhenNot | Don't build authN yourself (use a proven library / identity provider); keep authZ on the server | 12 s |
| 8 | Recap | Next: sessions vs JWT | 10 s |
