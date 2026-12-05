"""AI/ML Playlist #55: Mixture of Experts (MoE) (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

COLS = [T.NORMAL, T.SUCCESS, T.PROGRESS, T.FAILURE, "#B07CFF", "#4FD1C5", "#F687B3", T.MUTED]


def experts(y=1.6, w=0.72, h=0.9):
    g = VGroup(*[RoundedRectangle(width=w, height=h, corner_radius=0.1, stroke_color=c, stroke_width=3, fill_color=c,
                                  fill_opacity=0.15) for c in COLS]).arrange(RIGHT, buff=0.14).move_to(UP * y)
    labs = VGroup(*[label(f"E{i + 1}", size=20, color=c).move_to(e) for i, (e, c) in enumerate(zip(g, COLS))])
    return g, labs


class Hook(MLReel):
    def construct(self):
        badge = series_badge(55).move_to(UP * 4.9)
        desk = tag("front desk", T.PROGRESS, 26).move_to(UP * 3.8)
        docs = VGroup(*[Circle(radius=0.24, stroke_color=T.MUTED, stroke_width=2) for _ in range(10)]).arrange(RIGHT, buff=0.14)
        docs.move_to(UP * 2.2)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(desk), FadeIn(docs), run_time=0.6)
            self.until(0.3)
            for i in (2, 6):
                a = Arrow(desk.get_bottom(), docs[i].get_top(), buff=0.08, color=T.SUCCESS, stroke_width=3)
                self.play(GrowArrow(a), docs[i].animate.set_stroke(T.SUCCESS, width=4).set_fill(T.SUCCESS, opacity=0.4), run_time=0.5)
            self.until(0.7)
            t = big_text("Mixture of Experts", T.SUCCESS, 42).move_to(UP * 0.6)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Dense(MLReel):
    def construct(self):
        h = heading("Dense model")
        ff = RoundedRectangle(width=6.0, height=1.2, corner_radius=0.15, stroke_color=T.NORMAL, stroke_width=3, fill_color=T.NORMAL,
                              fill_opacity=0.25).move_to(UP * 2.6)
        fl = label("one big feed-forward block", size=24).move_to(ff)
        toks = VGroup(*[mono_tag(t, T.FG, 20) for t in ("def", "chai", "the", "2+2")]).arrange(RIGHT, buff=0.4).move_to(UP * 0.8)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(ff), FadeIn(fl), FadeIn(toks), run_time=0.7)
            self.until(0.3)
            self.play(*[ShowPassingFlash(Line(t.get_top(), ff.get_bottom() + RIGHT * (t.get_x() * 0.8), color=T.PROGRESS,
                                              stroke_width=5), time_width=0.8) for t in toks], ff.animate.set_fill(T.FAILURE, opacity=0.4),
                      run_time=0.9)
            w = tag("every token uses every parameter", T.FAILURE, 24).move_to(DOWN * 0.2)
            self.play(FadeIn(w), run_time=0.3)
        self.clear()


class Experts(MLReel):
    def construct(self):
        h = heading("Experts + a router")
        ex, el = experts()
        with self.voiceover("m1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(VGroup(e, l)) for e, l in zip(ex, el)], lag_ratio=0.1), run_time=1.0)
        router = RoundedRectangle(width=1.8, height=0.6, corner_radius=0.15, stroke_color=T.PROGRESS, stroke_width=3).move_to(UP * 3.1)
        rl = label("router", size=24, color=T.PROGRESS).move_to(router)
        tok = mono_tag("chai", T.FG, 22).move_to(UP * 4.1)
        with self.voiceover("m2"):
            self.play(FadeIn(router), FadeIn(rl), FadeIn(tok), run_time=0.5)
            self.play(tok.animate.next_to(router, UP, buff=0.05), run_time=0.3)
            self.until(0.35)
            picks = (1, 5)
            arrs = VGroup(*[Arrow(router.get_bottom(), ex[i].get_top(), buff=0.06, color=T.SUCCESS, stroke_width=3) for i in picks])
            self.play(*[GrowArrow(a) for a in arrs], *[ex[i].animate.set_fill(COLS[i], opacity=0.6) for i in picks], run_time=0.6)
            idle = label("other experts stay idle", size=22, color=T.MUTED).move_to(UP * 0.6)
            self.play(FadeIn(idle), run_time=0.3)
        with self.voiceover("m3"):
            self.play(FadeOut(arrs), FadeOut(idle), *[ex[i].animate.set_fill(COLS[i], opacity=0.15) for i in picks], run_time=0.4)
            for word, ps in (("def", (0, 3)), ("नमस्ते" if False else "namaste", (2, 6))):
                t2 = mono_tag(word, T.FG, 22).next_to(router, UP, buff=0.05)
                self.play(Transform(tok, t2), run_time=0.3)
                a2 = VGroup(*[Arrow(router.get_bottom(), ex[i].get_top(), buff=0.06, color=T.SUCCESS, stroke_width=3) for i in ps])
                self.play(*[GrowArrow(a) for a in a2], *[ex[i].animate.set_fill(COLS[i], opacity=0.6) for i in ps], run_time=0.5)
                self.play(FadeOut(a2), *[ex[i].animate.set_fill(COLS[i], opacity=0.15) for i in ps], run_time=0.3)
        self.clear()


class Numbers(MLReel):
    def construct(self):
        h = heading("Total vs active")
        rows = VGroup()
        for name, tot, act in (("Mixtral 8x7B", 47, 13), ("DeepSeek-V3", 671, 37)):
            scale = 6.0 / 671 if tot > 100 else 6.0 / 47
            tr = Rectangle(width=6.0, height=0.45, stroke_width=0, fill_color=T.MUTED, fill_opacity=0.35)
            ar = Rectangle(width=act * scale, height=0.45, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.9).align_to(tr, LEFT)
            rows.add(VGroup(label(name, size=24, color=T.FG), VGroup(tr, ar),
                            label(f"{tot}B total · {act}B active", size=22, color=T.MUTED)).arrange(DOWN, buff=0.1, aligned_edge=LEFT))
        rows.arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(UP * 2.8)
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.25)
            self.play(FadeIn(rows[0]), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(rows[1]), run_time=0.6)
        self.clear()


class Balance(MLReel):
    def construct(self):
        h = heading("Load balancing")
        ex, el = experts(2.6)
        lazy = VGroup(*[Rectangle(width=0.5, height=hh, stroke_width=0, fill_color=T.FAILURE, fill_opacity=0.8)
                        for hh in (2.0, 0.1, 0.1, 0.15, 0.1, 0.1, 0.1, 0.1)])
        even = [0.55, 0.5, 0.6, 0.5, 0.55, 0.5, 0.6, 0.5]
        for r, e in zip(lazy, ex):
            r.move_to([e.get_x(), 0.2 + r.height / 2, 0])
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(ex), FadeIn(el), run_time=0.5)
            self.play(LaggedStart(*[GrowFromEdge(r, DOWN) for r in lazy], lag_ratio=0.05), run_time=0.6)
            fav = label("everything to one expert", size=22, color=T.FAILURE).move_to(DOWN * 0.3)
            self.play(FadeIn(fav), run_time=0.3)
            self.until(0.55)
            self.play(*[r.animate.stretch_to_fit_height(hh).set_fill(T.SUCCESS).move_to([r.get_x(), 0.2 + hh / 2, 0])
                        for r, hh in zip(lazy, even)], Transform(fav, label("balancing loss → even spread", size=22,
                                                                            color=T.SUCCESS).move_to(DOWN * 0.3)), run_time=0.9)
        self.clear()


class Trade(MLReel):
    def construct(self):
        h = heading("The catch")
        ex, el = experts(3.0)
        mem = SurroundingRectangle(ex, color=T.FAILURE, buff=0.15, corner_radius=0.1)
        ml = label("all experts sit in GPU memory", size=24, color=T.FAILURE).next_to(mem, DOWN, buff=0.15)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(ex), FadeIn(el), run_time=0.6)
            self.play(Create(mem), FadeIn(ml), run_time=0.6)
            self.until(0.6)
            s = VGroup(tag("saves compute", T.SUCCESS, 26), tag("not memory", T.FAILURE, 26)).arrange(RIGHT, buff=0.3).move_to(UP * 0.8)
            self.play(FadeIn(s), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Many experts per layer", T.NORMAL), ("Router picks top-2", T.PROGRESS),
                          ("Big total, small active", T.SUCCESS), ("Saves compute, not memory", T.FAILURE)],
                   "o2", "An MoE model runs fast. So why doesn't\nit save GPU memory?",
                   "Hallucinations: why they happen", 56)
