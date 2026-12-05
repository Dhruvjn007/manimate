"""AI/ML Playlist #68: Advanced RAG: chunking, reranking, hybrid search (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(68).move_to(UP * 4.9)
        demo = tag("demo: 5/5 correct", T.SUCCESS, 26).move_to(UP * 3.9)
        real = tag("real students: many wrong", T.FAILURE, 26).move_to(UP * 3.0)
        blame = VGroup(tag("model", T.MUTED, 24), tag("retrieval", T.PROGRESS, 28)).arrange(RIGHT, buff=0.5).move_to(UP * 1.8)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(demo), run_time=0.5)
            self.until(0.2)
            self.play(FadeIn(real), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(blame), run_time=0.4)
            self.play(Circumscribe(blame[1], color=T.PROGRESS), blame[0].animate.set_opacity(0.3), run_time=0.8)
        self.clear()


class Chunking(MLReel):
    def construct(self):
        h = heading("1. Smarter chunking")
        page = VGroup(label("§3 Attendance", size=22, color=T.NORMAL), label("Students must maintain 75%...", size=20),
                      label("...except medical leave.", size=20), label("§4 Hostel", size=22, color=T.NORMAL),
                      label("Gates close at 10 PM.", size=20)).arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to(UP * 3.0)
        cut = DashedLine(page.get_left() + LEFT * 0.2 + DOWN * 0.0, page.get_right() + RIGHT * 0.2, color=T.FAILURE).move_to(
            (page[1].get_bottom() + page[2].get_top()) / 2)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(page), run_time=0.6)
            self.until(0.4)
            self.play(Create(cut), run_time=0.4)
            bad = tag("fixed size: splits the rule", T.FAILURE, 22).move_to(UP * 1.3)
            self.play(FadeIn(bad), run_time=0.3)
        with self.voiceover("c2"):
            self.play(FadeOut(cut), FadeOut(bad), run_time=0.3)
            b1 = SurroundingRectangle(page[:3], color=T.SUCCESS, buff=0.08)
            b2 = SurroundingRectangle(page[3:], color=T.SUCCESS, buff=0.08)
            self.play(Create(b1), Create(b2), run_time=0.6)
            meta = VGroup(tag("title", T.PROGRESS, 20), tag("section", T.PROGRESS, 20), tag("date", T.PROGRESS, 20)).arrange(RIGHT, buff=0.15)
            meta.move_to(UP * 1.2)
            self.until(0.35)
            self.play(FadeIn(meta), run_time=0.4)
            self.until(0.65)
            pc = tag("search small, return the parent section", T.NORMAL, 22).move_to(UP * 0.4)
            self.play(FadeIn(pc), run_time=0.4)
        self.clear()


class Hybrid(MLReel):
    def construct(self):
        h = heading("2. Hybrid search")
        ex = VGroup(mono_tag("23UCS101", T.FAILURE, 22), mono_tag("CSE-204", T.FAILURE, 22), mono_tag("§4.2", T.FAILURE, 22))
        ex.arrange(RIGHT, buff=0.2).move_to(UP * 3.8)
        el = label("vectors are fuzzy with exact terms", size=22, color=T.FAILURE).next_to(ex, DOWN, buff=0.15)
        with self.voiceover("y1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.3)
            self.play(FadeIn(ex), FadeIn(el), run_time=0.6)
        bm = Step("BM25 keyword", width=2.6, height=0.6, size=20, color=T.PROGRESS).move_to(UP * 2.0 + LEFT * 1.8)
        vs = Step("vector search", width=2.6, height=0.6, size=20, color=T.NORMAL).move_to(UP * 2.0 + RIGHT * 1.8)
        fuse = Step("rank fusion", width=2.6, height=0.6, size=20, color=T.SUCCESS).move_to(UP * 0.7)
        arrs = VGroup(Arrow(bm.get_bottom(), fuse.get_top(), buff=0.06, color=T.MUTED, stroke_width=3),
                      Arrow(vs.get_bottom(), fuse.get_top(), buff=0.06, color=T.MUTED, stroke_width=3))
        with self.voiceover("y2"):
            self.play(FadeIn(bm), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(vs), run_time=0.4)
            self.until(0.55)
            self.play(*[GrowArrow(a) for a in arrs], FadeIn(fuse), run_time=0.6)
        self.clear()


class Rerank(MLReel):
    def construct(self):
        h = heading("3. Rerank a shortlist")
        many = VGroup(*[Rectangle(width=0.22, height=0.5, stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.5) for _ in range(25)])
        many.arrange(RIGHT, buff=0.04).move_to(UP * 3.8)
        ml = label("50 candidates (fast)", size=20, color=T.NORMAL).next_to(many, DOWN, buff=0.1)
        ce = Step("cross-encoder", width=2.8, height=0.7, size=22, color=T.PROGRESS).move_to(UP * 2.2)
        pair = label("(question + chunk) read together", size=20, color=T.PROGRESS).next_to(ce, DOWN, buff=0.1)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(many), FadeIn(ml), run_time=0.7)
            self.until(0.4)
            self.play(FadeIn(ce), FadeIn(pair), run_time=0.5)
        top = VGroup(*[Rectangle(width=0.5, height=0.5, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.85) for _ in range(5)])
        top.arrange(RIGHT, buff=0.1).move_to(UP * 0.6)
        tl = label("top 5 (accurate)", size=20, color=T.SUCCESS).next_to(top, DOWN, buff=0.1)
        with self.voiceover("r2"):
            self.play(TransformFromCopy(many[:5], top), FadeIn(tl), run_time=0.8)
            self.until(0.5)
            s = tag("too slow for the whole DB", T.FAILURE, 22).move_to(DOWN * 0.6)
            self.play(FadeIn(s), run_time=0.3)
        self.clear()


class Rewrite(MLReel):
    def construct(self):
        h = heading("4. Rewrite the query")
        a = tag("\"and what about hostel students?\"", T.FAILURE, 22).move_to(UP * 3.7)
        b = tag("\"What is the attendance rule for hostel students?\"", T.SUCCESS, 20).move_to(UP * 2.3)
        ar = Arrow(a.get_bottom(), b.get_top(), buff=0.1, color=T.MUTED)
        al = label("LLM rewrites", size=20, color=T.MUTED).next_to(ar, RIGHT, buff=0.1)
        with self.voiceover("q1"):
            self.play(Write(h), FadeIn(a), run_time=0.6)
            self.until(0.5)
            self.play(GrowArrow(ar), FadeIn(al), FadeIn(b), run_time=0.7)
        self.clear()


class Eval(MLReel):
    def construct(self):
        h = heading("5. Measure it")
        m = VGroup(tag("right chunk in top-k?", T.NORMAL, 26), tag("answer sticks to the text?", T.PROGRESS, 26)).arrange(DOWN, buff=0.25)
        m.move_to(UP * 3.2)
        with self.voiceover("e1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.1)
            self.play(FadeIn(m[0]), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(m[1]), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Chunk by structure", T.NORMAL), ("Keyword + vector search", T.PROGRESS),
                          ("Rerank a shortlist", T.SUCCESS), ("Rewrite queries + measure", T.FAILURE)],
                   "o2", "Why is a cross-encoder too slow to run\nover the whole database?",
                   "Function calling and tool use", 69)
