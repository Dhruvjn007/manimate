"""AI/ML Playlist #02: Linear Regression from scratch (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Meter, big_text, tag
from common.ml import MLReel, CodeBlock, plot_axes, series_badge

T.apply(vertical=True)

XS = [4, 5, 6, 6.5, 7.5, 8, 9, 10, 11, 12]
NOISE = [0.8, -1.2, 0.3, 1.5, -0.9, 0.6, -1.4, 0.2, 1.1, -0.7]
YS = [2 * x + 4 + n for x, n in zip(XS, NOISE)]


def make_axes():
    ax = plot_axes(x_range=(3, 13, 1), y_range=(0, 32, 4), width=6.2, height=4.6,
                   x_label="size (x100 sq ft)", y_label="rent (₹ thousand)", numbers=True)
    return ax.move_to(UP * 2.65 + RIGHT * 0.2)


def fit_line(ax, w, b, color=T.SUCCESS):
    """Line w*x+b clipped to the axes box (x in 3..13, y in 0..32)."""
    xs = [3.0, 13.0]
    if abs(w) > 1e-6:
        xs = [max(3.0, min((0 - b) / w, (32 - b) / w)), min(13.0, max((0 - b) / w, (32 - b) / w))]
    return Line(ax.c2p(xs[0], w * xs[0] + b), ax.c2p(xs[1], w * xs[1] + b), color=color, stroke_width=4)


def mse(w, b):
    return sum((w * x + b - y) ** 2 for x, y in zip(XS, YS)) / len(XS)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(2).move_to(UP * 4.9)
        ax = make_axes()
        dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.09, color=T.NORMAL) for x, y in zip(XS, YS)])
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Create(ax), run_time=0.8)
            self.until(0.3)
            self.play(FadeIn(dots[2], scale=0.5), run_time=0.3)
            self.play(Indicate(dots[2], color=T.PROGRESS), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(dots[7]), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for i, d in enumerate(dots) if i not in (2, 7)],
                                  lag_ratio=0.1), run_time=0.8)
        with self.voiceover("h2"):
            ql = DashedLine(ax.c2p(8.5, 0), ax.c2p(8.5, 30), color=T.PROGRESS, stroke_width=2)
            qq = label("850 sq ft → ?", size=26, color=T.PROGRESS).move_to(DOWN * 0.95)
            self.play(Create(ql), FadeIn(qq), run_time=0.6)
            self.until(0.4)
            line = Line(ax.c2p(3.5, 11), ax.c2p(12.5, 29), color=T.SUCCESS, stroke_width=4)
            self.play(Create(line), run_time=0.9)
            self.until(0.75)
            t = big_text("Linear Regression", T.SUCCESS, 40).move_to(DOWN * 1.6)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Fit(MLReel):
    def construct(self):
        ax = make_axes()
        dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.09, color=T.NORMAL) for x, y in zip(XS, YS)])
        w, b = ValueTracker(0.8), ValueTracker(10.0)
        line = always_redraw(lambda: fit_line(ax, w.get_value(), b.get_value()))
        eq = VGroup(Text("rent = ", font=T.FONT, font_size=36, color=T.FG),
                    Text("w", font=T.FONT, font_size=36, color=T.PROGRESS, weight="BOLD"),
                    Text(" · size + ", font=T.FONT, font_size=36, color=T.FG),
                    Text("b", font=T.FONT, font_size=36, color=T.NORMAL, weight="BOLD")).arrange(RIGHT, buff=0.08)
        eq.move_to(DOWN * 0.95)
        with self.voiceover("l1"):
            self.add(ax, dots)
            self.play(Create(line), Write(eq), run_time=0.8)
            self.until(0.4)
            wl = tag("w = slope", T.PROGRESS, 24).move_to(DOWN * 1.6 + LEFT * 1.5)
            self.play(FadeIn(wl), Indicate(eq[1], color=T.PROGRESS), run_time=0.5)
            self.play(w.animate.set_value(2.6), run_time=1.0)
            self.play(w.animate.set_value(1.4), run_time=0.8)
        with self.voiceover("l2"):
            bl = tag("b = intercept", T.NORMAL, 24).move_to(DOWN * 1.6 + RIGHT * 1.5)
            self.play(FadeIn(bl), Indicate(eq[3], color=T.NORMAL), run_time=0.5)
            self.play(b.animate.set_value(16), run_time=0.8)
            self.play(b.animate.set_value(2), run_time=0.8)
            self.until(0.6)
            self.play(w.animate.set_value(2.3), b.animate.set_value(6), run_time=0.8)
        with self.voiceover("l3"):
            self.play(FadeOut(wl), FadeOut(bl), run_time=0.3)
            goal = tag("find the best w and b", T.SUCCESS, 28).move_to(DOWN * 1.6)
            self.play(FadeIn(goal, shift=UP * 0.2), run_time=0.5)
            self.play(w.animate.set_value(2.0), b.animate.set_value(4.1), run_time=1.0)
        self.clear()


class Error(MLReel):
    def construct(self):
        ax = make_axes()
        dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.09, color=T.NORMAL) for x, y in zip(XS, YS)])
        w, b = ValueTracker(0.9), ValueTracker(14.0)
        line = always_redraw(lambda: fit_line(ax, w.get_value(), b.get_value()))
        res = always_redraw(lambda: VGroup(*[Line(ax.c2p(x, y), ax.c2p(x, w.get_value() * x + b.get_value()),
                                                  color=T.FAILURE, stroke_width=3) for x, y in zip(XS, YS)]))
        self.add(ax, dots, line)
        with self.voiceover("e1"):
            self.until(0.4)
            self.play(Create(res), run_time=0.8)
            gap = tag("red lines = errors", T.FAILURE, 24).move_to(DOWN * 1.55)
            self.play(FadeIn(gap), run_time=0.4)
        f = Text("MSE = average( error² )", font=T.FONT, font_size=34, color=T.FG).move_to(DOWN * 0.85)
        meter = Meter("MSE", width=3.4, frac=min(1, mse(0.9, 14) / 40)).move_to(DOWN * 1.55)
        with self.voiceover("e2"):
            self.play(Write(f), FadeOut(gap), run_time=0.8)
            self.until(0.6)
            self.play(FadeIn(meter), run_time=0.4)
        with self.voiceover("e3"):
            for wv, bv in [(1.3, 10.5), (1.65, 7.3), (1.85, 5.4), (2.0, 4.1)]:
                frac = min(1, mse(wv, bv) / 40)
                self.play(w.animate.set_value(wv), b.animate.set_value(bv), meter.set(frac), run_time=0.7)
        self.clear()


CODE = """import numpy as np
w, b, lr = 0.0, 0.0, 0.01
for step in range(1000):
    pred = w * x + b
    err = pred - y
    w -= lr * 2 * (err * x).mean()
    b -= lr * 2 * err.mean()"""


class Code(MLReel):
    def construct(self):
        h = heading("From scratch")
        code = CodeBlock(CODE, size=24, title="linreg.py").move_to(UP * 2.6)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code.frame), FadeIn(code.title), run_time=0.5)
            self.play(Write(code.lines[:2]), run_time=0.8)
            self.play(code.focus(1), run_time=0.4)
        with self.voiceover("c2"):
            self.play(Write(code.lines[2:5]), run_time=0.8)
            self.play(code.focus([3, 4]), run_time=0.4)
        with self.voiceover("c3"):
            self.play(Write(code.lines[5:]), run_time=0.7)
            self.play(code.focus([5, 6], T.SUCCESS), run_time=0.4)
            g = tag("gradients: which way, how much", T.SUCCESS, 24).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(g), run_time=0.4)
            self.until(0.75)
            self.play(code.focus(2), run_time=0.4)
        with self.voiceover("c4"):
            self.play(FadeOut(g), code.unfocus(), run_time=0.3)
            out = VGroup(Text("w = 20 per sq ft,  b = ₹4,000", font=T.FONT, font_size=28, color=T.FG),
                         Text("850 sq ft → ₹21,000", font=T.FONT, font_size=36, color=T.SUCCESS, weight="BOLD"))
            out.arrange(DOWN, buff=0.25).next_to(code, DOWN, buff=0.4)
            self.play(FadeIn(out[0]), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(out[1], scale=0.9), run_time=0.6)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Line = w · x + b", T.NORMAL), ("MSE scores the fit", T.FAILURE),
                          ("Small steps lower the error", T.SUCCESS)],
                   "o2", "If the model learned a negative w,\nwhat does it say about rent vs size?",
                   "Loss functions: MSE, MAE, cross-entropy", 3)
