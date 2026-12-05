"""AI/ML Playlist #05: Logistic Regression and the sigmoid (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math
from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, plot_axes, series_badge

T.apply(vertical=True)


def sig(z):
    return 1 / (1 + math.exp(-z))


class Hook(MLReel):
    def construct(self):
        badge = series_badge(5).move_to(UP * 4.9)
        q = big_text("Repay or default?", T.FG, 44).move_to(UP * 3.9)
        opts = VGroup(tag("Repay = 0", T.SUCCESS, 30), tag("Default = 1", T.FAILURE, 30)).arrange(RIGHT, buff=0.5)
        opts.move_to(UP * 2.8)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Write(q), run_time=0.8)
            self.until(0.6)
            self.play(FadeIn(opts, shift=UP * 0.2), run_time=0.5)
        bad = VGroup(tag("1.7 ?", T.FAILURE, 32), tag("−0.4 ?", T.FAILURE, 32)).arrange(RIGHT, buff=0.6).move_to(UP * 1.4)
        lin = label("linear regression says:", size=26, color=T.MUTED).next_to(bad, UP, buff=0.2)
        with self.voiceover("h2"):
            self.play(FadeIn(lin), FadeIn(bad, shift=UP * 0.2), run_time=0.6)
            self.until(0.4)
            self.play(Wiggle(bad), run_time=0.7)
            self.until(0.7)
            need = tag("need: always between 0 and 1", T.SUCCESS, 28).move_to(DOWN * 0.2)
            self.play(FadeIn(need, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Sigmoid(MLReel):
    def construct(self):
        h = heading("The sigmoid")
        ax = plot_axes(x_range=(-6, 6, 2), y_range=(0, 1, 0.5), width=6.4, height=3.4, x_label="input z",
                       numbers=True).move_to(UP * 2.5)
        curve = ax.plot(sig, x_range=[-6, 6], color=T.SUCCESS, stroke_width=5)
        f = Text("σ(z) = 1 / (1 + e^−z)", font=T.FONT, font_size=34, color=T.FG).move_to(UP * 0.1)
        with self.voiceover("s1"):
            self.play(Write(h), Create(ax), run_time=0.8)
            self.until(0.35)
            self.play(Create(curve), run_time=1.2)
            self.play(Write(f), run_time=0.7)
        with self.voiceover("s2"):
            for i, (z, frac) in enumerate(((-4, 0.0), (0, 0.4), (4, 0.65))):
                self.until(frac)
                d = Dot(ax.c2p(z, sig(z)), radius=0.12, color=T.PROGRESS)
                t = label(f"{sig(z):.2f}", size=24, color=T.PROGRESS).next_to(d, UP if z < 0 else (LEFT if z == 0 else DOWN), buff=0.15)
                self.play(FadeIn(d, scale=0.5), FadeIn(t), run_time=0.4)
        with self.voiceover("s3"):
            self.play(FadeOut(f), run_time=0.3)
            steps = VGroup(tag("z = w·x + b", T.NORMAL, 28), tag("p = σ(z)", T.SUCCESS, 28)).arrange(RIGHT, buff=0.7)
            steps.move_to(DOWN * 0.3)
            arr = Arrow(steps[0].get_right(), steps[1].get_left(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE)
            self.until(0.3)
            self.play(FadeIn(steps[0]), run_time=0.4)
            self.until(0.65)
            self.play(GrowArrow(arr), FadeIn(steps[1]), run_time=0.5)
            out = label("probability", size=24, color=T.SUCCESS).next_to(steps[1], DOWN, buff=0.15)
            self.play(FadeIn(out), run_time=0.3)
        self.clear()


REPAID = [0, 0, 1, 0, 1, 2, 1, 2, 3, 2]
DEFAULT = [3, 4, 5, 4, 6, 5, 7, 6, 3.5, 7]


class Decide(MLReel):
    def construct(self):
        ax = plot_axes(x_range=(0, 8, 1), y_range=(0, 1, 0.5), width=6.4, height=3.6, x_label="missed EMIs",
                       numbers=True).move_to(UP * 2.4)
        yes = VGroup(*[Dot(ax.c2p(x, 1), radius=0.1, color=T.FAILURE) for x in DEFAULT])
        no = VGroup(*[Dot(ax.c2p(x, 0), radius=0.1, color=T.SUCCESS) for x in REPAID])
        for i, d in enumerate(yes):
            d.shift(UP * 0.08 * (i % 2))
        for i, d in enumerate(no):
            d.shift(DOWN * 0.08 * (i % 2))
        leg = VGroup(tag("defaulted", T.FAILURE, 22), tag("repaid", T.SUCCESS, 22)).arrange(RIGHT, buff=0.3)
        leg.move_to(DOWN * 0.3)
        with self.voiceover("d1"):
            self.play(Create(ax), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(leg), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in yes], lag_ratio=0.08), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in no], lag_ratio=0.08), run_time=0.8)
        curve = ax.plot(lambda x: sig(1.8 * (x - 3.2)), x_range=[0, 8], color=T.PROGRESS, stroke_width=5)
        with self.voiceover("d2"):
            self.play(Create(curve), run_time=1.2)
            self.until(0.45)
            p = sig(1.8 * (4 - 3.2))
            v = DashedLine(ax.c2p(4, 0), ax.c2p(4, p), color=T.FG, stroke_width=2)
            d = Dot(ax.c2p(4, p), radius=0.13, color=T.FG)
            t = label(f"{p * 100:.0f}% default", size=24, color=T.FG).next_to(d, RIGHT, buff=0.15)
            self.play(Create(v), FadeIn(d), FadeIn(t), run_time=0.7)
        with self.voiceover("d3"):
            th = DashedLine(ax.c2p(0, 0.5), ax.c2p(8, 0.5), color=T.NORMAL, stroke_width=2)
            thl = label("threshold 0.5", size=22, color=T.NORMAL).next_to(ax.c2p(0, 0.5), UP, buff=0.1)
            thl.align_to(ax, LEFT).shift(RIGHT * 0.3)
            self.play(Create(th), FadeIn(thl), run_time=0.6)
            self.until(0.5)
            bd = Line(ax.c2p(3.2, -0.05), ax.c2p(3.2, 1.08), color=T.SUCCESS, stroke_width=4)
            bdl = tag("decision boundary", T.SUCCESS, 24).move_to(DOWN * 1.1)
            self.play(Create(bd), FadeIn(bdl), run_time=0.6)
        self.clear()


CODE = """def sigmoid(z):
    return 1 / (1 + np.exp(-z))

for step in range(1000):
    p = sigmoid(X @ w + b)
    w -= lr * X.T @ (p - y) / n
    b -= lr * (p - y).mean()"""


class Code(MLReel):
    def construct(self):
        h = heading("From scratch")
        code = CodeBlock(CODE, size=23, title="logreg.py").move_to(UP * 2.6)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(code.frame), FadeIn(code.title), run_time=0.5)
            refs = VGroup(tag("loss: cross-entropy (#03)", T.PROGRESS, 22),
                          tag("optimiser: gradient descent (#04)", T.NORMAL, 22)).arrange(DOWN, buff=0.15)
            refs.next_to(code, DOWN, buff=0.35)
            self.play(FadeIn(refs, shift=UP * 0.2), run_time=0.5)
        with self.voiceover("t2"):
            self.play(Write(code.lines[:2]), code.focus([0, 1]), run_time=0.7)
            self.until(0.3)
            self.play(Write(code.lines[2:5]), code.focus(4), run_time=0.7)
            self.until(0.6)
            self.play(Write(code.lines[5:]), code.focus([5, 6], T.SUCCESS), run_time=0.7)
        with self.voiceover("t3"):
            self.play(FadeOut(refs), code.unfocus(), run_time=0.3)
            fact = tag("It's a classifier!", T.PROGRESS, 30).next_to(code, DOWN, buff=0.35)
            self.play(FadeIn(fact, scale=0.9), run_time=0.5)
            self.until(0.55)
            uses = VGroup(tag("Banking", T.NORMAL, 24), tag("Medicine", T.NORMAL, 24),
                          tag("Easy to explain", T.SUCCESS, 24)).arrange(RIGHT, buff=0.2)
            uses.next_to(fact, DOWN, buff=0.25)
            self.play(LaggedStart(*[FadeIn(u) for u in uses], lag_ratio=0.3), run_time=0.8)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Linear score  z = w·x + b", T.NORMAL), ("Sigmoid → probability", T.SUCCESS),
                          ("Threshold → class", T.PROGRESS)],
                   "o2", "It draws a straight boundary.\nWhat data would it fail on?",
                   "Overfitting, underfitting, bias–variance", 6)
