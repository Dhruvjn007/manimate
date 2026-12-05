"""AI/ML Playlist #67: RAG from scratch (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Document, Step, label, heading
from common.reel import big_text, tag, mono_tag, varrow
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

CODE = """chunks = split(load_pdfs("circulars/"), size=400, overlap=50)
db.add(texts=chunks, vectors=embed(chunks))

def answer(question):
    hits = db.search(embed([question])[0], k=3)
    context = "\\n\\n".join(h.text for h in hits)
    prompt = (f"Answer using ONLY these excerpts. "
              f"If it isn't there, say you don't know. Cite them.\\n"
              f"{context}\\n\\nQuestion: {question}")
    return llm(prompt)"""


def chunk_strip(n=6, color=T.NORMAL, w=0.55):
    return VGroup(*[Rectangle(width=w, height=0.35, stroke_width=1, stroke_color=color, fill_color=color, fill_opacity=0.3)
                    for _ in range(n)]).arrange(RIGHT, buff=0.06)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(67).move_to(UP * 4.9)
        q = tag("What's the new attendance rule?", T.NORMAL, 24).move_to(UP * 4.0)
        a = VGroup(tag("\"I don't know\"", T.MUTED, 22), label("or", size=22), tag("\"It's 60%\" (made up)", T.FAILURE, 22))
        a.arrange(RIGHT, buff=0.2).move_to(UP * 3.0)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(q), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(a), run_time=0.6)
        with self.voiceover("h2"):
            t = VGroup(big_text("RAG", T.SUCCESS, 54), label("retrieval-augmented generation", size=24, color=T.MUTED)).arrange(DOWN, buff=0.1)
            t.move_to(UP * 1.4)
            self.play(Write(t[0]), FadeIn(t[1]), run_time=0.7)
        self.clear()


class Index(MLReel):
    def construct(self):
        h = heading("1. Index (once)")
        docs = VGroup(*[Document(n).scale(0.6) for n in ("circular.pdf", "handbook.pdf", "notice.pdf")]).arrange(RIGHT, buff=0.4)
        docs.move_to(UP * 3.7)
        chunks = chunk_strip(8).move_to(UP * 2.3)
        cl = label("chunks of ~400 words, small overlap", size=20, color=T.MUTED).next_to(chunks, DOWN, buff=0.1)
        with self.voiceover("i1"):
            self.play(Write(h), LaggedStart(*[FadeIn(d) for d in docs], lag_ratio=0.2), run_time=0.9)
            self.until(0.45)
            self.play(TransformFromCopy(docs, chunks), run_time=0.8)
            self.play(FadeIn(cl), run_time=0.3)
        db = Database("vector DB").scale(0.8).move_to(UP * 0.3)
        arr = Arrow(cl.get_bottom(), db.get_top(), buff=0.1, color=T.MUTED, stroke_width=3)
        al = label("embed", size=20, color=T.PROGRESS).next_to(arr, RIGHT, buff=0.1)
        with self.voiceover("i2"):
            self.play(GrowArrow(arr), FadeIn(al), FadeIn(db), run_time=0.7)
        self.clear()


class Query(MLReel):
    def construct(self):
        q = tag("What's the new attendance rule?", T.NORMAL, 22).move_to(UP * 4.6)
        db = Database("vector DB").scale(0.7).move_to(UP * 3.3 + LEFT * 2.2)
        hits = VGroup(*[tag(t, T.SUCCESS, 18) for t in ("circular p.2: ...75% attendance...", "handbook §4: ...medical leave...",
                                                       "notice: ...from July 2026...")]).arrange(DOWN, buff=0.08)
        hits.move_to(UP * 3.2 + RIGHT * 1.3)
        with self.voiceover("q1"):
            self.play(FadeIn(q), FadeIn(db), run_time=0.5)
            a = Arrow(q.get_bottom(), db.get_top(), buff=0.08, color=T.MUTED, stroke_width=3)
            self.play(GrowArrow(a), run_time=0.4)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(hh, shift=RIGHT * 0.1) for hh in hits], lag_ratio=0.25), run_time=0.9)
        prompt = RoundedRectangle(width=6.8, height=1.6, corner_radius=0.15, stroke_color=T.PROGRESS, stroke_width=2).move_to(UP * 1.4)
        pt = VGroup(label("Use ONLY these excerpts. If not there, say", size=20), label("\"I don't know\". Cite sources.", size=20),
                    label("[3 excerpts] + question", size=20, color=T.SUCCESS)).arrange(DOWN, buff=0.06).move_to(prompt)
        with self.voiceover("q2"):
            self.play(Create(prompt), run_time=0.4)
            self.play(FadeIn(pt), Indicate(hits, color=T.SUCCESS, scale_factor=1.03), run_time=0.9)
        llm = Step("LLM", width=1.6, height=0.6, size=24, color=T.NORMAL).move_to(DOWN * 0.1)
        ans = tag("Minimum 75% attendance from July 2026 [circular p.2]", T.SUCCESS, 18).move_to(DOWN * 1.1)
        with self.voiceover("q3"):
            self.play(FadeIn(llm), run_time=0.3)
            self.play(FadeIn(ans, shift=DOWN * 0.1), run_time=0.6)
        self.clear()


class Code(MLReel):
    def construct(self):
        h = heading("The core loop")
        code = CodeBlock(CODE, size=16, title="rag.py").move_to(UP * 2.6)
        code.shift(UP * min(0, 4.3 - code.get_top()[1]))
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([0, 1]), run_time=0.3)
            self.until(0.4)
            self.play(code.focus(4, T.SUCCESS), run_time=0.3)
            self.until(0.6)
            self.play(code.focus([5, 6, 7, 8], T.PROGRESS), run_time=0.3)
            self.until(0.85)
            self.play(code.focus(9, T.NORMAL), run_time=0.3)
        self.clear()


class Why(MLReel):
    def construct(self):
        h = heading("RAG vs fine-tuning")
        rows = VGroup(*[tag(t, T.SUCCESS, 24) for t in ("docs change? just re-index", "cheaper", "cites sources", "far fewer hallucinations")])
        rows.arrange(DOWN, buff=0.2).move_to(UP * 3.0)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.15, 0.5, 0.65, 0.8)):
                self.until(f)
                self.play(FadeIn(rows[i], shift=UP * 0.1), run_time=0.35)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Chunk + embed + store", T.NORMAL), ("Retrieve top-k", T.PROGRESS),
                          ("Augment the prompt", T.SUCCESS), ("Generate with citations", T.FAILURE)],
                   "o2", "What happens to RAG answers if the chunks\nare too small, or too big?",
                   "Advanced RAG: chunking, reranking, hybrid search", 68)
