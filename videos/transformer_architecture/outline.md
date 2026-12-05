# Transformer architecture: how attention replaced reading word by word (outline)

Target: about 5.5 min. 11 scenes, one idea each. Narration: local Kokoro (`am_michael`).

Running example sentence, used throughout:
**"The animal didn't cross the street because it was tired"**. The question
the model has to answer: what does "it" refer to?

Running anchor: a **transformer block diagram** built bottom-up, one box at a time
(Tokens → Embed + Position → Attention → Add & Norm → Feed-forward → Add & Norm),
stacked ×N. Deep-dive scenes zoom into one box. When a scene finishes, the box
lights up green on the map.

| # | Scene | Beat | ~Time | On screen |
|---|-------|------|-------|-----------|
| 1 | `Problem` | Problem | 30 s | The sentence as word chips. An RNN memory box slides left to right, one word per step, and its colour fades as it goes. By the time it reaches "it", the link back to "animal" is faint (red). Second beat: a GPU drawn as 8 lanes with only 1 lane busy (yellow), 7 idle. Labels: "One word at a time", "Early words fade" |
| 2 | `Analogy` | Analogy | 20 s | Left: a telephone game, where a message passes person to person and gets garbled (red). Right: everyone in one room, each person able to look at anyone directly (green lines). Morphs into the word chips with lines between all pairs |
| 3 | `Embeddings` | Mechanism 1 | 30 s | Words → token chips → `Vector` rows. All are processed at once, so order is lost. A small position vector is added to each one ("+ position"). The first map box appears: Embed + Position |
| 4 | `Attention` | Mechanism 2 (core) | 55 s | "it" sends out a **query**, and every word holds up a **key**. Score bars grow under each word. Softmax normalises them, and "animal" gets the tallest bar (green) while "street" stays small. The **values** are blended by those weights into a new vector for "it". Library analogy in one line: query = what you search for, key = the book title, value = the book's contents. Snippet: `softmax(Q @ K.T / sqrt(d)) @ V` |
| 5 | `AllAtOnce` | Mechanism 3 | 25 s | The same thing happens for every word at the same time, shown as an n×n attention grid that lights up all at once. The GPU lanes from scene 1 are now all busy (green). This is the payoff for the problem |
| 6 | `MultiHead` | Mechanism 4 | 30 s | 3 heads side by side, each with its own grid pattern: grammar (it → was), meaning (it → animal), neighbours (each word → the next word). Their outputs concatenate into one vector. Map box: Multi-head attention |
| 7 | `Block` | Mechanism 5 | 40 s | Build the block bottom-up: Attention → Add & Norm (a residual arrow skips around it) → Feed-forward ("each word thinks alone") → Add & Norm. Then the block copies upward ×N, with a label noting "GPT-3: 96 layers" |
| 8 | `Generate` | Mechanism 6 | 45 s | Decoder mode: a causal mask turns the upper triangle of the grid grey ("no peeking ahead"). The top of the stack outputs probability bars for the next word, the top one is picked, and it is appended to the input. This loops 3 times. A KV-cache chip shows that past keys and values are reused instead of recomputed |
| 9 | `Families` | Variants | 25 s | Three cards: Encoder-only (BERT: understands, for search and classification), Decoder-only (GPT, Llama: generates text), Encoder-decoder (T5, the original: translation) |
| 10 | `Quadratic` | Failure case | 35 s | The attention grid doubles in size and the cell count goes ×4 (n² counter). A memory bar fills yellow, then turns red. Label: "Cost grows as n²". The context window is shown as a wall that cuts off older text. Brief fixes as chips: FlashAttention, sliding window |
| 11 | `WhenNot` + `Recap` | Trade-offs / when NOT + recap | 40 s | Two columns, item by item. Use it for language, code, long-range patterns and lots of data. Don't use it (red) for tiny datasets or tables (trees win), on-device real-time with tight latency, or endless streams (RNN / state-space). Recap: 3 lines: "Attention: every word sees every word", "Parallel → fast to train", "Cost: n² memory" |

Notes
- New reusable component I'd add to `common/components.py`: `AttentionGrid(n, labels)`. It draws an n×n heatmap and has `.set_weights(matrix)` and `.mask_causal()`. A video on LLM inference or KV caches could reuse it. Word chips use the existing `chip()`, vectors use `Vector`, and the map boxes use `Step`.
- Spoken pronunciation fixes: "Q K V" spelled out, "R N N", "G P U", "K V cache".
