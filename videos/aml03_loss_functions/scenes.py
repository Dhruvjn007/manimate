"""AI/ML Playlist #03: Loss functions: MSE, MAE, cross-entropy (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math
from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Table, big_text, tag
from common.ml import MLReel, plot_axes, series_badge

T.apply(vertical=True)


def num(v, color=T.FG, size=34):
    return Text(str(v), font=T.FONT, font_size=size, color=color)


def bars(vals, color, scale, width=0.7, maxh=3.0):
    g = VGroup()
    for v in vals:
        h = min(maxh, max(0.02, v * scale))
        r = Rectangle(width=width, height=h, stroke_width=0, fill_color=color, fill_opacity=0.8)
        g.add(r)
    g.arrange(RIGHT, buff=0.35, aligned_edge=DOWN)
    return g


class Hook(MLReel):
    def construct(self):
        badge = series_badge(3).move_to(UP * 4.9)
        pred = tag("Predicted: 30 min", T.NORMAL, 30).move_to(UP * 3.8)
        real = tag("Actual: 45 min", T.FAILURE, 30).move_to(UP * 2.9)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(pred, shift=UP * 0.2), run_time=0.6)
            self.until(0.45)
            self.play(FadeIn(real, shift=UP * 0.2), run_time=0.5)
            self.until(0.8)
            q = big_text("How wrong?", T.PROGRESS, 44).move_to(UP * 1.7)
            self.play(Write(q), run_time=0.5)
        with self.voiceover("h2"):
            self.play(FadeOut(q), run_time=0.3)
            loss = VGroup(label("loss =", size=40), num("15", T.FAILURE, 60)).arrange(RIGHT, buff=0.25).move_to(UP * 1.7)
            self.until(0.3)
            self.play(FadeIn(loss, scale=0.9), run_time=0.6)
            self.until(0.7)
            arrow = Arrow(UP * 0.8, DOWN * 0.6, color=T.SUCCESS, stroke_width=6)
            t = label("training pushes it down", size=28, color=T.SUCCESS).next_to(arrow, DOWN, buff=0.15)
            self.play(GrowArrow(arrow), FadeIn(t), run_time=0.6)
        self.clear()


ERR = [2, 3, 10]


class MSE(MLReel):
    def construct(self):
        h = heading("1. Mean Squared Error")
        f = Text("MSE = avg( error² )", font=T.FONT, font_size=36, color=T.FG).move_to(UP * 3.9)
        errs = VGroup(*[num(e, T.NORMAL, 40) for e in ERR]).arrange(RIGHT, buff=1.2).move_to(UP * 2.9)
        base = Line(LEFT * 3, RIGHT * 3, color=T.MUTED).move_to(DOWN * 0.6)
        b = VGroup(*[Rectangle(width=0.9, height=max(0.06, e * e * 0.02), stroke_width=0, fill_color=T.FAILURE,
                               fill_opacity=0.8) for e in ERR])
        for r, e in zip(b, errs):
            r.move_to([e.get_x(), 0, 0]).align_to(base, DOWN)
        sq = VGroup(*[num(e * e, T.FAILURE, 40).next_to(r, UP, buff=0.1) for e, r in zip(ERR, b)])
        with self.voiceover("m1"):
            self.play(Write(h), run_time=0.5)
            self.play(Write(f), run_time=0.8)
        with self.voiceover("m2"):
            el = label("errors", size=22, color=T.MUTED).next_to(errs, LEFT, buff=0.3)
            self.play(FadeIn(errs), FadeIn(el), run_time=0.5)
            self.play(Create(base), run_time=0.2)
            self.play(*[GrowFromEdge(r, DOWN) for r in b], *[FadeIn(s) for s in sq], run_time=1.0)
            self.until(0.6)
            self.play(Indicate(sq[2], color=T.FAILURE, scale_factor=1.4), run_time=0.8)
            t = tag("big mistakes hurt a lot", T.FAILURE, 26).move_to(DOWN * 1.4)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class MAE(MLReel):
    def construct(self):
        h = heading("2. Mean Absolute Error")
        f = Text("MAE = avg( |error| )", font=T.FONT, font_size=36, color=T.FG).move_to(UP * 3.9)
        calc = Text("(2 + 3 + 10) / 3 = 5", font=T.FONT, font_size=34, color=T.SUCCESS).move_to(UP * 3.0)
        with self.voiceover("a1"):
            self.play(Write(h), Write(f), run_time=0.8)
            self.until(0.55)
            self.play(Write(calc), run_time=0.8)
        tb = Table(["", "normal", "+ 1 hr late"], [["MSE", "38", "928"], ["MAE", "5", "19"]],
                   col_w=[1.4, 2.0, 2.4], row_h=0.75, size=28).move_to(UP * 1.4)
        with self.voiceover("a2"):
            self.play(FadeIn(tb.rows[0]), FadeIn(VGroup(tb.cells[1][0], tb.cells[1][1], tb.cells[2][0],
                                                        tb.cells[2][1])), run_time=0.6)
            self.until(0.25)
            self.play(FadeIn(tb.cells[1][2]), FadeIn(tb.cells[2][2]), run_time=0.5)
            self.until(0.45)
            self.play(tb.highlight(1, T.FAILURE), run_time=0.5)
            self.until(0.8)
            self.play(tb.highlight(2, T.SUCCESS), run_time=0.5)
        self.clear()
        ax = plot_axes(x_range=(-3, 3, 1), y_range=(0, 9, 3), width=6.0, height=4.4, x_label="error",
                       y_label="loss").move_to(UP * 2.4)
        sqc = ax.plot(lambda x: x * x, x_range=[-3, 3], color=T.FAILURE, stroke_width=5)
        abc = ax.plot(lambda x: abs(x), x_range=[-3, 3], color=T.SUCCESS, stroke_width=5)
        with self.voiceover("a3"):
            self.play(Create(ax), run_time=0.5)
            self.play(Create(sqc), run_time=0.9)
            l1 = tag("MSE: bowl", T.FAILURE, 26).move_to(DOWN * 0.8 + LEFT * 1.5)
            self.play(FadeIn(l1), run_time=0.3)
            self.until(0.6)
            self.play(Create(abc), run_time=0.9)
            l2 = tag("MAE: V shape", T.SUCCESS, 26).move_to(DOWN * 0.8 + RIGHT * 1.5)
            self.play(FadeIn(l2), run_time=0.3)
        self.clear()


class CrossEntropy(MLReel):
    def construct(self):
        h = heading("3. Cross-entropy")
        photo = RoundedRectangle(width=2.0, height=1.6, corner_radius=0.15, stroke_color=T.FG, stroke_width=2,
                                 fill_color=T.PANEL, fill_opacity=1).move_to(UP * 3.5 + LEFT * 2.2)
        cat = label("cat photo", size=24).move_to(photo)
        probs = VGroup(*[VGroup(label(n, size=26).set_width(0.9), Rectangle(width=2.8 * p, height=0.35, stroke_width=0,
                                                                         fill_color=c, fill_opacity=0.85),
                                label(f"{int(p * 100)}%", size=24))
                         for n, p, c in (("cat", 0.9, T.SUCCESS), ("dog", 0.1, T.FAILURE))])
        for r in probs:
            r[1].next_to(r[0], RIGHT, buff=0.2)
            r[2].next_to(r[1], RIGHT, buff=0.15)
        probs.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(UP * 3.5 + RIGHT * 1.3)
        with self.voiceover("x1"):
            self.play(Write(h), FadeIn(photo), FadeIn(cat), run_time=0.7)
            self.until(0.6)
            self.play(*[FadeIn(r[0]) for r in probs], *[GrowFromEdge(r[1], LEFT) for r in probs],
                      *[FadeIn(r[2]) for r in probs], run_time=0.8)
        ax = plot_axes(x_range=(0, 1, 0.2), y_range=(0, 4, 1), width=5.6, height=2.9,
                       x_label="probability on the right answer", y_label="loss").move_to(UP * 0.7 + RIGHT * 0.2)
        curve = ax.plot(lambda p: -math.log(p), x_range=[0.02, 1], color=T.PROGRESS, stroke_width=5)
        f = Text("loss = − log(p)", font=T.FONT, font_size=30, color=T.PROGRESS).move_to(ax.c2p(0.62, 3.0))
        with self.voiceover("x2"):
            self.play(Create(ax), Create(curve), FadeIn(f), run_time=1.0)
            self.until(0.55)
            d = Dot(ax.c2p(0.9, -math.log(0.9)), radius=0.12, color=T.SUCCESS)
            dl = label("0.9 → 0.1", size=24, color=T.SUCCESS).next_to(d, UP, buff=0.15)
            self.play(FadeIn(d, scale=0.5), FadeIn(dl), run_time=0.5)
        with self.voiceover("x3"):
            d2 = Dot(ax.c2p(0.1, -math.log(0.1)), radius=0.12, color=T.FAILURE)
            dl2 = label("0.1 → 2.3", size=24, color=T.FAILURE).next_to(d2, RIGHT, buff=0.2)
            self.play(FadeIn(d2, scale=0.5), FadeIn(dl2), run_time=0.5)
            self.until(0.5)
            t = tag("confident + wrong = huge loss", T.FAILURE, 26).move_to(DOWN * 1.5)
            self.play(FadeIn(t, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Which(MLReel):
    def construct(self):
        h = heading("Which one?")
        tb = Table(["predicting", "use"], [["a number", "MSE"], ["number + outliers", "MAE"],
                                           ["a class", "cross-entropy"]],
                   col_w=[3.9, 3.2], row_h=1.0, size=34).move_to(UP * 2.4)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(tb.rows[0]), run_time=0.5)
            for i, frac in enumerate((0.1, 0.4, 0.7)):
                self.until(frac)
                self.play(FadeIn(tb.rows[i + 1], shift=UP * 0.1), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Loss = how wrong, as a number", T.NORMAL), ("MSE: punishes big errors", T.FAILURE),
                          ("MAE: calm with outliers", T.SUCCESS), ("Cross-entropy: classes", T.PROGRESS)],
                   "o2", "Mumbai flat prices with a few\n₹100-crore penthouses: MSE or MAE?",
                   "Gradient descent, animated", 4)
