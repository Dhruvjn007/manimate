"""AI/ML Playlist #48: Scaling laws: why bigger works (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math
from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, plot_axes, series_badge

T.apply(vertical=True)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(48).move_to(UP * 4.9)
        knobs = VGroup(*[tag(t, T.NORMAL, 26) for t in ("bigger model", "more data", "more compute")]).arrange(RIGHT, buff=0.15)
        knobs.move_to(UP * 4.0)
        ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=5.6, height=2.8, x_label="scale",
                       y_label="loss").move_to(UP * 1.9)
        c = ax.plot(lambda x: 8.5 * (x + 1) ** -0.6 + 0.8, x_range=[0, 10], color=T.SUCCESS, stroke_width=5)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(knobs), run_time=0.6)
            self.until(0.5)
            self.play(Create(ax), Create(c), run_time=1.2)
        with self.voiceover("h2"):
            t = big_text("Scaling laws", T.SUCCESS, 44).move_to(DOWN * 0.6)
            self.until(0.3)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Power(MLReel):
    def construct(self):
        h = heading("A power law")
        ax = plot_axes(x_range=(0, 6, 1), y_range=(0, 6, 1), width=5.8, height=4.0, x_label="compute (log scale)",
                       y_label="loss (log scale)").move_to(UP * 2.5)
        dots = VGroup(*[Dot(ax.c2p(x, 5.2 - 0.75 * x + 0.12 * ((-1) ** i)), radius=0.09, color=T.NORMAL)
                        for i, x in enumerate([0.5, 1.2, 1.9, 2.6, 3.3, 4.0, 4.7, 5.4])])
        line = Line(ax.c2p(0.2, 5.05), ax.c2p(5.8, 0.85), color=T.SUCCESS, stroke_width=4)
        with self.voiceover("p1"):
            self.play(Write(h), Create(ax), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15), run_time=1.0)
            self.until(0.35)
            self.play(Create(line), run_time=0.7)
            self.until(0.65)
            t = tag("10× compute → steady drop", T.SUCCESS, 26).move_to(DOWN * 0.6)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Knobs(MLReel):
    def construct(self):
        h = heading("Three knobs")
        k = VGroup(VGroup(big_text("N", T.NORMAL, 50), label("parameters", size=24, color=T.MUTED)).arrange(DOWN, buff=0.1),
                   VGroup(big_text("D", T.PROGRESS, 50), label("training tokens", size=24, color=T.MUTED)).arrange(DOWN, buff=0.1),
                   VGroup(big_text("C", T.SUCCESS, 50), label("compute", size=24, color=T.MUTED)).arrange(DOWN, buff=0.1))
        k.arrange(RIGHT, buff=1.0).move_to(UP * 3.3)
        f = Text("C ≈ 6 × N × D", font=T.FONT, font_size=44, color=T.FG).move_to(UP * 1.5)
        with self.voiceover("k1"):
            self.play(Write(h), run_time=0.4)
            for i, fr in enumerate((0.1, 0.35, 0.55)):
                self.until(fr)
                self.play(FadeIn(k[i], shift=UP * 0.1), run_time=0.4)
            self.until(0.75)
            self.play(Write(f), run_time=0.7)
        self.clear()


class Chinchilla(MLReel):
    def construct(self):
        h = heading("Chinchilla (2022)")
        bal = VGroup(tag("model size", T.NORMAL, 26), label("⇄", size=36), tag("data", T.PROGRESS, 26)).arrange(RIGHT, buff=0.3)
        bal.move_to(UP * 3.8)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.25)
            big = tag("many models: too big for their data", T.FAILURE, 24).move_to(UP * 2.9)
            self.play(FadeIn(big), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(bal), run_time=0.5)
        rule = big_text("≈ 20 tokens per parameter", T.SUCCESS, 34).move_to(UP * 2.6)
        bars = VGroup()
        for name, params, data, col in (("Gopher", 280, 300, T.MUTED), ("Chinchilla", 70, 1400, T.SUCCESS)):
            p = Rectangle(width=0.6, height=params / 120, stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.8)
            d = Rectangle(width=0.6, height=data / 600, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.8)
            pair = VGroup(p, d).arrange(RIGHT, buff=0.1, aligned_edge=DOWN)
            bars.add(VGroup(pair, label(name, size=22, color=col).next_to(pair, DOWN, buff=0.1)))
        bars.arrange(RIGHT, buff=1.4, aligned_edge=DOWN).move_to(UP * 0.1)
        leg = VGroup(tag("params", T.NORMAL, 20), tag("tokens", T.PROGRESS, 20)).arrange(RIGHT, buff=0.2).next_to(bars, UP, buff=0.2)
        with self.voiceover("c2"):
            self.play(FadeOut(big), Write(rule), run_time=0.8)
            self.until(0.3)
            self.play(FadeIn(bars), FadeIn(leg), run_time=0.6)
            self.until(0.7)
            win = tag("smaller + more data wins", T.SUCCESS, 24).move_to(DOWN * 1.7)
            self.play(FadeIn(win), Indicate(bars[1], color=T.SUCCESS), run_time=0.6)
        self.clear()


class Emergent(MLReel):
    def construct(self):
        h = heading("Emergent abilities?")
        ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=5.6, height=3.4, x_label="model scale",
                       y_label="task accuracy").move_to(UP * 2.4)
        c = ax.plot(lambda x: 9 / (1 + math.exp(-2.2 * (x - 6.5))) + 0.5, x_range=[0, 10], color=T.PROGRESS, stroke_width=5)
        with self.voiceover("e1"):
            self.play(Write(h), Create(ax), run_time=0.6)
            self.play(Create(c), run_time=1.2)
            ex = tag("e.g. multi-step arithmetic", T.PROGRESS, 24).move_to(DOWN * 0.1)
            self.play(FadeIn(ex), run_time=0.3)
            self.until(0.7)
            d = tag("how sudden? still debated", T.MUTED, 22).move_to(DOWN * 0.9)
            self.play(FadeIn(d), run_time=0.3)
        self.clear()


class Limits(MLReel):
    def construct(self):
        h = heading("The limits")
        l = VGroup(tag("good text is running out", T.FAILURE, 26), tag("costs grow fast", T.FAILURE, 26)).arrange(DOWN, buff=0.2)
        l.move_to(UP * 3.5)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(l[0]), run_time=0.6)
            self.until(0.25)
            self.play(FadeIn(l[1]), run_time=0.4)
            self.until(0.5)
            n = VGroup(tag("new: scale thinking time", T.SUCCESS, 28), label("reasoning models spend more compute per answer",
                                                                            size=22, color=T.MUTED)).arrange(DOWN, buff=0.15)
            n.move_to(UP * 1.6)
            self.play(FadeIn(n, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Loss falls predictably", T.SUCCESS), ("Params, data, compute", T.NORMAL),
                          ("~20 tokens per parameter", T.PROGRESS), ("Now: scale thinking time", T.FAILURE)],
                   "o2", "By the Chinchilla rule, how many tokens\nshould a 7B-parameter model train on?",
                   "Sampling: temperature, top-k, top-p", 49)
