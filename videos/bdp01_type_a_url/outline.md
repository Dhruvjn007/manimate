# 01 - What happens when you type a URL

Vertical Reel, ~2 min narration (~300 words). Running example: typing `zomato.com` on a phone at
dinner time. Anchor diagram: Phone (top) -> four stacked steps DNS / TCP / TLS / HTTP -> Zomato server.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | URL bar types `zomato.com`, Enter, page appears with a "0.3 s" timer. Big text: "4 hidden steps" | 12 s |
| 2 | Analogy | Sending a courier: find the address, call ahead, lock the box, hand over the letter. Four icons become the labels DNS, TCP, TLS, HTTP | 15 s |
| 3 | DNS | Phone asks resolver "zomato.com?", gets an IP tag back. Cache flashes green on the second visit | 18 s |
| 4 | TCP | Sequence diagram (Lifelines): SYN -> SYN-ACK -> ACK, one round trip counter ticks | 18 s |
| 5 | TLS | Server sends a certificate (padlock chip), keys are agreed, the line turns green: "encrypted" | 18 s |
| 6 | HTTP | `GET / HTTP/1.1` panel travels down, `200 OK` + HTML comes back, page renders | 15 s |
| 7 | Failure | Same anchor, each step fails in turn: DNS -> "site can't be reached", TCP -> "timed out", TLS -> "not secure", HTTP -> 404/500. Your error message tells you which step broke | 20 s |
| 8 | Trade-off | Round-trip meter: ~3 round trips before any data. Speed-ups as chips: DNS cache, keep-alive, TLS resumption, HTTP/3 merges TCP+TLS. When NOT to worry: on one page load it's milliseconds; it matters on mobile and at scale | 15 s |
| 9 | Recap | Recap chips DNS -> TCP -> TLS -> HTTP, "Next: the request lifecycle", "Follow for Part 2" | 8 s |

Total ≈ 140 s with fades.
