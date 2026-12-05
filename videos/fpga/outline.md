# FPGAs: hardware you can rewrite — outline

Target: ~5 min. One idea per scene. Angle for a system design channel: the FPGA
as the piece you drop into a system when software on a CPU is too slow, and a
custom chip is too rigid.

| # | Scene | Beat | ~Time | On screen |
|---|-------|------|-------|-----------|
| 1 | `Problem` | Problem | 25 s | A network link fires a dense stream of dots into a `Server` labelled "CPU". Its `Queue` fills, light goes yellow, then red; late dots go red. Label: "10 million packets/s". Then: "Every microsecond counts" (trading, firewalls) |
| 2 | `Analogy` | Analogy | 30 s | Three kitchen icons appear one at a time: **one chef** reading a recipe step by step (CPU: any dish, one step at a time), **a factory line** for one dish only (ASIC: blazing fast, rebuilt = millions + years), and **a LEGO line** you can rebuild overnight (FPGA). Each gets a 2-word label |
| 3 | `Fabric` | Mechanism 1: what's inside | 30 s | The chip is built one element at a time: an outline, then a grid of small logic blocks, then switch boxes between them, then I/O pins around the edge. Labels: "Logic blocks", "Programmable wires", "I/O" |
| 4 | `LUT` | Mechanism 2: the lookup table | 35 s | Zoom into one block: a 2-input LUT = a 4-row truth table feeding a selector. Bits 0,0,0,1 load in → inputs light up → acts as AND. Bits reload to 0,1,1,0 → same box is now XOR. Label: "Any logic = a lookup" |
| 5 | `Bitstream` | Mechanism 3: how it gets programmed | 30 s | Pipeline of `Step`s: "Verilog" (`CodeSnippet` of one line) → "Synthesis" → "Place & route" → "Bitstream". A dot travels into the chip grid; blocks turn on and wires connect in a pattern. Label: "Rewire in seconds" |
| 6 | `Parallel` | Mechanism 4: why it's fast | 35 s | Split screen. Left: CPU does steps parse → check → hash → send one at a time, one packet in flight. Right: same 4 steps as a hardware pipeline; on every clock tick all 4 stages are busy with different packets. A counter shows right side finishing ~4x more. Label: "Every stage, every tick" |
| 7 | `InTheSystem` | Real system | 30 s | Diagram built up: Internet → **FPGA SmartNIC** → `Server` (CPU) → `Database`. Dots hit the FPGA; bad ones are dropped (red), good ones pass, encrypted/compressed. CPU light goes from red to green. Labels: "Offload the hot path". Mention Microsoft Catapult / trading firms in narration |
| 8 | `TimingFailure` | Failure case | 35 s | A signal dot travels a long wire across the chip between two registers. A clock tick pulses before it arrives → red "Timing violation". Fix #1: insert a register halfway (two short hops, green). Fix #2 mentioned: slow the clock. Then a progress bar "Compiling... 3 hours" to show the slow build loop |
| 9 | `Tradeoffs` | Trade-offs + when NOT | 40 s | `ToolCard`s revealed one by one: CPU, GPU, FPGA, ASIC with pros/cons. Then three red "Don't" lines: logic changes every week, no hardware engineers, big floating-point math (GPU wins) |
| 10 | `Recap` | Recap | 15 s | Three short lines: "Hardware you can rewrite", "Parallel + predictable", "Slow to build, hard to hire" |

Notes
- New reusable component: `Chip(rows, cols)` — a grid of logic blocks with
  `.block(r, c)` and `.wire(a, b)`; goes into `common/components.py`.
- LUT, kitchen icons and the clock-tick pulse are video-only helpers in `scenes.py`.
- Narration uses `"speak"` for acronyms: "F P G A", "A S I C", "L U T".
