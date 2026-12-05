"""AI/ML Playlist #06: Overfitting, underfitting, bias-variance tradeoff (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Table, big_text, tag
from common.ml import MLReel, plot_axes, series_badge

T.apply(vertical=True)

XS = np.array([0.8, 1.9, 3.0, 4.1, 5.0, 6.2, 7.1, 8.0, 9.1])
NOISE = np.array([0.6, -0.7, 0.8, -0.5, 0.7, -0.8, 0.5, -0.6, 0.4])


def truth(x):
    return 1.0 + 0.07 * (x - 1) ** 2 + 0.2 * x


YS = truth(XS) + NOISE


class Hook(MLReel):
    def construct(self):
        badge = series_badge(6).move_to(UP * 4.9)
        prac = VGroup(label("Practice test", size=28, color=T.MUTED), big_text("100%", T.SUCCESS, 64)).arrange(DOWN)
        real = VGroup(label("Real JEE", size=28, color=T.MUTED), big_text("31%", T.FAILURE, 64)).arrange(DOWN)
        VGroup(prac, real).arrange(RIGHT, buff=1.4).move_to(UP * 3.0)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), run_time=0.3)
            mem = tag("memorised last year's answers", T.NORMAL, 26).move_to(UP * 4.3)
            self.play(FadeIn(mem), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(prac, shift=UP * 0.2), run_time=0.5)
        with self.voiceover("h2"):
            self.until(0.15)
            self.play(FadeIn(real, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            t = big_text("Overfitting", T.FAILURE, 48).move_to(UP * 0.6)
            self.play(Write(t), run_time=0.6)
        self.clear()


def fit_axes():
    return plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=6.2, height=4.0).move_to(UP * 2.9)


class Fits(MLReel):
    def construct(self):
        ax = fit_axes()
        dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.09, color=T.NORMAL) for x, y in zip(XS, YS)])
        m, c = np.polyfit(XS, YS, 1)
        line = ax.plot(lambda x: m * x + c, x_range=[0.3, 9.7], color=T.FAILURE, stroke_width=5)
        coeffs = np.polyfit(XS, YS, len(XS) - 1)
        wild = ax.plot(lambda x: float(np.clip(np.polyval(coeffs, x), 0.3, 9.7)), x_range=[XS[0], XS[-1], 0.02],
                       color=T.PROGRESS, stroke_width=4)
        good = ax.plot(truth, x_range=[0.3, 9.7], color=T.SUCCESS, stroke_width=5)
        with self.voiceover("f1"):
            self.play(Create(ax), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.08), run_time=1.2)
            self.until(0.3)
            self.play(Create(line), run_time=0.8)
            t1 = tag("Underfit: too simple", T.FAILURE, 26).move_to(UP * 0.4)
            self.until(0.65)
            self.play(FadeIn(t1), run_time=0.4)
        with self.voiceover("f2"):
            self.play(line.animate.set_stroke(opacity=0.15), FadeOut(t1), run_time=0.3)
            self.play(Create(wild), run_time=1.4)
            t2 = tag("Overfit: learned the noise", T.PROGRESS, 26).move_to(UP * 0.4)
            self.until(0.45)
            self.play(FadeIn(t2), run_time=0.4)
            self.until(0.7)
            new = VGroup(*[Dot(ax.c2p(x, truth(x)), radius=0.11, color=T.FG) for x in (2.45, 5.6, 8.55)])
            nl = label("new data", size=22, color=T.FG).next_to(ax, DOWN, buff=0.1).align_to(ax, RIGHT)
            self.play(FadeIn(new, scale=0.5), FadeIn(nl), run_time=0.5)
            self.play(Indicate(new, color=T.FAILURE), run_time=0.6)
        with self.voiceover("f3"):
            self.play(wild.animate.set_stroke(opacity=0.15), FadeOut(t2), run_time=0.3)
            self.play(Create(good), run_time=1.0)
            t3 = tag("Just right", T.SUCCESS, 28).move_to(UP * 0.4)
            self.play(FadeIn(t3), run_time=0.4)
        self.clear()


class Errors(MLReel):
    def construct(self):
        h = heading("Train vs test error")
        tb = Table(["model", "train", "test"], [["Underfit", "high", "high"], ["Overfit", "≈ 0", "high"],
                                               ["Good fit", "low", "low"]],
                   col_w=[2.6, 2.0, 2.0], row_h=0.85, size=30).move_to(UP * 2.6)
        with self.voiceover("e1"):
            self.play(Write(h), FadeIn(tb.rows[0]), run_time=0.6)
            for i, (frac, c) in enumerate(zip((0.4, 0.6, 0.82), (T.FAILURE, T.PROGRESS, T.SUCCESS))):
                self.until(frac)
                self.play(FadeIn(tb.rows[i + 1], shift=UP * 0.1), run_time=0.3)
                self.play(tb.highlight(i + 1, c, 0.25), run_time=0.3)
        self.clear()


def board(center, pts, color):
    rings = VGroup(*[Circle(radius=r, stroke_color=T.MUTED, stroke_width=2) for r in (1.2, 0.8, 0.4)])
    bull = Dot(radius=0.1, color=T.FG)
    g = VGroup(rings, bull).move_to(center)
    darts = VGroup(*[Dot(center + np.array([x, y, 0]), radius=0.08, color=color) for x, y in pts])
    return g, darts


class Darts(MLReel):
    def construct(self):
        h = heading("Bias vs variance")
        b1, d1 = board(UP * 3.2 + LEFT * 1.8, [(0.55, 0.5), (0.65, 0.4), (0.5, 0.62), (0.7, 0.55), (0.58, 0.38)],
                       T.FAILURE)
        b2, d2 = board(UP * 3.2 + RIGHT * 1.8, [(-0.8, 0.3), (0.5, -0.7), (0.1, 0.9), (-0.4, -0.6), (0.85, 0.2)],
                       T.PROGRESS)
        l1 = tag("High bias", T.FAILURE, 24).next_to(b1, DOWN, buff=0.2)
        l2 = tag("High variance", T.PROGRESS, 24).next_to(b2, DOWN, buff=0.2)
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(b1), FadeIn(b2), run_time=0.7)
            self.until(0.1)
            self.play(LaggedStart(*[FadeIn(d, scale=2) for d in d1], lag_ratio=0.15), FadeIn(l1), run_time=1.0)
            s1 = label("consistently off", size=22, color=T.MUTED).next_to(l1, DOWN, buff=0.1)
            self.play(FadeIn(s1), run_time=0.3)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(d, scale=2) for d in d2], lag_ratio=0.15), FadeIn(l2), run_time=1.0)
            s2 = label("all over the place", size=22, color=T.MUTED).next_to(l2, DOWN, buff=0.1)
            self.play(FadeIn(s2), run_time=0.3)
        self.clear(run_time=0.4)
        ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=6.2, height=4.0, x_label="model complexity",
                       y_label="error").move_to(UP * 2.6)
        bias = ax.plot(lambda x: 8.5 / (0.6 * x + 1) + 0.3, x_range=[0.2, 9.8], color=T.FAILURE, stroke_width=4)
        var = ax.plot(lambda x: 0.4 + 0.075 * x * x, x_range=[0.2, 9.8], color=T.PROGRESS, stroke_width=4)
        tot = ax.plot(lambda x: 8.5 / (0.6 * x + 1) + 0.7 + 0.075 * x * x, x_range=[0.2, 9.4], color=T.FG,
                      stroke_width=5)
        with self.voiceover("b2"):
            self.play(Create(ax), run_time=0.5)
            self.play(Create(bias), Create(var), run_time=1.0)
            leg = VGroup(tag("bias²", T.FAILURE, 22), tag("variance", T.PROGRESS, 22), tag("test error", T.FG, 22))
            leg.arrange(RIGHT, buff=0.2).move_to(DOWN * 0.1)
            self.play(FadeIn(leg), run_time=0.4)
            self.until(0.55)
            self.play(Create(tot), run_time=0.9)
            xs = np.linspace(0.2, 9.4, 400)
            best = xs[np.argmin(8.5 / (0.6 * xs + 1) + 0.7 + 0.075 * xs * xs)]
            sp = DashedLine(ax.c2p(best, 0), ax.c2p(best, 9), color=T.SUCCESS, stroke_width=3)
            spl = tag("sweet spot", T.SUCCESS, 24).move_to(DOWN * 1.0)
            self.play(Create(sp), FadeIn(spl), run_time=0.6)
        self.clear()


class Fixes(MLReel):
    def construct(self):
        h = heading("How to fix it")
        u = VGroup(tag("Underfitting", T.FAILURE, 34),
                   *[label(t, size=30) for t in ("bigger model", "better features", "train longer")]
                   ).arrange(DOWN, buff=0.18).move_to(UP * 3.1)
        o = VGroup(tag("Overfitting", T.PROGRESS, 34),
                   *[label(t, size=30) for t in ("more data", "simpler model", "regularization", "early stopping")]
                   ).arrange(DOWN, buff=0.18).next_to(u, DOWN, buff=0.5)
        with self.voiceover("x1"):
            self.play(Write(h), FadeIn(u[0]), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(t) for t in u[1:]], lag_ratio=0.3), run_time=0.9)
            self.until(0.3)
            self.play(FadeIn(o[0]), run_time=0.4)
            for i, frac in enumerate((0.4, 0.55, 0.7, 0.85)):
                self.until(frac)
                self.play(FadeIn(o[i + 1], shift=UP * 0.1), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Too simple → underfit", T.FAILURE), ("Too complex → overfit", T.PROGRESS),
                          ("Compare train vs test error", T.NORMAL), ("Aim for the sweet spot", T.SUCCESS)],
                   "o2", "99% on training, 60% on test.\nWhat's wrong, and what's your fix?",
                   "Regularization: L1 vs L2", 7)
