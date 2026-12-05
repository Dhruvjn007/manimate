"""AI/ML Playlist #46: Embeddings: words as vectors (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

C = UP * 2.4
PTS = {"cat": (-2.2, 1.3), "dog": (-1.7, 1.6), "lion": (-2.4, 0.7), "Delhi": (1.6, 1.4), "Mumbai": (2.2, 1.0),
       "Pune": (1.9, 0.5), "dosa": (-0.3, -1.4), "samosa": (0.4, -1.2), "chai": (0.0, -0.8)}
GROUPS = {"cat": T.NORMAL, "dog": T.NORMAL, "lion": T.NORMAL, "Delhi": T.SUCCESS, "Mumbai": T.SUCCESS, "Pune": T.SUCCESS,
          "dosa": T.PROGRESS, "samosa": T.PROGRESS, "chai": T.PROGRESS}


def space():
    frame = RoundedRectangle(width=7.0, height=4.4, corner_radius=0.2, stroke_color=T.MUTED, stroke_width=1.5).move_to(C)
    dots = VGroup()
    for w, (x, y) in PTS.items():
        d = Dot(C + np.array([x, y, 0]), radius=0.09, color=GROUPS[w])
        dots.add(VGroup(d, label(w, size=20, color=GROUPS[w]).next_to(d, UP, buff=0.06)))
    return frame, dots


class Hook(MLReel):
    def construct(self):
        badge = series_badge(46).move_to(UP * 4.9)
        eq = VGroup(tag("king", T.NORMAL, 30), label("−", size=36), tag("man", T.NORMAL, 30), label("+", size=36),
                    tag("woman", T.NORMAL, 30)).arrange(RIGHT, buff=0.15).move_to(UP * 3.8)
        res = VGroup(label("=", size=36), tag("queen", T.SUCCESS, 34)).arrange(RIGHT, buff=0.2).move_to(UP * 2.8)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), LaggedStart(*[FadeIn(e) for e in eq], lag_ratio=0.2), run_time=1.2)
            self.until(0.3)
            self.play(FadeIn(res, scale=0.9), run_time=0.5)
            self.until(0.7)
            t = big_text("Embeddings", T.SUCCESS, 48).move_to(UP * 1.3)
            self.play(Write(t), run_time=0.6)
        self.clear()


class OneHot(MLReel):
    def construct(self):
        h = heading("One-hot vectors")
        rows = VGroup()
        for w, pos in (("cat", 2), ("dog", 5), ("carburettor", 9)):
            vals = ["1" if i == pos else "0" for i in range(12)]
            v = VGroup(*[Text(x, font="DejaVu Sans Mono", font_size=22, color=T.SUCCESS if x == "1" else T.MUTED) for x in vals])
            v.arrange(RIGHT, buff=0.12)
            rows.add(VGroup(label(w, size=24).set_width(min(1.6, 0.17 * len(w))), v, label("…", size=24, color=T.MUTED)).arrange(RIGHT, buff=0.2))
        rows.arrange(DOWN, buff=0.3, aligned_edge=RIGHT).move_to(UP * 3.0)
        with self.voiceover("o1"):
            self.play(Write(h), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.3), run_time=1.2)
            vl = label("length = whole vocabulary (50,000+)", size=22, color=T.MUTED).next_to(rows, DOWN, buff=0.25)
            self.play(FadeIn(vl), run_time=0.3)
        with self.voiceover("o2"):
            p = tag("every pair equally far apart", T.FAILURE, 26).move_to(UP * 0.6)
            self.play(FadeIn(p), run_time=0.5)
        self.clear()


class Space(MLReel):
    def construct(self):
        frame, dots = space()
        v = VGroup(*[mono_tag(x, T.NORMAL, 20) for x in ("0.21", "-0.84", "0.37", "...", "0.05")]).arrange(RIGHT, buff=0.08)
        v.move_to(DOWN * 0.6)
        vl = label("'cat' = a few hundred numbers", size=22, color=T.MUTED).next_to(v, DOWN, buff=0.12)
        with self.voiceover("e1"):
            self.play(FadeIn(frame), FadeIn(v), FadeIn(vl), run_time=0.6)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.08), run_time=1.2)
        with self.voiceover("e2"):
            for g, col in (({"cat", "dog", "lion"}, T.NORMAL), ({"Delhi", "Mumbai", "Pune"}, T.SUCCESS),
                           ({"dosa", "samosa", "chai"}, T.PROGRESS)):
                mem = VGroup(*[d for d, w in zip(dots, PTS) if w in g])
                self.play(Create(SurroundingRectangle(mem, color=col, buff=0.12, corner_radius=0.2, stroke_width=2)),
                          run_time=0.4)
            self.until(0.6)
            a = dots[0][0].get_center()
            b = dots[1][0].get_center()
            ang = VGroup(Line(C, a, color=T.FG, stroke_width=2), Line(C, b, color=T.FG, stroke_width=2))
            cs = tag("cosine similarity", T.FG, 22).move_to(DOWN * 1.5)
            self.play(Create(ang), FadeOut(v), FadeOut(vl), FadeIn(cs), run_time=0.6)
        self.clear()


class Learn(MLReel):
    def construct(self):
        h = heading("Learned from context")
        s1 = VGroup(label("I fed my", size=26), tag("cat", T.NORMAL, 26), label("this morning", size=26)).arrange(RIGHT, buff=0.15)
        s2 = VGroup(label("I fed my", size=26), tag("dog", T.NORMAL, 26), label("this morning", size=26)).arrange(RIGHT, buff=0.15)
        VGroup(s1, s2).arrange(DOWN, buff=0.25).move_to(UP * 3.4)
        with self.voiceover("l1"):
            self.play(Write(h), run_time=0.4)
            q = Text("\"You shall know a word by the company it keeps\"", font=T.FONT, font_size=24, color=T.PROGRESS, slant=ITALIC)
            if q.width > 7.0:
                q.scale_to_fit_width(7.0)
            q.move_to(UP * 4.4)
            self.play(FadeOut(h), FadeIn(q), run_time=0.5)
            self.play(FadeIn(s1), FadeIn(s2), run_time=0.6)
            self.until(0.4)
            sim = tag("same context → similar vectors", T.SUCCESS, 24).move_to(UP * 2.0)
            self.play(FadeIn(sim), run_time=0.4)
            self.until(0.7)
            tbl = VGroup(*[Rectangle(width=4.0, height=0.22, stroke_color=T.NORMAL, stroke_width=1, fill_color=T.NORMAL,
                                     fill_opacity=0.15 + 0.1 * (i % 3)) for i in range(6)]).arrange(DOWN, buff=0.03)
            tbl.move_to(UP * 0.4)
            tl = label("LLM's first layer: the embedding table", size=22, color=T.NORMAL).next_to(tbl, DOWN, buff=0.15)
            self.play(FadeIn(tbl), FadeIn(tl), run_time=0.6)
        self.clear()


class Arith(MLReel):
    def construct(self):
        h = heading("Directions mean something")
        pts = {"man": (-2.4, 3.0), "woman": (-2.4, 1.5), "king": (0.2, 3.4), "queen": (0.2, 1.9)}
        ds = {w: Dot(UP * y + RIGHT * x, radius=0.1, color=T.NORMAL) for w, (x, y) in pts.items()}
        ls = VGroup(*[label(w, size=22, color=T.NORMAL).next_to(ds[w], LEFT if w in ("man", "woman") else RIGHT, buff=0.1)
                      for w in pts])
        a1 = Arrow(ds["man"].get_center(), ds["woman"].get_center(), buff=0.12, color=T.PROGRESS, stroke_width=4)
        a2 = Arrow(ds["king"].get_center(), ds["queen"].get_center(), buff=0.12, color=T.PROGRESS, stroke_width=4)
        with self.voiceover("a1"):
            self.play(Write(h), *[FadeIn(d) for d in ds.values()], FadeIn(ls), run_time=0.7)
            self.play(GrowArrow(a1), run_time=0.5)
            self.until(0.35)
            self.play(TransformFromCopy(a1, a2), run_time=0.7)
            self.until(0.65)
            eq = VGroup(tag("Paris", T.SUCCESS, 24), label("−", size=30), tag("France", T.SUCCESS, 24), label("+", size=30),
                        tag("India", T.SUCCESS, 24), label("≈", size=30), tag("Delhi", T.PROGRESS, 26)).arrange(RIGHT, buff=0.1)
            if eq.width > 7.1:
                eq.scale_to_fit_width(7.1)
            eq.move_to(UP * 0.4)
            self.play(FadeIn(eq), run_time=0.6)
        self.clear()


CODE = """from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")
a, b, c = model.encode(["I love chai",
                        "Tea is my favourite drink",
                        "The stock market crashed"])
print(util.cos_sim(a, b))   # high, ~0.6
print(util.cos_sim(a, c))   # low,  ~0.0"""


class Code(MLReel):
    def construct(self):
        h = heading("Sentence embeddings")
        code = CodeBlock(CODE, size=19, title="embed.py").move_to(UP * 2.7)
        code.shift(UP * min(0, 4.3 - code.get_top()[1]))
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([3, 4, 5]), run_time=0.3)
            self.until(0.45)
            self.play(code.focus(6, T.SUCCESS), run_time=0.3)
            self.until(0.65)
            self.play(code.focus(7, T.FAILURE), run_time=0.3)
            s = tag("powers semantic search (#66)", T.NORMAL, 24).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(s), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("r1", [("Words → dense vectors", T.NORMAL), ("Close = similar meaning", T.SUCCESS),
                          ("Learned from context", T.PROGRESS), ("Directions encode relations", T.FAILURE)],
                   "r2", "Tokyo − Japan + India\nis close to what?",
                   "How LLMs are trained: next-token prediction", 47)
