"""AI/ML Playlist #04: Gradient Descent animated, plus SGD and mini-batch (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import random
from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, plot_axes, series_badge

T.apply(vertical=True)


def loss(w):
    return 0.35 * (w - 1) ** 2 + 0.5


def grad(w):
    return 0.7 * (w - 1)


def hill_axes():
    ax = plot_axes(x_range=(-4, 6, 1), y_range=(0, 10, 2), width=6.4, height=4.2, x_label="weight w",
                   y_label="loss")
    return ax.move_to(UP * 2.4)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(4).move_to(UP * 4.9)
        hill = VMobject(color=T.MUTED, stroke_width=4).set_points_smoothly(
            [LEFT * 3.4 + UP * 4.0, LEFT * 2.0 + UP * 3.2, LEFT * 0.6 + UP * 1.6, RIGHT * 0.6 + UP * 1.1,
             RIGHT * 2.0 + UP * 2.0, RIGHT * 3.4 + UP * 3.6])
        fog = Rectangle(width=8, height=4.2, stroke_width=0, fill_color=T.FG, fill_opacity=0.08).move_to(UP * 2.6)
        hiker = Dot(hill.point_from_proportion(0.08), radius=0.16, color=T.PROGRESS)
        valley = label("valley", size=24, color=T.SUCCESS).next_to(hill.point_from_proportion(0.62), DOWN, buff=0.2)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Create(hill), run_time=0.8)
            self.play(FadeIn(hiker, scale=0.5), run_time=0.3)
            self.until(0.35)
            self.play(FadeIn(fog), run_time=0.6)
            self.until(0.75)
            self.play(FadeIn(valley), run_time=0.4)
        with self.voiceover("h2"):
            for p in (0.18, 0.3, 0.42, 0.52, 0.58):
                self.play(hiker.animate.move_to(hill.point_from_proportion(p)), run_time=0.45)
            self.until(0.8)
            t = big_text("Gradient Descent", T.SUCCESS, 44).move_to(DOWN * 0.6)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Descent(MLReel):
    def construct(self):
        ax = hill_axes()
        curve = ax.plot(loss, x_range=[-4, 6], color=T.NORMAL, stroke_width=5)
        w = ValueTracker(-3.3)
        ball = always_redraw(lambda: Dot(ax.c2p(w.get_value(), loss(w.get_value())), radius=0.15, color=T.PROGRESS))
        with self.voiceover("g1"):
            self.play(Create(ax), Create(curve), run_time=1.0)
            self.until(0.4)
            self.add(ball)
            self.play(FadeIn(ball), run_time=0.3)
            h = tag("height = how wrong", T.NORMAL, 24).move_to(DOWN * 0.6)
            self.play(FadeIn(h), run_time=0.4)

        def tangent():
            x = w.get_value()
            s = grad(x)
            d = 0.9
            return Line(ax.c2p(x - d, loss(x) - s * d), ax.c2p(x + d, loss(x) + s * d), color=T.FAILURE, stroke_width=4)
        tan = always_redraw(tangent)
        with self.voiceover("g2"):
            self.play(FadeOut(h), Create(tan), run_time=0.6)
            gl = tag("gradient = slope here", T.FAILURE, 24).move_to(DOWN * 0.6)
            self.play(FadeIn(gl), run_time=0.4)
            self.until(0.6)
            self.play(w.animate.set_value(4.8), run_time=1.0)
            arr = Arrow(ax.c2p(4.8, 6.5), ax.c2p(3.3, 6.5), color=T.SUCCESS, buff=0, stroke_width=5)
            al = label("step left", size=22, color=T.SUCCESS).next_to(arr, UP, buff=0.08)
            self.play(GrowArrow(arr), FadeIn(al), run_time=0.5)
        rule = Text("w = w − lr × gradient", font=T.FONT, font_size=36, color=T.FG).move_to(DOWN * 0.6)
        with self.voiceover("g3"):
            self.play(FadeOut(gl), FadeOut(arr), FadeOut(al), Write(rule), run_time=0.8)
            self.until(0.35)
            x = 4.8
            for _ in range(7):
                x = x - 0.9 * grad(x)
                self.play(w.animate.set_value(x), run_time=0.45)
            done = tag("settled at the bottom", T.SUCCESS, 24).move_to(DOWN * 1.5)
            self.play(FadeIn(done), run_time=0.4)
        self.clear()


class Rate(MLReel):
    def construct(self):
        h = heading("Learning rate")
        axs = VGroup(*[plot_axes(x_range=(-4, 6, 1), y_range=(0, 10, 2), width=3.3, height=2.4) for _ in range(2)])
        axs.arrange(RIGHT, buff=0.45).move_to(UP * 2.7)
        curves = VGroup(*[a.plot(loss, x_range=[-4, 6], color=T.NORMAL, stroke_width=4) for a in axs])
        titles = VGroup(tag("too small", T.PROGRESS, 22).next_to(axs[0], DOWN, buff=0.2),
                        tag("too big", T.FAILURE, 22).next_to(axs[1], DOWN, buff=0.2))
        with self.voiceover("r1"):
            self.play(Write(h), Create(axs), Create(curves), run_time=0.8)
            self.play(FadeIn(titles[0]), run_time=0.3)
            x = -3.3
            d = Dot(axs[0].c2p(x, loss(x)), radius=0.1, color=T.PROGRESS)
            self.add(d)
            for _ in range(8):
                x = x - 0.08 * grad(x)
                self.play(d.animate.move_to(axs[0].c2p(x, loss(x))), run_time=0.25)
        with self.voiceover("r2"):
            self.play(FadeIn(titles[1]), run_time=0.3)
            x = -0.5
            d2 = Dot(axs[1].c2p(x, loss(x)), radius=0.1, color=T.FAILURE)
            self.add(d2)
            trail = VGroup()
            for _ in range(5):
                nx = x - 3.1 * grad(x)
                nx = max(-4, min(6, nx))
                ln = Line(axs[1].c2p(x, min(10, loss(x))), axs[1].c2p(nx, min(10, loss(nx))), color=T.FAILURE,
                          stroke_width=2)
                trail.add(ln)
                self.play(Create(ln), d2.animate.move_to(axs[1].c2p(nx, min(10, loss(nx)))), run_time=0.4)
                x = nx
            boom = tag("loss → infinity", T.FAILURE, 28).move_to(DOWN * 0.7)
            self.play(FadeIn(boom, scale=0.9), run_time=0.4)
        self.clear()


def bowl(center, scale=1.0):
    g = VGroup(*[Ellipse(width=6.0 * k * scale, height=3.4 * k * scale, stroke_color=T.MUTED, stroke_width=1.5,
                         stroke_opacity=0.6) for k in (1.0, 0.75, 0.5, 0.27)])
    g.move_to(center)
    g.add(Dot(center, radius=0.08, color=T.SUCCESS))
    return g


class Batches(MLReel):
    def construct(self):
        c = UP * 2.9
        b = bowl(c)
        start = c + LEFT * 2.2 + UP * 0.9
        rnd = random.Random(4)

        def path(n, noise):
            pts = [start]
            p = start
            for i in range(n):
                p = p + (c - p) * (1.0 / (n - i) if i == n - 1 else 0.28)
                q = p + np.array([rnd.uniform(-noise, noise), rnd.uniform(-noise, noise), 0])
                pts.append(q)
            pts[-1] = c
            return VMobject(stroke_width=4).set_points_as_corners(pts)
        full = path(6, 0.0).set_color(T.NORMAL)
        sgd = path(14, 0.45).set_color(T.FAILURE)
        mini = path(9, 0.15).set_color(T.PROGRESS)
        info = VGroup(tag("Batch GD: all rows per step", T.NORMAL, 24), tag("SGD: 1 row per step", T.FAILURE, 24),
                      tag("Mini-batch: 32–64 rows", T.PROGRESS, 24)).arrange(DOWN, buff=0.22).move_to(DOWN * 0.3)
        with self.voiceover("b1"):
            self.play(Create(b), run_time=0.7)
            self.until(0.35)
            self.play(FadeIn(info[0]), Create(full), run_time=1.6)
            slow = label("smooth, but slow", size=22, color=T.MUTED).next_to(info, DOWN, buff=0.25)
            self.play(FadeIn(slow), run_time=0.3)
        with self.voiceover("b2"):
            self.play(FadeOut(slow), FadeIn(info[1]), run_time=0.3)
            self.play(Create(sgd), run_time=1.6)
        with self.voiceover("b3"):
            self.play(FadeIn(info[2]), run_time=0.3)
            self.play(Create(mini), run_time=1.4)
            self.until(0.7)
            win = tag("what everyone uses", T.SUCCESS, 24).next_to(info, DOWN, buff=0.25)
            self.play(FadeIn(win), Indicate(info[2], color=T.PROGRESS), run_time=0.7)
        self.clear()


CODE = """for epoch in range(10):
    np.random.shuffle(idx)
    for i in range(0, n, 64):
        batch = idx[i:i + 64]
        g = gradient(w, X[batch], y[batch])
        w -= lr * g"""


class Code(MLReel):
    def construct(self):
        h = heading("Mini-batch in code")
        code = CodeBlock(CODE, size=24, title="train.py").move_to(UP * 2.6)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code.frame), FadeIn(code.title), run_time=0.5)
            self.play(Write(code.lines[:2]), run_time=0.7)
            self.play(code.focus([0, 1]), run_time=0.3)
            self.until(0.6)
            self.play(Write(code.lines[2:4]), code.focus([2, 3]), run_time=0.7)
        with self.voiceover("c2"):
            self.play(Write(code.lines[4:]), run_time=0.6)
            self.play(code.focus(4), run_time=0.3)
            self.until(0.55)
            self.play(code.focus(5, T.SUCCESS), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Follow the slope downhill", T.NORMAL), ("Learning rate = step size", T.PROGRESS),
                          ("Mini-batch: the default", T.SUCCESS)],
                   "o2", "Loss shoots to infinity after\na few steps. What do you change first?",
                   "Logistic regression and the sigmoid", 5)
