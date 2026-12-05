"""AI/ML Playlist #19: The perceptron, from neuron to math (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, plot_axes, series_badge

T.apply(vertical=True)


def neuron_icon():
    body = Circle(radius=0.6, stroke_color=T.PROGRESS, stroke_width=4, fill_color=T.PROGRESS, fill_opacity=0.2)
    dend = VGroup(*[Line(body.get_center() + 0.6 * np.array([np.cos(a), np.sin(a), 0]),
                         body.get_center() + 1.4 * np.array([np.cos(a), np.sin(a), 0]), color=T.PROGRESS, stroke_width=3)
                    for a in (PI * 0.7, PI * 0.9, PI * 1.1, PI * 1.3)])
    axon = Line(body.get_right(), body.get_right() + RIGHT * 2.0, color=T.PROGRESS, stroke_width=4)
    return VGroup(dend, body, axon)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(19).move_to(UP * 4.9)
        part = big_text("Part 2: Deep Learning", T.PROGRESS, 40).move_to(UP * 4.0)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Write(part), run_time=0.9)
        n = neuron_icon().move_to(UP * 2.2)
        with self.voiceover("h2"):
            self.play(FadeIn(n), run_time=0.6)
            sig = VGroup(*[Dot(d.get_end(), radius=0.08, color=T.SUCCESS) for d in n[0]])
            self.play(*[MoveAlongPath(s, Line(d.get_end(), d.get_start())) for s, d in zip(sig, n[0])], run_time=0.8)
            self.play(FadeOut(sig), n[1].animate.set_fill(T.SUCCESS, opacity=0.6), run_time=0.3)
            fire = Dot(n[2].get_start(), radius=0.1, color=T.SUCCESS)
            self.play(MoveAlongPath(fire, n[2]), run_time=0.5)
            self.play(FadeOut(fire), run_time=0.2)
            self.until(0.7)
            t = VGroup(big_text("Perceptron", T.SUCCESS, 44), label("Rosenblatt, 1958", size=26, color=T.MUTED))
            t.arrange(DOWN, buff=0.15).move_to(DOWN * 0.3)
            self.play(Write(t[0]), FadeIn(t[1]), run_time=0.7)
        self.clear()


class Math(MLReel):
    def construct(self):
        names = ["slept well", "raining", "friend coming"]
        xs = [1, 1, 0]
        ws = ["+0.6", "−0.4", "+0.5"]
        ins = VGroup(*[VGroup(label(n, size=22, color=T.MUTED),
                              Circle(radius=0.32, stroke_color=T.NORMAL, stroke_width=3, fill_color=T.PANEL,
                                     fill_opacity=1)).arrange(DOWN, buff=0.08) for n in names])
        ins.arrange(DOWN, buff=0.35).move_to(UP * 2.4 + LEFT * 2.5)
        vals = VGroup(*[label(str(x), size=28).move_to(i[1]) for x, i in zip(xs, ins)])
        s = Circle(radius=0.55, stroke_color=T.PROGRESS, stroke_width=4, fill_color=T.PANEL, fill_opacity=1)
        s.move_to(UP * 2.4 + RIGHT * 0.6)
        sl = label("Σ", size=40, color=T.PROGRESS).move_to(s)
        edges = VGroup(*[Line(i[1].get_right(), s.get_left(), buff=0.05, color=T.MUTED, stroke_width=3) for i in ins])
        wl = VGroup(*[label(w, size=24, color=T.SUCCESS if "+" in w else T.FAILURE).move_to(e.point_from_proportion(0.5)
                                                                                         + UP * 0.22)
                      for w, e in zip(ws, edges)])
        with self.voiceover("m1"):
            self.play(LaggedStart(*[FadeIn(i) for i in ins], lag_ratio=0.3), run_time=1.0)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(v, scale=0.5) for v in vals], lag_ratio=0.3), run_time=0.9)
        with self.voiceover("m2"):
            self.play(FadeIn(s), FadeIn(sl), Create(edges), run_time=0.6)
            for k, f in enumerate((0.3, 0.55, 0.8)):
                self.until(f)
                self.play(FadeIn(wl[k]), run_time=0.3)
        calc = Text("0.6 − 0.4 + 0 − 0.1 = 0.1", font=T.FONT, font_size=34, color=T.FG).move_to(DOWN * 0.1)
        bias = tag("bias −0.1", T.MUTED, 22).next_to(s, UP, buff=0.2)
        with self.voiceover("m3"):
            self.play(FadeIn(bias), run_time=0.4)
            self.play(*[ShowPassingFlash(e.copy().set_color(T.PROGRESS).set_stroke(width=6), time_width=0.5)
                        for e in edges], run_time=0.7)
            self.until(0.3)
            self.play(Write(calc), run_time=1.0)
        step = VGroup(Line(LEFT * 0.4, ORIGIN, color=T.PROGRESS, stroke_width=4),
                      Line(ORIGIN, UP * 0.5, color=T.PROGRESS, stroke_width=4),
                      Line(UP * 0.5, UP * 0.5 + RIGHT * 0.4, color=T.PROGRESS, stroke_width=4))
        box = RoundedRectangle(width=1.2, height=1.0, corner_radius=0.12, stroke_color=T.PROGRESS, stroke_width=3)
        stp = VGroup(box, step.move_to(box)).next_to(s, RIGHT, buff=0.5)
        ar = Arrow(s.get_right(), stp.get_left(), buff=0.05, color=T.MUTED, stroke_width=3)
        out = tag("1: go!", T.SUCCESS, 28).next_to(stp, DOWN, buff=0.3)
        with self.voiceover("m4"):
            self.play(GrowArrow(ar), FadeIn(stp), run_time=0.6)
            self.until(0.35)
            self.play(FadeIn(out, scale=0.9), run_time=0.4)
            self.until(0.7)
            f = Text("output = step( Σ wᵢxᵢ + b )", font=T.FONT, font_size=32, color=T.PROGRESS).move_to(DOWN * 1.2)
            self.play(Write(f), run_time=0.8)
        self.clear()


class Learn(MLReel):
    def construct(self):
        h = heading("Learning rule")
        cases = VGroup(VGroup(tag("right", T.SUCCESS, 26), label("do nothing", size=26)).arrange(RIGHT, buff=0.3),
                       VGroup(tag("wrong", T.FAILURE, 26), label("nudge the weights", size=26)).arrange(RIGHT, buff=0.3))
        cases.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(UP * 3.8)
        rule = Text("w ← w + lr × (target − output) × x", font=T.FONT, font_size=30, color=T.PROGRESS).move_to(UP * 2.6)
        with self.voiceover("l1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.15)
            self.play(FadeIn(cases[0]), run_time=0.4)
            self.until(0.35)
            self.play(FadeIn(cases[1]), run_time=0.4)
            self.until(0.55)
            self.play(Write(rule), run_time=1.0)
        axs = VGroup()
        for name, ones in (("AND", [(1, 1)]), ("OR", [(0, 1), (1, 0), (1, 1)])):
            ax = plot_axes(x_range=(-0.5, 1.5, 1), y_range=(-0.5, 1.5, 1), width=2.6, height=2.6)
            ds = VGroup(*[Dot(ax.c2p(x, y), radius=0.12, color=T.SUCCESS if (x, y) in ones else T.FAILURE)
                          for x in (0, 1) for y in (0, 1)])
            if name == "AND":
                ln = Line(ax.c2p(1.5, 0.2), ax.c2p(0.2, 1.5), color=T.PROGRESS, stroke_width=4)
            else:
                ln = Line(ax.c2p(0.8, -0.4), ax.c2p(-0.4, 0.8), color=T.PROGRESS, stroke_width=4)
            axs.add(VGroup(ax, ds, ln, tag(name, T.NORMAL, 24).next_to(ax, DOWN, buff=0.15)))
        axs.arrange(RIGHT, buff=0.6).move_to(UP * 0.2)
        with self.voiceover("l2"):
            self.play(FadeIn(axs[0][0]), FadeIn(axs[0][1]), FadeIn(axs[0][3]), FadeIn(axs[1][0]), FadeIn(axs[1][1]),
                      FadeIn(axs[1][3]), run_time=0.6)
            self.until(0.3)
            self.play(Create(axs[0][2]), Create(axs[1][2]), run_time=0.8)
        self.clear()


class XOR(MLReel):
    def construct(self):
        h = heading("The XOR problem")
        ax = plot_axes(x_range=(-0.5, 1.5, 1), y_range=(-0.5, 1.5, 1), width=4.2, height=4.2).move_to(UP * 2.4)
        ones = [(0, 1), (1, 0)]
        ds = VGroup(*[Dot(ax.c2p(x, y), radius=0.16, color=T.SUCCESS if (x, y) in ones else T.FAILURE)
                      for x in (0, 1) for y in (0, 1)])
        with self.voiceover("x1"):
            self.play(Write(h), FadeIn(ax), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in ds], lag_ratio=0.2), run_time=0.8)
            self.until(0.55)
            for p, q in (((-0.5, 0.9), (1.5, 0.3)), ((0.4, -0.5), (0.9, 1.5)), ((-0.5, 1.2), (1.2, -0.5))):
                ln = Line(ax.c2p(*p), ax.c2p(*q), color=T.FAILURE, stroke_width=3)
                self.play(Create(ln), run_time=0.3)
                self.play(FadeOut(ln), run_time=0.2)
            no = tag("no single line works", T.FAILURE, 26).move_to(DOWN * 0.3)
            self.play(FadeIn(no), run_time=0.3)
        with self.voiceover("x2"):
            w = tag("1969 → first AI winter", T.NORMAL, 26).move_to(DOWN * 0.3)
            self.play(ReplacementTransform(no, w), run_time=0.4)
            self.until(0.45)
            l1 = Line(ax.c2p(-0.5, 1.0), ax.c2p(1.0, -0.5), color=T.PROGRESS, stroke_width=4)
            l2 = Line(ax.c2p(0.0, 1.5), ax.c2p(1.5, 0.0), color=T.PROGRESS, stroke_width=4)
            self.play(Create(l1), Create(l2), run_time=0.8)
            fix = tag("stack layers → two lines", T.SUCCESS, 28).move_to(DOWN * 1.2)
            self.play(FadeIn(fix, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Weighted sum + bias", T.NORMAL), ("Step → 0 or 1", T.PROGRESS),
                          ("Nudge weights when wrong", T.SUCCESS), ("One line only: no XOR", T.FAILURE)],
                   "o2", "What weights and bias make a\nperceptron compute AND?",
                   "Neural networks: the forward pass", 20)
