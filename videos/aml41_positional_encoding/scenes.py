"""AI/ML Playlist #41: Positional encoding: sinusoidal, then RoPE (vertical Reel)."""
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
        badge = series_badge(41).move_to(UP * 4.9)
        a = VGroup(*[tag(w, T.NORMAL, 30) for w in ("Dog", "bites", "man")]).arrange(RIGHT, buff=0.2).move_to(UP * 3.8)
        b = VGroup(*[tag(w, T.FAILURE, 30) for w in ("Man", "bites", "dog")]).arrange(RIGHT, buff=0.2).move_to(UP * 2.8)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(a), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(b), run_time=0.5)
        with self.voiceover("h2"):
            box = RoundedRectangle(width=3.4, height=0.9, corner_radius=0.15, stroke_color=T.PROGRESS).move_to(UP * 1.4)
            bl = label("self-attention", size=26, color=T.PROGRESS).move_to(box)
            self.play(Create(box), FadeIn(bl), run_time=0.5)
            same = label("same output for both!", size=26, color=T.FAILURE).move_to(UP * 0.4)
            self.until(0.3)
            self.play(FadeIn(same), run_time=0.4)
            self.until(0.55)
            self.play(Swap(a[0], a[2]), run_time=0.8)
            self.until(0.85)
            t = tag("we must inject position", T.SUCCESS, 28).move_to(DOWN * 0.6)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Naive(MLReel):
    def construct(self):
        h = heading("Naive ideas")
        e = VGroup(label("meaning ≈ 0.3", size=28), label("+ position 2000", size=28, color=T.FAILURE)).arrange(DOWN, buff=0.15)
        e.move_to(UP * 3.5)
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(e), run_time=0.6)
            dr = tag("position drowns the meaning", T.FAILURE, 24).move_to(UP * 2.3)
            self.until(0.45)
            self.play(FadeIn(dr), run_time=0.4)
            self.until(0.7)
            lp = tag("learned positions: only up to training length", T.PROGRESS, 22).move_to(UP * 1.3)
            self.play(FadeIn(lp), run_time=0.4)
        self.clear()


class Sine(MLReel):
    def construct(self):
        h = heading("Sinusoidal encoding")
        ax = plot_axes(x_range=(0, 20, 5), y_range=(-1.2, 1.2, 1), width=6.2, height=3.0).move_to(UP * 2.8)
        waves = VGroup(*[ax.plot(lambda x, f=f: math.sin(x * f), x_range=[0, 20], color=c, stroke_width=3)
                         for f, c in ((1.2, T.FAILURE), (0.5, T.PROGRESS), (0.15, T.SUCCESS))])
        with self.voiceover("s1"):
            self.play(Write(h), Create(ax), run_time=0.6)
            self.until(0.3)
            self.play(LaggedStart(*[Create(w) for w in waves], lag_ratio=0.3), run_time=1.4)
            p = DashedLine(ax.c2p(7, -1.2), ax.c2p(7, 1.2), color=T.FG, stroke_width=2)
            dots = VGroup(*[Dot(ax.c2p(7, math.sin(7 * f)), radius=0.08, color=c)
                            for f, c in ((1.2, T.FAILURE), (0.5, T.PROGRESS), (0.15, T.SUCCESS))])
            self.play(Create(p), FadeIn(dots), run_time=0.5)
            pl = label("position 7 → its own vector", size=22, color=T.FG).next_to(ax, DOWN, buff=0.3)
            self.play(FadeIn(pl), run_time=0.3)
        clocks = VGroup()
        for name, ang, col in (("seconds", 2.1, T.FAILURE), ("minutes", 0.9, T.PROGRESS), ("hours", -0.4, T.SUCCESS)):
            face = Circle(radius=0.55, stroke_color=col, stroke_width=3)
            hand = Line(ORIGIN, 0.45 * np.array([math.cos(ang), math.sin(ang), 0]), color=col, stroke_width=4)
            clocks.add(VGroup(face, hand, label(name, size=20, color=col).next_to(face, DOWN, buff=0.1)))
        clocks.arrange(RIGHT, buff=0.6).move_to(DOWN * 0.3)
        with self.voiceover("s2"):
            self.play(FadeIn(clocks), run_time=0.5)
            for c, sp in zip(clocks, (2.0, 0.6, 0.15)):
                pass
            self.play(*[Rotate(c[1], -sp * PI, about_point=c[0].get_center()) for c, sp in zip(clocks, (2.0, 0.6, 0.15))],
                      run_time=1.4)
            self.until(0.75)
            add = tag("added to each word's embedding", T.NORMAL, 22).move_to(DOWN * 1.65)
            self.play(FadeIn(add), run_time=0.4)
        self.clear()


class RoPE(MLReel):
    def construct(self):
        h = heading("RoPE: rotate, don't add")
        c = UP * 2.5
        circle = Circle(radius=1.6, stroke_color=T.MUTED, stroke_width=1.5).move_to(c)
        axes = VGroup(Line(c + LEFT * 1.9, c + RIGHT * 1.9, color=T.MUTED, stroke_width=1),
                      Line(c + DOWN * 1.9, c + UP * 1.9, color=T.MUTED, stroke_width=1))
        base = 0.2
        vecs = VGroup(*[Arrow(c, c + 1.5 * np.array([math.cos(base + 0.45 * i), math.sin(base + 0.45 * i), 0]), buff=0,
                              color=col, stroke_width=5) for i, col in enumerate((T.NORMAL, T.PROGRESS, T.SUCCESS, T.FAILURE))])
        labs = VGroup(*[label(f"pos {i + 1}", size=20, color=v.get_color()).move_to(c + 1.95 * np.array(
            [math.cos(base + 0.45 * i), math.sin(base + 0.45 * i), 0])) for i, v in enumerate(vecs)])
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(circle), FadeIn(axes), run_time=0.6)
            u = tag("used in LLaMA and most modern LLMs", T.SUCCESS, 22).move_to(UP * 0.3)
            self.play(FadeIn(u), run_time=0.4)
            self.until(0.55)
            self.play(GrowArrow(vecs[0]), FadeIn(labs[0]), run_time=0.5)
        with self.voiceover("r2"):
            for i in range(1, 4):
                self.play(TransformFromCopy(vecs[i - 1], vecs[i]), FadeIn(labs[i]), run_time=0.45)
            self.until(0.45)
            arc = Arc(radius=0.7, start_angle=base + 0.45, angle=0.9, arc_center=c, color=T.FG, stroke_width=3)
            al = label("depends only on distance", size=22, color=T.FG).move_to(DOWN * 0.5)
            self.play(Create(arc), FadeIn(al), run_time=0.6)
            self.until(0.75)
            ex = tag("easier to extend context length", T.PROGRESS, 22).move_to(DOWN * 1.3)
            self.play(FadeIn(ex), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Attention ignores order", T.FAILURE), ("Sinusoids add a position signal", T.PROGRESS),
                          ("RoPE rotates Q and K", T.SUCCESS)],
                   "o2", "Why does a clock with three hands give\nevery moment a unique reading?",
                   "Full Transformer architecture walkthrough", 42)
