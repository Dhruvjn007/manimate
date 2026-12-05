# 10 - WebSockets vs polling vs SSE

Vertical Reel, ~2.4 min. Running example: live cricket score on Cricbuzz/Hotstar during an IPL final.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | 50 lakh fans want every ball instantly; HTTP only answers when asked | 12 s |
| 2 | Polling | Sequence: "any update?" every 2 s, mostly "no"; wasted requests counter; delay up to 2 s | 22 s |
| 3 | LongPoll | Server holds the request until a ball happens, replies, client re-asks | 16 s |
| 4 | SSE | One open HTTP response, server pushes events down; code: EventSource + text/event-stream lines | 24 s |
| 5 | WebSocket | Upgrade handshake, then a two-way pipe; code: new WebSocket, onmessage, send | 24 s |
| 6 | Failure | Persistent connections: 50 lakh open sockets, load balancer stickiness, reconnect storms when a server restarts | 18 s |
| 7 | WhenNot | Pick: updates every few minutes -> polling; server -> client only -> SSE; both ways (chat, games) -> WebSocket | 14 s |
| 8 | Recap | Next: idempotency | 10 s |
