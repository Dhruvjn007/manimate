"""AI/ML Playlist #66: Vector databases and semantic search (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

C = UP * 2.0


class Hook(MLReel):
    def construct(self):
        badge = series_badge(66).move_to(UP * 4.9)
        q = tag("when is the fee deadline?", T.NORMAL, 26).move_to(UP * 4.0)
        doc = tag("Last date for payment of tuition charges: 15 March", T.MUTED, 20).move_to(UP * 3.0)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(q), run_time=0.5)
            self.until(0.25)
            self.play(FadeIn(doc), run_time=0.5)
            self.until(0.75)
            kw = tag("keyword search: 0 results", T.FAILURE, 24).move_to(UP * 1.9)
            self.play(FadeIn(kw), run_time=0.4)
        with self.voiceover("h2"):
            self.play(doc.animate.set_color(T.SUCCESS), run_time=0.4)
            sm = tag("semantic search: found it", T.SUCCESS, 24).move_to(UP * 1.1)
            self.play(FadeIn(sm), run_time=0.4)
        self.clear()


class Embed(MLReel):
    def construct(self):
        h = heading("Search by meaning")
        frame = RoundedRectangle(width=6.6, height=4.0, corner_radius=0.2, stroke_color=T.MUTED, stroke_width=1.5).move_to(C)
        rnd = np.random.default_rng(3)
        pts = VGroup(*[Dot(C + np.array([rnd.uniform(-3, 3), rnd.uniform(-1.7, 1.7), 0]), radius=0.06, color=T.NORMAL)
                       for _ in range(30)])
        target = Dot(C + np.array([1.2, 0.8, 0]), radius=0.09, color=T.SUCCESS)
        tl = label("tuition charges notice", size=18, color=T.SUCCESS).next_to(target, UP, buff=0.06)
        chunks = VGroup(*[Rectangle(width=0.5, height=0.3, stroke_width=1, stroke_color=T.NORMAL, fill_color=T.NORMAL, fill_opacity=0.3)
                          for _ in range(6)]).arrange(RIGHT, buff=0.08).move_to(UP * 4.3)
        with self.voiceover("e1"):
            self.play(Write(h), run_time=0.3)
            self.play(FadeOut(h), FadeIn(chunks), run_time=0.4)
            self.until(0.5)
            self.play(Create(frame), LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.03), FadeIn(target), FadeIn(tl),
                      run_time=1.0)
        q = Dot(C + np.array([1.5, 0.4, 0]), radius=0.11, color=T.PROGRESS)
        ql = label("your question", size=18, color=T.PROGRESS).next_to(q, DOWN, buff=0.06)
        with self.voiceover("e2"):
            self.play(FadeIn(q, scale=0.5), FadeIn(ql), run_time=0.5)
            self.until(0.4)
            ring = Circle(radius=0.6, color=T.PROGRESS, stroke_width=2).move_to(q)
            self.play(Create(ring), run_time=0.5)
            self.play(Indicate(target, color=T.SUCCESS, scale_factor=2), run_time=0.6)
            cs = tag("nearest by cosine similarity", T.SUCCESS, 22).move_to(DOWN * 0.6)
            self.play(FadeIn(cs), run_time=0.3)
        self.clear()


class ANN(MLReel):
    def construct(self):
        h = heading("Fast: approximate search")
        slow = tag("10 million comparisons: too slow", T.FAILURE, 24).move_to(UP * 4.0)
        with self.voiceover("a1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.3)
            self.play(FadeIn(slow), run_time=0.4)
        rnd = np.random.default_rng(8)
        pos = [C + np.array([rnd.uniform(-3, 3), rnd.uniform(-1.5, 1.6), 0]) for _ in range(16)]
        nodes = VGroup(*[Dot(p, radius=0.08, color=T.NORMAL) for p in pos])
        edges = VGroup()
        for i, p in enumerate(pos):
            d = sorted(range(len(pos)), key=lambda j: np.linalg.norm(pos[j] - p))[1:3]
            for j in d:
                edges.add(Line(p, pos[j], color=T.MUTED, stroke_width=1.5, stroke_opacity=0.6))
        qpos = C + np.array([2.2, -1.0, 0])
        q = Dot(qpos, radius=0.11, color=T.PROGRESS)
        with self.voiceover("a2"):
            self.play(FadeOut(slow), Create(edges), FadeIn(nodes), FadeIn(q), run_time=0.9)
            cur = int(np.argmin([p[0] for p in pos]))
            hopper = Dot(pos[cur], radius=0.12, color=T.SUCCESS)
            self.add(hopper)
            for _ in range(5):
                nbrs = sorted(range(len(pos)), key=lambda j: np.linalg.norm(pos[j] - pos[cur]))[1:5]
                best = min(nbrs + [cur], key=lambda j: np.linalg.norm(pos[j] - qpos))
                if best == cur:
                    break
                self.play(hopper.animate.move_to(pos[best]), run_time=0.4)
                cur = best
            hn = tag("HNSW: hop toward the query", T.SUCCESS, 24).move_to(DOWN * 0.5)
            self.play(FadeIn(hn), run_time=0.3)
            self.until(0.8)
            tr = label("tiny accuracy loss, huge speed-up", size=22, color=T.MUTED).move_to(DOWN * 1.2)
            self.play(FadeIn(tr), run_time=0.3)
        self.clear()


class DB(MLReel):
    def construct(self):
        h = heading("Vector databases")
        db = Database("vector DB").scale(0.9).move_to(UP * 3.2 + LEFT * 1.9)
        stores = VGroup(tag("vectors", T.PROGRESS, 22), tag("original text", T.NORMAL, 22), tag("metadata: date, dept", T.SUCCESS, 22))
        stores.arrange(DOWN, buff=0.15).move_to(UP * 3.2 + RIGHT * 1.5)
        names = VGroup(*[tag(n, T.MUTED, 22) for n in ("FAISS", "Chroma", "Qdrant", "Pinecone", "pgvector")]).arrange_in_grid(2, 3, buff=0.15)
        names.move_to(UP * 1.0)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(db), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(s) for s in stores], lag_ratio=0.3), run_time=0.9)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(n) for n in names], lag_ratio=0.2), run_time=1.0)
        self.clear()


CODE = """import chromadb

client = chromadb.Client()
notices = client.create_collection("notices")
notices.add(ids=["n1", "n2"], documents=[
    "Last date for payment of tuition charges: 15 March.",
    "Library closed on Holi."])

hits = notices.query(query_texts=["when is the fee deadline?"],
                     n_results=1)
print(hits["documents"])   # the tuition notice"""


class Code(MLReel):
    def construct(self):
        h = heading("With Chroma")
        code = CodeBlock(CODE, size=18, title="search.py").move_to(UP * 2.8)
        code.shift(UP * min(0, 4.3 - code.get_top()[1]))
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(3), run_time=0.3)
            self.until(0.25)
            self.play(code.focus([4, 5, 6]), run_time=0.3)
            self.until(0.5)
            self.play(code.focus([8, 9], T.PROGRESS), run_time=0.3)
            self.until(0.75)
            self.play(code.focus(10, T.SUCCESS), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Embed chunks + query", T.NORMAL), ("Nearest neighbours", T.SUCCESS),
                          ("ANN index (HNSW) for speed", T.PROGRESS), ("Vector DB stores it all", T.FAILURE)],
                   "o2", "Why might pure semantic search miss an\nexact roll number like 23UCS101?",
                   "RAG from scratch", 67)
