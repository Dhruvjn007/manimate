"""AI/ML Playlist #22: Activation functions: ReLU, sigmoid, tanh, GELU (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math
from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Table, big_text, tag
from common.ml import MLReel, NeuralNet, plot_axes, series_badge

T.apply(vertical=True)


def sig(x):
    return 1 / (1 + math.exp(-x))


def gelu(x):
    return 0.5 * x * (1 + math.tanh(math.sqrt(2 / math.pi) * (x + 0.044715 * x ** 3)))


def act_axes(y_range=(-1.5, 3, 1)):
    return plot_axes(x_range=(-4, 4, 1), y_range=y_range, width=6.0, height=3.8).move_to(UP * 2.6)


def zero_lines(ax):
    return VGroup(DashedLine(ax.c2p(-4, 0), ax.c2p(4, 0), color=T.MUTED, stroke_width=1.5),
                  DashedLine(ax.c2p(0, ax.y_range[0]), ax.c2p(0, ax.y_range[1]), color=T.MUTED, stroke_width=1.5))


class Hook(MLReel):
    def construct(self):
        badge = series_badge(22).move_to(UP * 4.9)
        f = Text("W₃(W₂(W₁x)) = (W₃W₂W₁)x = Wx", font=T.FONT, font_size=32, color=T.FG).move_to(UP * 4.0)
        n = NeuralNet([3, 4, 4, 4, 2], width=5.4, height=2.0, r=0.14).move_to(UP * 2.4)
        one = NeuralNet([3, 2], width=1.6, height=1.2, r=0.14).move_to(UP * 2.4)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(n), run_time=0.6)
            self.until(0.4)
            self.play(Write(f), run_time=1.0)
            self.until(0.75)
            self.play(ReplacementTransform(n, one), run_time=0.8)
        ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=5.0, height=2.4).move_to(UP * 0.0)
        line = ax.plot(lambda x: 0.8 * x + 1, x_range=[0, 10], color=T.FAILURE, stroke_width=4)
        bend = ax.plot(lambda x: 5 + 3.5 * math.sin(x * 0.9), x_range=[0, 10], color=T.SUCCESS, stroke_width=4)
        with self.voiceover("h2"):
            self.play(Create(ax), Create(line), run_time=0.7)
            sl = label("only straight lines", size=24, color=T.FAILURE).next_to(ax, DOWN, buff=0.15)
            self.play(FadeIn(sl), run_time=0.3)
            self.until(0.5)
            self.play(ReplacementTransform(line, bend), Transform(sl, label("activations add bends", size=24,
                                                                           color=T.SUCCESS).next_to(ax, DOWN, buff=0.15)),
                      run_time=1.0)
        self.clear()


class Sigmoid(MLReel):
    def construct(self):
        h = heading("Sigmoid")
        ax = act_axes((-0.5, 1.5, 0.5))
        c = ax.plot(sig, x_range=[-4, 4], color=T.SUCCESS, stroke_width=5)
        with self.voiceover("s1"):
            self.play(Write(h), Create(ax), FadeIn(zero_lines(ax)), run_time=0.6)
            self.play(Create(c), run_time=1.0)
            r = tag("range 0 to 1 → probabilities", T.SUCCESS, 26).move_to(UP * 0.0)
            self.until(0.6)
            self.play(FadeIn(r), run_time=0.4)
        with self.voiceover("s2"):
            flats = VGroup(Line(ax.c2p(-4, sig(-4)), ax.c2p(-2.5, sig(-2.5)), color=T.FAILURE, stroke_width=9),
                           Line(ax.c2p(2.5, sig(2.5)), ax.c2p(4, sig(4)), color=T.FAILURE, stroke_width=9))
            self.play(Create(flats), run_time=0.6)
            fl = tag("flat ends: slope ≈ 0", T.FAILURE, 26).move_to(DOWN * 0.8)
            self.play(FadeIn(fl), run_time=0.4)
            self.until(0.6)
            chain = Text("0.1 × 0.1 × 0.1 × 0.1 = 0.0001", font=T.FONT, font_size=28, color=T.FAILURE).move_to(DOWN * 1.6)
            self.play(Write(chain), run_time=0.8)
        self.clear()


class Tanh(MLReel):
    def construct(self):
        h = heading("Tanh")
        ax = act_axes((-1.5, 1.5, 0.5))
        c = ax.plot(math.tanh, x_range=[-4, 4], color=T.NORMAL, stroke_width=5)
        with self.voiceover("t1"):
            self.play(Write(h), Create(ax), FadeIn(zero_lines(ax)), run_time=0.6)
            self.play(Create(c), run_time=1.0)
            r = tag("range −1 to 1, centred on 0", T.NORMAL, 26).move_to(UP * 0.0)
            self.play(FadeIn(r), run_time=0.4)
            self.until(0.7)
            fl = tag("ends still flat", T.FAILURE, 26).move_to(DOWN * 0.8)
            self.play(FadeIn(fl), run_time=0.4)
        self.clear()


class ReLU(MLReel):
    def construct(self):
        h = heading("ReLU = max(0, x)")
        ax = act_axes((-1.5, 4, 1))
        c = ax.plot(lambda x: max(0.0, x), x_range=[-4, 4, 0.01], color=T.PROGRESS, stroke_width=5)
        with self.voiceover("r1"):
            self.play(Write(h), Create(ax), FadeIn(zero_lines(ax)), run_time=0.6)
            self.until(0.15)
            self.play(Create(c), run_time=1.0)
            self.until(0.6)
            pros = VGroup(tag("simple + fast", T.SUCCESS, 24), tag("slope = 1 for x > 0", T.SUCCESS, 24))
            pros.arrange(RIGHT, buff=0.2).move_to(UP * 0.0)
            self.play(FadeIn(pros), run_time=0.5)
        with self.voiceover("r2"):
            dead = Line(ax.c2p(-4, 0), ax.c2p(0, 0), color=T.FAILURE, stroke_width=9)
            self.play(Create(dead), run_time=0.5)
            dl = tag("stuck here → dead ReLU", T.FAILURE, 24).move_to(DOWN * 0.8)
            self.play(FadeIn(dl), run_time=0.4)
            self.until(0.6)
            leaky = ax.plot(lambda x: x if x > 0 else 0.1 * x, x_range=[-4, 4, 0.01], color=T.SUCCESS, stroke_width=4)
            ll = tag("Leaky ReLU: small slope on the left", T.SUCCESS, 24).move_to(DOWN * 1.6)
            self.play(Create(leaky), FadeIn(ll), run_time=0.8)
        self.clear()


class GELU(MLReel):
    def construct(self):
        h = heading("GELU")
        ax = act_axes((-1.5, 4, 1))
        r = ax.plot(lambda x: max(0.0, x), x_range=[-4, 4, 0.01], color=T.MUTED, stroke_width=3)
        g = ax.plot(gelu, x_range=[-4, 4], color=T.SUCCESS, stroke_width=5)
        with self.voiceover("g1"):
            self.play(Write(h), Create(ax), FadeIn(zero_lines(ax)), FadeIn(r), run_time=0.7)
            self.play(Create(g), run_time=1.0)
            sm = label("smooth near zero", size=24, color=T.SUCCESS).move_to(ax.c2p(-2.2, 1.2))
            self.play(FadeIn(sm), run_time=0.3)
            self.until(0.6)
            used = VGroup(tag("BERT", T.PROGRESS, 26), tag("GPT", T.PROGRESS, 26)).arrange(RIGHT, buff=0.3)
            used.move_to(UP * 0.0)
            self.play(FadeIn(used, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Which(MLReel):
    def construct(self):
        h = heading("Which one where?")
        tb = Table(["where", "use"], [["hidden (CNN)", "ReLU"], ["hidden (transformer)", "GELU"],
                                     ["output: yes/no", "sigmoid"], ["output: classes", "softmax"],
                                     ["output: a number", "none"]],
                   col_w=[4.0, 2.6], row_h=0.75, size=28).move_to(UP * 2.4)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(tb.rows[0]), run_time=0.5)
            for i, f in enumerate((0.1, 0.25, 0.5, 0.65, 0.82)):
                self.until(f)
                self.play(FadeIn(tb.rows[i + 1], shift=UP * 0.1), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Activations add the bends", T.NORMAL), ("Sigmoid/tanh saturate", T.FAILURE),
                          ("ReLU: fast default", T.PROGRESS), ("GELU: transformers", T.SUCCESS)],
                   "o2", "Remove every activation from a\n10-layer network. What can it learn?",
                   "Optimizers: SGD, Momentum, RMSProp, Adam", 23)
