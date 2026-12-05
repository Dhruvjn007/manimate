"""AI/ML Playlist #14: Support Vector Machines and the kernel trick (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, plot_axes, series_badge

T.apply(vertical=True)

A = [(1.5, 6.5), (2.5, 8.0), (1.0, 8.5), (3.4, 6.6), (2.0, 5.2), (3.6, 8.6)]
B = [(6.5, 2.0), (7.8, 3.2), (8.5, 1.5), (6.2, 3.8), (8.8, 4.2), (7.0, 1.0)]
SV_A, SV_B = [3, 4], [3]


def plane():
    ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=6.0, height=5.0).move_to(UP * 2.3)
    a = VGroup(*[Dot(ax.c2p(*p), radius=0.11, color=T.FAILURE) for p in A])
    b = VGroup(*[Dot(ax.c2p(*p), radius=0.11, color=T.NORMAL) for p in B])
    return ax, a, b


def line_through(ax, p, q, color, width=4, dashed=False):
    cls = DashedLine if dashed else Line
    return cls(ax.c2p(*p), ax.c2p(*q), color=color, stroke_width=width)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(14).move_to(UP * 4.9)
        ax, a, b = plane()
        cands = [((1.0, 2.0), (9.0, 7.0)), ((3.0, 0.5), (6.5, 9.5)), ((0.5, 3.6), (9.5, 6.6))]
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Create(ax), FadeIn(a), FadeIn(b), run_time=0.8)
            for i, (p, q) in enumerate(cands):
                self.until(0.2 + 0.2 * i)
                ln = line_through(ax, p, q, T.MUTED, 3)
                self.play(Create(ln), run_time=0.5)
            self.until(0.8)
            qq = big_text("Which is best?", T.PROGRESS, 40).move_to(DOWN * 0.9)
            self.play(Write(qq), run_time=0.5)
        with self.voiceover("h2"):
            t = tag("the widest street", T.SUCCESS, 30).move_to(DOWN * 1.65)
            self.play(FadeIn(t, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Margin(MLReel):
    def construct(self):
        ax, a, b = plane()
        # boundary y = x - 0.5 region; margins offset
        mid = line_through(ax, (0.0, 0.4), (9.6, 10.0), T.SUCCESS, 5)
        up = line_through(ax, (0.0, 3.2), (6.8, 10.0), T.MUTED, 3, dashed=True)
        dn = line_through(ax, (2.4, 0.0), (10.0, 7.6), T.MUTED, 3, dashed=True)
        road = Polygon(*[ax.c2p(*p) for p in ((0, 3.2), (6.8, 10), (10, 10), (10, 7.6), (2.4, 0), (0, 0))],
                       stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.12)
        self.add(ax, a, b)
        with self.voiceover("m1"):
            self.play(FadeIn(road), Create(up), Create(dn), run_time=1.0)
            self.play(Create(mid), run_time=0.6)
            self.until(0.6)
            br = DoubleArrow(ax.c2p(6.4, 4.0), ax.c2p(3.6, 6.8), buff=0, color=T.PROGRESS, stroke_width=4,
                             tip_length=0.15)
            ml = tag("margin", T.PROGRESS, 26).move_to(DOWN * 0.9)
            self.play(GrowFromCenter(br), FadeIn(ml), run_time=0.5)
        with self.voiceover("m2"):
            svs = [a[i] for i in SV_A] + [b[i] for i in SV_B]
            rings = VGroup(*[Circle(radius=0.22, color=T.FG, stroke_width=3).move_to(d) for d in svs])
            self.play(Create(rings), run_time=0.6)
            sl = tag("support vectors", T.FG, 26).move_to(DOWN * 0.9)
            self.play(ReplacementTransform(ml, sl), run_time=0.4)
            self.until(0.6)
            self.play(a[1].animate.shift(LEFT * 0.4 + UP * 0.2), b[2].animate.shift(RIGHT * 0.3), run_time=0.6)
            same = label("boundary unchanged", size=24, color=T.MUTED).move_to(DOWN * 1.6)
            self.play(FadeIn(same), run_time=0.3)
        with self.voiceover("m3"):
            self.play(FadeOut(same), FadeOut(sl), run_time=0.3)
            odd = Dot(ax.c2p(5.4, 4.2), radius=0.11, color=T.FAILURE)
            self.play(FadeIn(odd, scale=0.5), run_time=0.4)
            c = VGroup(tag("big C: strict", T.FAILURE, 24), tag("small C: relaxed", T.SUCCESS, 24)).arrange(RIGHT, buff=0.3)
            c.move_to(DOWN * 1.2)
            self.until(0.5)
            self.play(FadeIn(c), run_time=0.5)
        self.clear()


class Kernel(MLReel):
    def construct(self):
        h = heading("The kernel trick")
        xs_red = [-0.8, -0.4, 0.0, 0.5, 0.9]
        xs_blue = [-2.6, -2.1, -1.7, 1.7, 2.2, 2.7]
        ax = plot_axes(x_range=(-3, 3, 1), y_range=(0, 8, 2), width=6.2, height=3.6).move_to(UP * 2.6)
        red = VGroup(*[Dot(ax.c2p(x, 0), radius=0.11, color=T.FAILURE) for x in xs_red])
        blue = VGroup(*[Dot(ax.c2p(x, 0), radius=0.11, color=T.NORMAL) for x in xs_blue])
        with self.voiceover("k1"):
            self.play(Write(h), Create(ax.x_axis), run_time=0.6)
            self.play(FadeIn(red), FadeIn(blue), run_time=0.5)
            self.until(0.6)
            for x in (-1.3, 1.3):
                cut = DashedLine(ax.c2p(x, -0.6), ax.c2p(x, 1.2), color=T.MUTED, stroke_width=3)
                self.play(Create(cut), run_time=0.3)
                self.play(FadeOut(cut), run_time=0.2)
            no = tag("no single cut works", T.FAILURE, 26).move_to(DOWN * 0.3)
            self.play(FadeIn(no), run_time=0.3)
        with self.voiceover("k2"):
            self.play(FadeOut(no), Create(ax.y_axis), run_time=0.4)
            yl = label("x²", size=26, color=T.PROGRESS).next_to(ax.y_axis.get_top(), RIGHT, buff=0.15)
            self.play(FadeIn(yl), run_time=0.3)
            self.until(0.3)
            self.play(*[d.animate.move_to(ax.c2p(x, x * x)) for d, x in zip(red, xs_red)],
                      *[d.animate.move_to(ax.c2p(x, x * x)) for d, x in zip(blue, xs_blue)], run_time=1.2)
            self.until(0.7)
            sep = Line(ax.c2p(-3, 1.8), ax.c2p(3, 1.8), color=T.SUCCESS, stroke_width=5)
            self.play(Create(sep), run_time=0.6)
        self.clear(run_time=0.4)
        c = UP * 2.6
        inner = VGroup(*[Dot(c + 0.5 * np.array([np.cos(t), np.sin(t), 0]) * r, radius=0.09, color=T.FAILURE)
                         for t, r in zip(np.linspace(0, 2 * PI, 7, endpoint=False), (0.4, 1.0, 0.7, 1.2, 0.5, 0.9, 0.3))])
        outer = VGroup(*[Dot(c + 2.0 * np.array([np.cos(t), np.sin(t), 0]), radius=0.09, color=T.NORMAL)
                         for t in np.linspace(0, 2 * PI, 14, endpoint=False)])
        with self.voiceover("k3"):
            self.play(FadeIn(inner), FadeIn(outer), run_time=0.5)
            self.until(0.4)
            ring = Circle(radius=1.25, color=T.SUCCESS, stroke_width=5).move_to(c)
            self.play(Create(ring), run_time=0.8)
            pl = tag("lift by distance → flat plane", T.SUCCESS, 24).move_to(UP * 0.0)
            self.play(FadeIn(pl), run_time=0.4)
        with self.voiceover("k4"):
            k = Text("K(a, b) = similarity in the lifted space", font=T.FONT, font_size=26, color=T.FG)
            k.move_to(DOWN * 0.8)
            self.play(Write(k), run_time=0.9)
            self.until(0.65)
            rbf = tag("RBF kernel: popular default", T.PROGRESS, 26).move_to(DOWN * 1.6)
            self.play(FadeIn(rbf), run_time=0.4)
        self.clear()


class When(MLReel):
    def construct(self):
        h = heading("When to use SVMs")
        g = VGroup(tag("small–medium datasets", T.SUCCESS, 28), tag("many features (text)", T.SUCCESS, 28),
                   tag("millions of rows: slow", T.FAILURE, 28)).arrange(DOWN, buff=0.25).move_to(UP * 2.8)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            for i, f in enumerate((0.1, 0.4, 0.7)):
                self.until(f)
                self.play(FadeIn(g[i], shift=UP * 0.2), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Widest margin wins", T.SUCCESS), ("Support vectors decide it", T.FG),
                          ("C: how strict", T.PROGRESS), ("Kernels bend the boundary", T.NORMAL)],
                   "o2", "Delete a point that is NOT a support\nvector. Does the boundary change?",
                   "Naive Bayes", 15)
