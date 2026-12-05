# 05 - Stateless vs stateful, and why HTTP is stateless

Vertical Reel, ~2.2 min. Running example: a BookMyShow-style seat cart behind a load balancer.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | User picks 2 seats (server A remembers); next request lands on server B: "cart empty" | 14 s |
| 2 | Analogy | Chai stall: regular who remembers you vs a counter where you show your token every time | 14 s |
| 3 | Stateless | HTTP request carries everything; server answers and forgets (memory box wipes) | 18 s |
| 4 | Why | Any server can answer, crashes lose nothing, add servers freely: three chips + LB fan | 16 s |
| 5 | MoveState | Cookie/token on the request + shared Redis/DB behind all servers; B now finds the seats | 20 s |
| 6 | Sticky | Sticky sessions as the shortcut; server A dies and its users lose everything; uneven load | 18 s |
| 7 | WhenNot | Stateful by nature: WebSockets, game servers, the database itself. Keep that state explicit | 14 s |
| 8 | Recap | Server forgets, request carries identity, state lives in a shared store. Next: REST | 10 s |
