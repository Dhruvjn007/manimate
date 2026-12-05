# 09 - gRPC and Protocol Buffers

Vertical Reel, ~2.3 min. Running example: Zomato's order service calling the payment service thousands of times a second.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Order svc -> Payment svc, JSON over HTTP; CPU meter high from parsing; a typo'd field name ships to prod | 16 s |
| 2 | Proto | .proto file: message + service, revealed line by line; field numbers marked | 24 s |
| 3 | Codegen | protoc arrow -> generated Go and Python stubs; calling a remote function like a local one | 18 s |
| 4 | Binary | Same payment as JSON text (~60 bytes) vs protobuf bytes (~15 bytes); sizes bar | 18 s |
| 5 | Streams | HTTP/2 underneath: unary, server streaming (live order tracking), bidirectional | 16 s |
| 6 | WhenNot | Browsers can't call gRPC directly; payloads aren't human-readable; public APIs stay REST. Great between internal services | 16 s |
| 7 | Recap | Contract first, binary + HTTP/2, best inside your backend. Next: real-time with WebSockets/SSE | 10 s |
