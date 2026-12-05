"""AI/ML Playlist #23: Optimizers: SGD, Momentum, RMSProp, Adam (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

A, B = 0.05, 2.0           # loss = A x^2 + B y^2 (long narrow valley)
START = np.array([-8.0, 1.2])
LR_ADAM = 0.35
C = UP * 2.7
SX, SY = 0.4, 0.9


def grad(p):
    return np.array([2 * A * p[0], 2 * B * p[1]])


def to_screen(p):
    return C + np.array([p[0] * SX, p[1] * SY, 0])


def run(kind, steps=30):
    p, v, s = START.copy(), np.zeros(2), np.zeros(2)
    pts = [p.copy()]
    for t in range(1, steps + 1):
        g = grad(p)
        if kind == "sgd":
            p = p - 0.48 * g
        elif kind == "mom":
            v = 0.8 * v + g
            p = p - 0.2 * v
        elif kind == "rms":
            s = 0.9 * s + 0.1 * g * g
            p = p - 0.5 * g / (np.sqrt(s) + 1e-8)
        else:
            v = 0.9 * v + 0.1 * g
            s = 0.999 * s + 0.001 * g * g
            vh, sh = v / (1 - 0.9 ** t), s / (1 - 0.999 ** t)
            p = p - LR_ADAM * vh / (np.sqrt(sh) + 1e-8)
        p = np.clip(p, [-8.5, -1.6], [8.5, 1.6])
        pts.append(p.copy())
    return pts


def valley():
    g = VGroup()
    for k in (1.0, 0.7, 0.45, 0.22):
        g.add(Ellipse(width=2 * 8.6 * SX * k, height=2 * 1.9 * SY * k, stroke_color=T.MUTED, stroke_width=1.5,
                      stroke_opacity=0.6).move_to(C))
    g.add(Star(5, outer_radius=0.14, color=T.SUCCESS, fill_opacity=1).move_to(C))
    return g


def path(kind, color, steps=30):
    return VMobject(color=color, stroke_width=4).set_points_as_corners([to_screen(p) for p in run(kind, steps)])


class Hook(MLReel):
    def construct(self):
        badge = series_badge(23).move_to(UP * 4.9)
        v = valley()
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Create(v), run_time=1.2)
            self.until(0.5)
            l = VGroup(label("↕ steep across", size=24, color=T.MUTED), label("↔ flat along", size=24, color=T.MUTED))
            l.arrange(RIGHT, buff=0.6).next_to(v, DOWN, buff=0.15)
            self.play(FadeIn(l), run_time=0.4)
        with self.voiceover("h2"):
            p = path("sgd", T.FAILURE, 18)
            self.play(Create(p), run_time=2.0)
            self.until(0.6)
            t = big_text("Optimizers", T.SUCCESS, 44).move_to(DOWN * 0.3)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Momentum(MLReel):
    def construct(self):
        h = heading("Momentum")
        v = valley()
        sgd = path("sgd", T.FAILURE, 18).set_stroke(opacity=0.3)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(v), FadeIn(sgd), run_time=0.6)
            ball = Circle(radius=0.3, color=T.PROGRESS, fill_opacity=0.8).move_to(DOWN * 0.1 + LEFT * 2.5)
            arr = Arrow(ball.get_right(), ball.get_right() + RIGHT * 1.6, buff=0.05, color=T.PROGRESS)
            self.play(FadeIn(ball), GrowArrow(arr), run_time=0.6)
            self.until(0.6)
            f = Text("v = 0.9 v + gradient", font=T.FONT, font_size=30, color=T.PROGRESS).move_to(DOWN * 0.1 + RIGHT * 1.2)
            self.play(Write(f), run_time=0.8)
        with self.voiceover("m2"):
            m = path("mom", T.PROGRESS, 30)
            self.play(Create(m), run_time=2.0)
            t = tag("bounces cancel, push adds up", T.SUCCESS, 24).move_to(DOWN * 1.2)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class RMSProp(MLReel):
    def construct(self):
        h = heading("RMSProp")
        rows = VGroup()
        for name, big, step in (("weight A (steep)", 4.6, 0.6), ("weight B (flat)", 0.5, 2.4)):
            rows.add(VGroup(label(name, size=24).set_width(2.4),
                            VGroup(label("gradient", size=20, color=T.MUTED),
                                   Rectangle(width=big * 0.5, height=0.3, stroke_width=0, fill_color=T.FAILURE,
                                             fill_opacity=0.8)).arrange(RIGHT, buff=0.15),
                            VGroup(label("step", size=20, color=T.MUTED),
                                   Rectangle(width=step, height=0.3, stroke_width=0, fill_color=T.SUCCESS,
                                             fill_opacity=0.8)).arrange(RIGHT, buff=0.15)
                            ).arrange(DOWN, buff=0.12, aligned_edge=LEFT))
        rows.arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(UP * 3.0)
        with self.voiceover("p1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(VGroup(rows[0][0], rows[1][0])), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(rows[0][1]), FadeIn(rows[0][2]), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(rows[1][1]), FadeIn(rows[1][2]), run_time=0.5)
        with self.voiceover("p2"):
            f = Text("step = lr × g / √(avg of g²)", font=T.FONT, font_size=32, color=T.FG).move_to(UP * 0.6)
            self.play(Write(f), run_time=0.9)
            self.until(0.6)
            t = VGroup(tag("steep → calmer", T.NORMAL, 24), tag("flat → faster", T.SUCCESS, 24)).arrange(RIGHT, buff=0.3)
            t.move_to(DOWN * 0.4)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Adam(MLReel):
    def construct(self):
        t = big_text("Adam", T.SUCCESS, 60).move_to(UP * 4.2)
        eq = VGroup(tag("Momentum", T.PROGRESS, 28), label("+", size=34), tag("RMSProp", T.NORMAL, 28),
                    label("+", size=34), tag("bias fix", T.MUTED, 24)).arrange(RIGHT, buff=0.15)
        if eq.width > 7.1:
            eq.scale_to_fit_width(7.1)
        eq.move_to(UP * 3.0)
        with self.voiceover("a1"):
            self.play(Write(t), run_time=0.5)
            for i, f in enumerate((0.1, 0.35, 0.65)):
                self.until(f)
                self.play(FadeIn(eq[2 * i]), *([FadeIn(eq[2 * i - 1])] if i else []), run_time=0.4)
        with self.voiceover("a2"):
            lr = tag("lr ≈ 3e-4 works out of the box", T.SUCCESS, 26).move_to(UP * 1.7)
            self.play(FadeIn(lr), run_time=0.5)
            self.until(0.45)
            d = tag("default for deep learning", T.PROGRESS, 26).move_to(UP * 0.8)
            self.play(FadeIn(d), run_time=0.4)
            self.until(0.7)
            w = tag("AdamW → most transformers", T.NORMAL, 26).move_to(DOWN * 0.1)
            self.play(FadeIn(w), run_time=0.4)
        self.clear()


class Compare(MLReel):
    def construct(self):
        h = heading("Side by side")
        v = valley()
        paths = [path("sgd", T.FAILURE, 20), path("mom", T.PROGRESS, 30), path("adam", T.SUCCESS, 34)]
        leg = VGroup(tag("SGD", T.FAILURE, 24), tag("Momentum", T.PROGRESS, 24), tag("Adam", T.SUCCESS, 24))
        leg.arrange(RIGHT, buff=0.25).move_to(UP * 0.3)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(v), FadeIn(leg), run_time=0.6)
            for p, f in zip(paths, (0.05, 0.35, 0.65)):
                self.until(f)
                self.play(Create(p), run_time=1.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Momentum: smooth direction", T.PROGRESS), ("RMSProp: per-weight steps", T.NORMAL),
                          ("Adam: both", T.SUCCESS), ("AdamW for transformers", T.MUTED)],
                   "o2", "Your loss jumps around wildly with\nAdam. What do you lower first?",
                   "Vanishing and exploding gradients", 24)
