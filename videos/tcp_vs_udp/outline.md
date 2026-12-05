# TCP vs UDP in 2.5 minutes — outline

Target: ~2.5 min total. One idea per scene.

| # | Scene | Beat | ~Time | On screen |
|---|-------|------|-------|-----------|
| 1 | `Problem` | Problem | 12 s | Server sends a file to a phone as 5 numbered dots. One turns red and vanishes, the rest arrive shuffled (3, 1, 5, 2). Label: "Packets get lost" |
| 2 | `Analogy` | Analogy | 10 s | Two short labels: "Tracked letter" (signed for, resent if lost) vs "Postcard" (drop it in the box, hope). Then they slide to the left/right of the screen as the "TCP" / "UDP" headers |
| 3 | `Handshake` | TCP mechanism 1 | 14 s | Phone and server. Three dots bounce back and forth: SYN →, ← SYN-ACK, ACK →. The link turns green. Label: "Connection open" |
| 4 | `Reliable` | TCP mechanism 2 | 22 s | Packets 1–5 sent, small green ACK dots return. Packet 3 goes red and is lost; the server's light turns yellow (waiting), then resends 3. The phone's receive queue fills its slots in order 1-2-3-4-5 |
| 5 | `FireAndForget` | UDP mechanism | 14 s | No handshake. A steady stream of dots leaves the server. One goes red mid-way; nobody reacts, the stream keeps flowing. Label: "No handshake. No retries." |
| 6 | `VideoCall` | Failure case / trade-off | 22 s | Split screen, same lost packet on both sides. TCP side: the queue jams yellow behind the missing packet, the call freezes. UDP side: one slot stays empty (a tiny glitch), the rest keep playing |
| 7 | `WhenToUse` | Trade-offs + when NOT | 18 s | Two columns appear item by item. TCP: web pages, files, payments. UDP: calls, games, live video. Then two red "not" lines: UDP when every byte matters, TCP when late data is useless |
| 8 | `Recap` | Recap | 8 s | "TCP: reliable, ordered, slower" / "UDP: fast, fire-and-forget" |

Notes
- Request dots get a small number on them for this video (packet numbers). I'll add an optional `number` to the shared `Request` instead of inventing a new shape.
- ACKs = small green dots going back; lost packets = red dot that fades mid-arrow (both reusable later).
