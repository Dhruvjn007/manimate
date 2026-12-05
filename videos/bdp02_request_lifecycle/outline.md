# 02 - Client-server and the request lifecycle

Vertical Reel, ~2 min narration. Running example: tapping **Place order** on Swiggy.
Video 01 got the request *to* the server; this one follows it *inside* the backend and back.
Anchor diagram: a vertical pipeline Phone -> Load balancer -> App server (handler) -> Database, with
the response climbing back up.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Phone, "Place order" button tapped, spinner for 2 s... then "Order placed". Big text: "What happened in those 2 s?" | 10 s |
| 2 | Roles | Client vs server: the client asks and shows, the server decides and stores. Two columns of 2-3 short chips each (phone/browser vs owns data, enforces rules). Never trust the client | 15 s |
| 3 | Request | The request as a parcel: `POST /orders`, a few headers, a JSON body (text_panel). Leaves the phone | 12 s |
| 4 | Arrival | Load balancer picks one of three servers (dot travels). Web server hands it to the app | 12 s |
| 5 | Handler | Inside the app server, Step boxes light up one by one: parse -> auth -> validate -> business logic -> DB write. The DB cylinder flashes | 22 s |
| 6 | Response | `201 Created` + JSON panel travels back up the pipeline; the phone shows "Order placed" | 12 s |
| 7 | Failure | The same pipeline breaks at different points: auth fails -> 401 returned early; DB slow -> phone spins, then times out. The client must handle every outcome | 18 s |
| 8 | Trade-off | A latency bar splits the 2 s by stage (network, app, DB); DB is usually the biggest slice. When NOT to do work in the request: slow tasks (email, invoice) go to a background job, linking to video 39 | 15 s |
| 9 | Recap | Chips: client asks, server decides, one request = one response, "Next: HTTP deep dive", "Follow for Part 3" | 8 s |

Total ≈ 135 s with fades.
