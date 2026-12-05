"""AI/ML Playlist #11: Decision Trees: entropy and information gain (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import Meter, varrow, big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

# 10 evenings: (exam, weather, played)
DAYS = [(1, "S", 0), (1, "R", 0), (1, "O", 0), (1, "S", 0), (0, "S", 1), (0, "S", 1), (0, "R", 1), (0, "R", 0),
        (0, "O", 1), (0, "O", 1)]


def evening(played, size=0.42):
    c = T.SUCCESS if played else T.FAILURE
    sq = RoundedRectangle(width=size, height=size, corner_radius=0.08, stroke_color=c, stroke_width=3, fill_color=c,
                          fill_opacity=0.35)
    return sq


def node(text, color=T.NORMAL, w=2.6):
    return Step(text, width=w, height=0.7, size=24, color=color)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(11).move_to(UP * 4.9)
        q0 = node("Exam tomorrow?", T.NORMAL, 3.0).move_to(UP * 3.9)
        no1 = node("No cricket", T.FAILURE, 2.4).move_to(UP * 2.3 + LEFT * 1.9)
        q1 = node("Raining?", T.NORMAL, 2.4).move_to(UP * 2.3 + RIGHT * 1.9)
        no2 = node("No cricket", T.FAILURE, 2.4).move_to(UP * 0.7 + LEFT * 0.2)
        yes = node("Cricket!", T.SUCCESS, 2.0).move_to(UP * 0.7 + RIGHT * 2.5)
        a1, a2 = varrow(q0, no1, start=q0.get_bottom(), end=no1.get_top()), varrow(q0, q1, start=q0.get_bottom(), end=q1.get_top())
        a3, a4 = varrow(q1, no2, start=q1.get_bottom(), end=no2.get_top()), varrow(q1, yes, start=q1.get_bottom(), end=yes.get_top())
        ls = VGroup(label("yes", size=20, color=T.MUTED).next_to(a1, LEFT, buff=0.05),
                    label("no", size=20, color=T.MUTED).next_to(a2, RIGHT, buff=0.05),
                    label("yes", size=20, color=T.MUTED).next_to(a3, LEFT, buff=0.05),
                    label("no", size=20, color=T.MUTED).next_to(a4, RIGHT, buff=0.05))
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(q0), run_time=0.5)
            self.until(0.4)
            self.play(GrowArrow(a1), FadeIn(no1), FadeIn(ls[0]), run_time=0.5)
            self.until(0.7)
            self.play(GrowArrow(a2), FadeIn(q1), FadeIn(ls[1]), run_time=0.5)
            self.play(GrowArrow(a3), GrowArrow(a4), FadeIn(no2), FadeIn(yes), FadeIn(ls[2:]), run_time=0.6)
        with self.voiceover("h2"):
            t = big_text("Decision Tree", T.SUCCESS, 44).move_to(DOWN * 0.6)
            self.play(Write(t), run_time=0.6)
            self.until(0.6)
            q = tag("which question first?", T.PROGRESS, 28).move_to(DOWN * 1.5)
            self.play(FadeIn(q), Circumscribe(q0, color=T.PROGRESS), run_time=0.8)
        self.clear()


class Entropy(MLReel):
    def construct(self):
        h = heading("Entropy = how mixed")
        days = VGroup(*[evening(p) for _, _, p in DAYS]).arrange(RIGHT, buff=0.12).move_to(UP * 3.8)
        leg = VGroup(tag("played", T.SUCCESS, 22), tag("skipped", T.FAILURE, 22)).arrange(RIGHT, buff=0.3)
        leg.next_to(days, DOWN, buff=0.25)
        with self.voiceover("e1"):
            self.play(Write(h), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in days], lag_ratio=0.08), FadeIn(leg), run_time=1.0)
            self.until(0.6)
            m = Meter("entropy", width=3.4, frac=1.0, color=T.FAILURE).move_to(UP * 2.0 + RIGHT * 0.5)
            v = label("1.0", size=26, color=T.FAILURE).next_to(m, RIGHT, buff=0.2)
            self.play(FadeIn(m), FadeIn(v), run_time=0.5)
        f = Text("H = − Σ p · log₂ p", font=T.FONT, font_size=34, color=T.FG).move_to(UP * 0.9)
        pure = VGroup(*[evening(0, 0.34) for _ in range(4)]).arrange(RIGHT, buff=0.08)
        mix = VGroup(*[evening(i % 2, 0.34) for i in range(4)]).arrange(RIGHT, buff=0.08)
        ex = VGroup(VGroup(pure, label("H = 0", size=26, color=T.SUCCESS)).arrange(DOWN, buff=0.15),
                    VGroup(mix, label("H = 1", size=26, color=T.FAILURE)).arrange(DOWN, buff=0.15)).arrange(RIGHT, buff=1.2)
        ex.move_to(DOWN * 0.6)
        with self.voiceover("e2"):
            self.play(Write(f), run_time=0.7)
            self.until(0.3)
            self.play(FadeIn(ex[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(ex[1], shift=UP * 0.2), run_time=0.5)
        self.clear()


class Gain(MLReel):
    def construct(self):
        h = heading("Information gain")
        root = VGroup(*[evening(p, 0.34) for _, _, p in DAYS]).arrange(RIGHT, buff=0.08).move_to(UP * 4.1)
        q = tag("Exam tomorrow?", T.NORMAL, 24).next_to(root, DOWN, buff=0.2)
        yes = VGroup(*[evening(p, 0.34) for e, _, p in DAYS if e]).arrange(RIGHT, buff=0.08)
        no = VGroup(*[evening(p, 0.34) for e, _, p in DAYS if not e]).arrange(RIGHT, buff=0.08)
        yes.move_to(UP * 2.3 + LEFT * 1.8)
        no.move_to(UP * 2.3 + RIGHT * 1.6)
        hy = label("H = 0", size=24, color=T.SUCCESS).next_to(yes, DOWN, buff=0.15)
        hn = label("H = 0.65", size=24, color=T.PROGRESS).next_to(no, DOWN, buff=0.15)
        ly = label("yes (4)", size=20, color=T.MUTED).next_to(yes, UP, buff=0.1)
        ln = label("no (6)", size=20, color=T.MUTED).next_to(no, UP, buff=0.1)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(root), run_time=0.5)
            self.play(FadeIn(q), run_time=0.3)
            self.until(0.15)
            self.play(TransformFromCopy(VGroup(*[root[i] for i in range(4)]), yes), FadeIn(ly), run_time=0.7)
            self.until(0.3)
            self.play(FadeIn(hy), run_time=0.3)
            self.until(0.5)
            self.play(TransformFromCopy(VGroup(*[root[i] for i in range(4, 10)]), no), FadeIn(ln), run_time=0.7)
            self.until(0.8)
            self.play(FadeIn(hn), run_time=0.3)
        calc = VGroup(Text("after split: 0.4×0 + 0.6×0.65 = 0.39", font=T.FONT, font_size=28, color=T.FG),
                      Text("gain = 1 − 0.39 = 0.61", font=T.FONT, font_size=34, color=T.SUCCESS, weight="BOLD"))
        calc.arrange(DOWN, buff=0.25).move_to(UP * 0.5)
        with self.voiceover("g2"):
            self.play(Write(calc[0]), run_time=0.9)
            self.until(0.5)
            self.play(Write(calc[1]), run_time=0.7)
        cmp = VGroup(VGroup(label("exam?", size=26), Rectangle(width=4.0 * 0.61 / 0.61, height=0.35, stroke_width=0,
                                                               fill_color=T.SUCCESS, fill_opacity=0.85),
                            label("0.61", size=24)),
                     VGroup(label("weather?", size=26), Rectangle(width=4.0 * 0.05 / 0.61, height=0.35, stroke_width=0,
                                                                  fill_color=T.MUTED, fill_opacity=0.85),
                            label("0.05", size=24)))
        for r in cmp:
            r[0].set_width(r[0].width)
            r[1].move_to(LEFT * 0.4, aligned_edge=LEFT)
            r[0].next_to(r[1], LEFT, buff=0.2)
            r[2].next_to(r[1], RIGHT, buff=0.15)
        cmp.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(DOWN * 1.1)
        cmp.shift(RIGHT * (0 - cmp.get_center()[0]))
        with self.voiceover("g3"):
            self.play(FadeIn(cmp[1]), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(cmp[0]), run_time=0.5)
            self.play(Indicate(cmp[0], color=T.SUCCESS), run_time=0.6)
        self.clear()


class Grow(MLReel):
    def construct(self):
        h = heading("Grow, then stop")
        levels = [[(0, 4.0)], [(-1.8, 2.6), (1.8, 2.6)], [(-0.1, 1.2), (2.4, 1.2)]]
        names = [["Exam?"], ["Skip", "Weather?"], ["Rain: skip", "Play"]]
        cols = [[T.NORMAL], [T.FAILURE, T.NORMAL], [T.FAILURE, T.SUCCESS]]
        nodes = []
        for lv, nm, cl in zip(levels, names, cols):
            nodes.append([node(n, c, 2.2).move_to(RIGHT * x + UP * y) for (x, y), n, c in zip(lv, nm, cl)])
        edges = [varrow(nodes[0][0], nodes[1][i], start=nodes[0][0].get_bottom(), end=nodes[1][i].get_top())
                 for i in range(2)]
        edges += [varrow(nodes[1][1], nodes[2][i], start=nodes[1][1].get_bottom(), end=nodes[2][i].get_top())
                  for i in range(2)]
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(nodes[0][0]), run_time=0.5)
            self.play(*[GrowArrow(e) for e in edges[:2]], *[FadeIn(n) for n in nodes[1]], run_time=0.6)
            self.until(0.4)
            self.play(*[GrowArrow(e) for e in edges[2:]], *[FadeIn(n) for n in nodes[2]], run_time=0.6)
            pure = tag("stop when groups are pure", T.SUCCESS, 24).move_to(DOWN * 0.0)
            self.until(0.65)
            self.play(FadeIn(pure), run_time=0.4)
        with self.voiceover("t2"):
            deep = VGroup(*[Step(t, width=2.3, height=0.55, size=18, color=T.FAILURE)
                            for t in ("Wore blue?", "Tuesday?", "Ate samosa?")]).arrange(DOWN, buff=0.12)
            deep.next_to(nodes[2][1], DOWN, buff=0.25)
            self.play(FadeOut(pure), LaggedStart(*[FadeIn(d, shift=DOWN * 0.1) for d in deep], lag_ratio=0.3),
                      run_time=0.9)
            mem = tag("memorising → overfit", T.FAILURE, 24).move_to(DOWN * 0.6 + LEFT * 1.8)
            self.play(FadeIn(mem), run_time=0.3)
            self.until(0.65)
            self.play(FadeOut(deep), run_time=0.4)
            fix = VGroup(tag("max_depth", T.SUCCESS, 24), tag("pruning", T.SUCCESS, 24)).arrange(RIGHT, buff=0.3)
            fix.move_to(DOWN * 1.5)
            self.play(FadeIn(fix, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Tree of yes/no questions", T.NORMAL), ("Entropy = how mixed", T.PROGRESS),
                          ("Split with the biggest gain", T.SUCCESS), ("Limit depth to avoid overfit", T.FAILURE)],
                   "o2", "Splitting on customer ID gives\nperfect gain. Why is it useless?",
                   "Random Forest and bagging", 12)
