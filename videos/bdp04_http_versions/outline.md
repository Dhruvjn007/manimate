# 04 - HTTP/1.1 vs HTTP/2 vs HTTP/3

Vertical Reel, ~2.3 min. Running example: Flipkart's home page needing ~80 files on a phone.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Page skeleton with 80 tiles to fill; tiles trickle in slowly | 12 s |
| 2 | HTTP1 | One lane: request, wait, response, next. Then 6 parallel lanes, files still queued behind each other | 24 s |
| 3 | HTTP2 | One pipe, coloured frames from many streams interleaved; tiles fill fast. Header compression chip | 22 s |
| 4 | TCPBlock | One packet lost on the pipe: every stream behind it freezes (TCP keeps order) | 18 s |
| 5 | HTTP3 | QUIC over UDP: separate lanes in one connection, the lost packet stalls only its own lane; 1-RTT handshake; Wi-Fi -> 4G switch keeps the connection | 26 s |
| 6 | WhenNot | Firewalls blocking UDP -> fallback to HTTP/2; inside a data centre HTTP/2 is fine; it's a CDN/LB setting, not app code | 16 s |
| 7 | Recap | 1.1 one at a time, 2 multiplex, 3 no TCP blocking. Next: stateless vs stateful | 10 s |
