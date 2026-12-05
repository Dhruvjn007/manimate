# RAG, end to end: how a production-grade system is built — outline

Target: ~11–12 min (user asked for the complete architecture; longer than the
channel's usual 3–6 min). 18 scenes, one idea each. Narration: local Kokoro.

Running anchor: a **pipeline map** built left-to-right, one box at a time.
Top lane = Indexing (offline): Docs → Parse → Chunk → Embed → Vector store.
Bottom lane = Query (online): Question → Rewrite → Search → Rerank → LLM → Answer.
Every deep-dive scene zooms into one box, then returns to the map with that box lit green.

| # | Scene | Beat | ~Time | On screen |
|---|-------|------|-------|-----------|
| 1 | `Problem` | Problem | 30 s | User asks a bot about "our refund policy". LLM box answers confidently; answer turns red: made up. Second question about last week's doc: "I don't know". Labels: "Hallucination", "No private data" |
| 2 | `OpenBook` | Analogy | 25 s | Closed-book exam (student guessing) vs open-book exam (student flips to the right page, then answers). Morphs into: Question → Retrieve → LLM → Answer |
| 3 | `PipelineMap` | Mechanism overview | 35 s | Build the two-lane map box by box. Indexing lane dims to "offline", query lane "per question". This map is the anchor for the rest of the video |
| 4 | `Parsing` | Indexing 1 | 30 s | PDF / HTML / table icons → messy text (broken table, header/footer junk, red) → clean structured text (green). Labels: "Garbage in, garbage out". Tools named: Docling, Unstructured, PyMuPDF |
| 5 | `Chunking` | Indexing 2 | 50 s | One long document cut 4 ways side by side: fixed-size + overlap, recursive (paragraph → sentence), structure-aware (by headings), semantic (cut where meaning shifts). Too-small chunk loses context (red), too-big dilutes (red), right size green. Snippet: `RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=64)` |
| 6 | `SmartChunks` | Indexing 3 | 40 s | Small-to-big: search tiny child chunks, return their parent section. Contextual retrieval: each chunk gets a one-line "this is from the 2024 refund policy, section 3" prefix before embedding |
| 7 | `Embeddings` | Indexing 4 | 40 s | Sentences → vectors (row of colored cells) → dots on a 2D map. "refund" and "money back" land close, "server rack" far. Cosine similarity = angle between arrows |
| 8 | `EmbeddingModels` | Tools + trade-offs | 45 s | Two cards: **BGE-M3** (open MIT, runs locally, 100+ languages, 8k tokens, dense + sparse + multi-vector in one model / you host it, 1024 dims) vs **Gemini embedding 2** (managed API, top quality, multimodal, adjustable size 128–3072 / paid, data leaves your network, re-embed on model change). Snippet: `SentenceTransformer("BAAI/bge-m3").encode(chunks)` |
| 9 | `VectorStores` | Tools + trade-offs | 50 s | Four cards: **FAISS** (library, fastest, GPU / no DB features, you manage persistence & filters), **Chroma** (easiest, metadata filters, great for prototypes / single-node scale), **Qdrant / Milvus** (production, filtering, sharding / more ops), **pgvector** (inside your Postgres / slower at huge scale). |
| 10 | `Indexes` | Mechanism | 40 s | 10,000 dots. Flat = check every dot (exact, slow). HNSW = hop through a layered graph (fast, memory hungry). IVF = jump to nearest cluster first (fast, may miss). Snippet: `faiss.IndexHNSWFlat(dim, 32)` |
| 11 | `HybridSearch` | Mechanism + failure | 50 s | Query "error E-4012": dense search returns vaguely related chunks (red); keyword BM25 nails it. Query "get my money back": BM25 misses "refund" (red), dense nails it. Combine both lists with Reciprocal Rank Fusion. Snippet: `score += 1 / (60 + rank)` |
| 12 | `QueryRewrite` | Mechanism | 40 s | Vague user question → rewritten query; multi-query (3 variants, results merged); HyDE (LLM writes a fake answer, search with that); metadata filter (year = 2024, team = billing) |
| 13 | `Reranking` | Mechanism + trade-off | 45 s | Search returns top 50 (fast bi-encoder: question and chunk embedded separately). Cross-encoder reads question + chunk together, re-scores, keeps top 5. Slower but much sharper. Tools: bge-reranker-v2-m3, Cohere Rerank |
| 14 | `Generation` | Mechanism | 40 s | Prompt assembled: instructions + top 5 chunks with ids + question. LLM answers with citations [2][4]. "Not in the docs? Say I don't know." Lost-in-the-middle: best chunks go first and last |
| 15 | `WhereItBreaks` | Failure case | 40 s | Back on the map: each stage flashes red with its typical failure — bad parse, chunk split mid-table, right chunk not retrieved, reranker drops it, LLM ignores context, index is stale |
| 16 | `Evaluation` | Measure it | 55 s | Golden test set (question + correct chunk + answer). Retrieval metrics: recall@k, MRR. Generation metrics: faithfulness, answer relevance, context precision (RAGAS / LLM-as-judge). Bars move when you change chunk size → "test every change" |
| 17 | `Production` | Full-proof hardening | 45 s | Around the map: access control filter (user only sees their docs), incremental re-indexing, semantic cache, prompt-injection guard on retrieved text, logging + feedback loop |
| 18 | `WhenNot` + `Recap` | When NOT / recap | 40 s | When NOT: small corpus fits in the context window → just paste it; need a new style or skill → fine-tune; numbers in tables → SQL. Recap: whole map lights up end to end |

## New shared components (added to `common/components.py`, reusable later)
- `Document(name)` – page with folded corner and text lines
- `LLM(name)` – rounded box with a small spark icon
- `Vector(values)` – row of colored cells (an embedding)
- `CodeSnippet(code)` – one or two lines of syntax-highlighted Python in a panel (kept tiny)
- `ToolCard(name, pros, cons)` – small card: name, green ✓ lines, red ✗ lines

## Notes
- Code snippets stay at 1–2 lines and appear for a few seconds while the narration explains the idea, never the syntax.
- Tool facts checked against current docs (Gemini: `gemini-embedding-2`; BGE-M3 model card).
- Could also be split into two videos (Part 1: indexing, scenes 1–10; Part 2: retrieval, generation, evaluation, production, scenes 11–18), ~6 min each.
