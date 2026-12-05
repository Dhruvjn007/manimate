"""AI/ML Playlist #12: Random Forest and bagging (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import random
from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import crowd, big_text, tag
from common.ml import MLReel, series_badge, tree_icon

T.apply(vertical=True)


def row_chip(i, color=T.NORMAL):
    r = RoundedRectangle(width=0.55, height=0.5, corner_radius=0.08, stroke_color=color, stroke_width=2,
                         fill_color=color, fill_opacity=0.25)
    return VGroup(r, Text(str(i), font=T.FONT, font_size=22, color=T.FG).move_to(r))


class Hook(MLReel):
    def construct(self):
        badge = series_badge(12).move_to(UP * 4.9)
        aud = crowd(60, 12, T.NORMAL, r=0.09, buff=0.16).move_to(UP * 3.3)
        rnd = random.Random(2)
        wrong = [i for i in range(60) if rnd.random() < 0.28]
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(aud, lag_ratio=0.01), run_time=0.8)
            self.until(0.55)
            self.play(Indicate(aud[wrong[0]], color=T.FAILURE, scale_factor=2.0), aud[wrong[0]].animate.set_color(T.FAILURE),
                      run_time=0.6)
        bars = VGroup(*[VGroup(Rectangle(width=0.9, height=h, stroke_width=0, fill_color=c, fill_opacity=0.85),
                               label(n, size=24)).arrange(DOWN, buff=0.1)
                        for n, h, c in (("A", 0.4, T.MUTED), ("B", 2.2, T.SUCCESS), ("C", 0.5, T.MUTED), ("D", 0.3, T.MUTED))])
        bars.arrange(RIGHT, buff=0.4, aligned_edge=DOWN).move_to(UP * 0.9)
        with self.voiceover("h2"):
            self.play(*[aud[i].animate.set_color(T.FAILURE) for i in wrong[1:]],
                      *[aud[i].animate.set_color(T.SUCCESS) for i in range(60) if i not in wrong], run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), run_time=0.8)
            self.until(0.75)
            t = big_text("Random Forest", T.SUCCESS, 44).move_to(DOWN * 1.1)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Problem(MLReel):
    def construct(self):
        h = heading("One tree is unstable")
        a = tree_icon(T.NORMAL, 1.6).move_to(UP * 2.9 + LEFT * 1.8)
        b = tree_icon(T.PROGRESS, 1.6).move_to(UP * 2.9 + RIGHT * 1.8)
        b.nodes[4].set_opacity(0)
        b[0][3].set_opacity(0)
        la = label("data", size=24, color=T.MUTED).next_to(a, DOWN, buff=0.25)
        lb = label("data + 3 rows changed", size=24, color=T.MUTED).next_to(b, DOWN, buff=0.25)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(a), FadeIn(la), run_time=0.7)
            self.until(0.3)
            self.play(FadeIn(lb), TransformFromCopy(a, b), run_time=0.9)
            self.until(0.7)
            hv = tag("high variance", T.FAILURE, 28).move_to(UP * 0.5)
            self.play(FadeIn(hv, scale=0.9), run_time=0.4)
        self.clear()


class Bagging(MLReel):
    def construct(self):
        h = heading("Bagging")
        data = VGroup(*[row_chip(i) for i in range(1, 9)]).arrange(RIGHT, buff=0.1).move_to(UP * 4.0)
        dl = label("training rows", size=22, color=T.MUTED).next_to(data, DOWN, buff=0.12)
        samples = [[2, 2, 5, 7, 1, 8, 5, 3], [4, 6, 6, 1, 8, 8, 2, 7], [3, 1, 4, 4, 7, 5, 6, 6]]
        cols = [T.SUCCESS, T.PROGRESS, T.FAILURE]
        rows = VGroup()
        for s, c in zip(samples, cols):
            r = VGroup(*[row_chip(i, c) for i in s]).arrange(RIGHT, buff=0.06).scale(0.82)
            rows.add(r)
        rows.arrange(DOWN, buff=0.3).move_to(UP * 1.7 + LEFT * 0.75)
        trees = VGroup(*[tree_icon(c, 0.55).next_to(r, RIGHT, buff=0.4) for r, c in zip(rows, cols)])
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(data), FadeIn(dl), run_time=0.6)
            self.until(0.5)
            for k, i in enumerate(samples[0]):
                self.play(TransformFromCopy(data[i - 1], rows[0][k]), run_time=0.18)
            self.play(FadeIn(trees[0]), run_time=0.3)
        with self.voiceover("b2"):
            dup = SurroundingRectangle(VGroup(rows[0][0], rows[0][1]), color=T.FG, buff=0.05, corner_radius=0.06)
            tw = label("picked twice", size=20, color=T.FG).next_to(dup, UP, buff=0.05)
            self.play(Create(dup), FadeIn(tw), run_time=0.5)
            self.until(0.2)
            self.play(FadeOut(dup), FadeOut(tw), FadeIn(rows[1:], lag_ratio=0.1), FadeIn(trees[1:]), run_time=0.9)
            self.until(0.6)
            name = VGroup(label("Bootstrap", size=34, color=T.PROGRESS), label("+", size=34),
                          label("AGGregating", size=34, color=T.SUCCESS)).arrange(RIGHT, buff=0.2)
            name.move_to(DOWN * 0.6)
            self.play(Write(name), run_time=0.8)
        self.clear()


class Features(MLReel):
    def construct(self):
        h = heading("Random features too")
        feats = ["income", "age", "city", "loans", "job", "EMIs"]
        chips = VGroup(*[tag(f, T.NORMAL, 24) for f in feats]).arrange_in_grid(2, 3, buff=0.2).move_to(UP * 3.6)
        picks = [[0, 3], [1, 4], [2, 5]]
        cols = [T.SUCCESS, T.PROGRESS, T.FAILURE]
        trees = VGroup(*[tree_icon(c, 0.7) for c in cols]).arrange(RIGHT, buff=1.0).move_to(UP * 1.0)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(chips), run_time=0.6)
            self.play(FadeIn(trees), run_time=0.4)
            for t, p, c in zip(trees, picks, cols):
                lines = VGroup(*[Line(chips[i].get_bottom(), t.get_top(), color=c, stroke_width=2) for i in p])
                self.play(Create(lines), *[chips[i].animate.set_color(c) for i in p], run_time=0.5)
                self.play(FadeOut(lines), *[chips[i].animate.set_color(T.NORMAL) for i in p], run_time=0.3)
            self.until(0.75)
            t = tag("trees stop looking alike", T.SUCCESS, 26).move_to(DOWN * 0.5)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Vote(MLReel):
    def construct(self):
        h = heading("The forest votes")
        cols = [T.SUCCESS] * 7 + [T.FAILURE] * 2
        rnd = random.Random(5)
        rnd.shuffle(cols)
        forest = VGroup(*[tree_icon(T.MUTED, 0.5) for _ in cols]).arrange_in_grid(3, 3, buff=(0.6, 0.35))
        forest.move_to(UP * 3.0)
        with self.voiceover("v1"):
            self.play(Write(h), FadeIn(forest, lag_ratio=0.05), run_time=0.8)
            self.until(0.2)
            self.play(*[t.animate.set_color(c) for t, c in zip(forest, cols)], run_time=0.8)
            res = VGroup(tag("approve: 7", T.SUCCESS, 28), tag("reject: 2", T.FAILURE, 28)).arrange(RIGHT, buff=0.4)
            res.move_to(UP * 0.8)
            self.play(FadeIn(res), run_time=0.4)
            self.until(0.35)
            ans = tag("Forest says: approve", T.SUCCESS, 30).move_to(DOWN * 0.1)
            self.play(FadeIn(ans, scale=0.9), run_time=0.4)
            self.until(0.55)
            reg = label("for numbers: average", size=24, color=T.MUTED).next_to(ans, DOWN, buff=0.2)
            self.play(FadeIn(reg), run_time=0.3)
        with self.voiceover("v2"):
            self.play(FadeOut(VGroup(res, ans, reg)), run_time=0.3)
            bon = VGroup(tag("Out-of-bag score: free validation", T.PROGRESS, 24),
                         tag("Feature importance", T.NORMAL, 24)).arrange(DOWN, buff=0.2).move_to(UP * 0.7)
            self.play(FadeIn(bon[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(bon[1], shift=UP * 0.2), run_time=0.5)
            imp = VGroup()
            for name, w in (("income", 2.6), ("EMIs", 1.8), ("age", 0.9)):
                bar = Rectangle(width=w, height=0.3, stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.8)
                bar.move_to(RIGHT * (w / 2 - 0.6))
                imp.add(VGroup(label(name, size=24).next_to(bar, LEFT, buff=0.2).align_to(LEFT * 0.8, RIGHT), bar))
            imp.arrange(DOWN, buff=0.15)
            for r in imp:
                r[1].align_to(LEFT * 0.6, LEFT)
                r[0].next_to(LEFT * 0.6, LEFT, buff=0.2)
            imp.next_to(bon, DOWN, buff=0.3)
            self.play(LaggedStart(*[GrowFromEdge(r, LEFT) for r in imp], lag_ratio=0.2), run_time=0.7)
        self.clear()


class Trade(MLReel):
    def construct(self):
        h = heading("Trade-off")
        cons = VGroup(tag("slower: hundreds of trees", T.FAILURE, 26), tag("harder to explain", T.FAILURE, 26))
        pros = VGroup(tag("stable, accurate", T.SUCCESS, 26), tag("great first model for tables", T.SUCCESS, 26))
        cons.arrange(DOWN, buff=0.2).move_to(UP * 3.5)
        pros.arrange(DOWN, buff=0.2).move_to(UP * 1.6)
        with self.voiceover("t1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(cons[0]), run_time=0.4)
            self.until(0.25)
            self.play(FadeIn(cons[1]), run_time=0.4)
            self.until(0.55)
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in pros], lag_ratio=0.4), run_time=0.9)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Bootstrap the rows", T.PROGRESS), ("Random features per split", T.NORMAL),
                          ("Many trees vote", T.SUCCESS)],
                   "o2", "If every tree used all the features,\nwhat would go wrong?",
                   "Gradient Boosting and XGBoost", 13)
