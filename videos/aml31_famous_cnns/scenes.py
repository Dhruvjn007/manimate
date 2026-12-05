"""AI/ML Playlist #31: Famous CNNs: LeNet -> AlexNet -> VGG -> ResNet (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag
from common.ml import MLReel, plot_axes, series_badge

T.apply(vertical=True)


def layers_strip(kinds, w=0.38, h=1.6, y=2.4):
    """kinds: string of 'c' (conv), 'p' (pool), 'd' (dense)."""
    cols = {"c": T.NORMAL, "p": T.PROGRESS, "d": T.SUCCESS}
    hs = {"c": h, "p": h * 0.7, "d": h * 0.5}
    g = VGroup(*[RoundedRectangle(width=w, height=hs[k], corner_radius=0.05, stroke_color=cols[k], stroke_width=2,
                                  fill_color=cols[k], fill_opacity=0.3) for k in kinds])
    g.arrange(RIGHT, buff=0.08).move_to(UP * y)
    if g.width > 7.0:
        g.scale_to_fit_width(7.0)
    return g


def card(year, name, stats, color):
    t = VGroup(label(year, size=26, color=T.MUTED), Text(name, font=T.FONT, font_size=48, color=color, weight="BOLD"))
    t.arrange(DOWN, buff=0.1).move_to(UP * 4.2)
    s = VGroup(*[tag(x, color, 24) for x in stats]).arrange(RIGHT, buff=0.15)
    if s.width > 7.1:
        s.scale_to_fit_width(7.1)
    s.move_to(UP * 0.8)
    return t, s


def legend():
    g = VGroup(tag("conv", T.NORMAL, 20), tag("pool", T.PROGRESS, 20), tag("dense", T.SUCCESS, 20)).arrange(RIGHT, buff=0.2)
    return g.move_to(DOWN * 0.1)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(31).move_to(UP * 4.9)
        bars = VGroup(Rectangle(width=1.4, height=2.6, stroke_width=0, fill_color=T.MUTED, fill_opacity=0.8),
                      Rectangle(width=1.4, height=1.6, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.9))
        bars.arrange(RIGHT, buff=0.8, aligned_edge=DOWN).move_to(UP * 2.5)
        labs = VGroup(label("2011: 26%", size=26, color=T.MUTED).next_to(bars[0], DOWN, buff=0.15),
                      label("2012: 16%", size=26, color=T.SUCCESS).next_to(bars[1], DOWN, buff=0.15))
        title = label("ImageNet error", size=28, color=T.MUTED).next_to(bars, UP, buff=0.2)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(title), GrowFromEdge(bars[0], DOWN), FadeIn(labs[0]), run_time=0.8)
            self.until(0.25)
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(labs[1]), run_time=0.7)
            self.until(0.75)
            t = big_text("The CNN family tree", T.PROGRESS, 38).move_to(DOWN * 0.3)
            self.play(Write(t), run_time=0.6)
        self.clear()


class LeNet(MLReel):
    def construct(self):
        t, s = card("1998", "LeNet-5", ["2 conv + 3 dense", "~60K weights", "cheque digits"], T.NORMAL)
        strip = layers_strip("cpcpddd")
        with self.voiceover("l1"):
            self.play(FadeIn(t), run_time=0.5)
            self.until(0.2)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in strip], lag_ratio=0.1), FadeIn(legend()), run_time=0.9)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.1) for x in s], lag_ratio=0.3), run_time=0.9)
        self.clear()


class AlexNet(MLReel):
    def construct(self):
        t, s = card("2012", "AlexNet", ["8 layers", "60M weights", "ReLU + dropout", "2 GPUs"], T.FAILURE)
        strip = layers_strip("cpcpcccpddd")
        with self.voiceover("a1"):
            self.play(FadeIn(t), run_time=0.5)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in strip], lag_ratio=0.08), FadeIn(legend()), run_time=0.9)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.1) for x in s], lag_ratio=0.3), run_time=1.0)
            self.until(0.75)
            w = tag("won ImageNet by a huge margin", T.SUCCESS, 26).move_to(DOWN * 1.1)
            self.play(FadeIn(w), run_time=0.4)
        self.clear()


class VGG(MLReel):
    def construct(self):
        t, s = card("2014", "VGG", ["only 3×3 convs", "16–19 layers", "138M weights"], T.PROGRESS)
        strip = layers_strip("ccpccpcccpcccpcccpddd", w=0.28)
        with self.voiceover("v1"):
            self.play(FadeIn(t), run_time=0.5)
            self.until(0.15)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in strip], lag_ratio=0.05), FadeIn(legend()), run_time=1.0)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.1) for x in s], lag_ratio=0.3), run_time=0.9)
        self.clear()


class Problem(MLReel):
    def construct(self):
        h = heading("Deeper = better?")
        ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=5.6, height=3.6, x_label="training steps",
                       y_label="training error").move_to(UP * 2.4)
        a = ax.plot(lambda x: 8 * np.exp(-x / 2.5) + 1.5, x_range=[0, 10], color=T.SUCCESS, stroke_width=4)
        b = ax.plot(lambda x: 8 * np.exp(-x / 2.5) + 3.0, x_range=[0, 10], color=T.FAILURE, stroke_width=4)
        with self.voiceover("p1"):
            self.play(Write(h), Create(ax), run_time=0.6)
            self.until(0.15)
            self.play(Create(a), run_time=0.8)
            self.play(Create(b), run_time=0.8)
            leg = VGroup(tag("20 layers", T.SUCCESS, 22), tag("56 layers", T.FAILURE, 22)).arrange(RIGHT, buff=0.3)
            leg.move_to(DOWN * 0.1)
            self.play(FadeIn(leg), run_time=0.3)
            self.until(0.7)
            n = tag("not overfitting: hard to train", T.FAILURE, 24).move_to(DOWN * 1.0)
            self.play(FadeIn(n), run_time=0.4)
        self.clear()


class ResNet(MLReel):
    def construct(self):
        t = VGroup(label("2015", size=26, color=T.MUTED),
                   Text("ResNet", font=T.FONT, font_size=48, color=T.SUCCESS, weight="BOLD")).arrange(DOWN, buff=0.1)
        t.move_to(UP * 4.3)
        x_in = tag("x", T.NORMAL, 28).move_to(UP * 3.1)
        l1 = Step("conv + ReLU", width=2.6, height=0.6, size=22).move_to(UP * 2.2)
        l2 = Step("conv", width=2.6, height=0.6, size=22).move_to(UP * 1.3)
        plus = VGroup(Circle(radius=0.25, color=T.SUCCESS, stroke_width=3), label("+", size=30, color=T.SUCCESS)).move_to(UP * 0.4)
        out = tag("F(x) + x", T.SUCCESS, 28).move_to(DOWN * 0.45)
        arrows = VGroup(Arrow(x_in.get_bottom(), l1.get_top(), buff=0.05, color=T.MUTED, stroke_width=3),
                        Arrow(l1.get_bottom(), l2.get_top(), buff=0.05, color=T.MUTED, stroke_width=3),
                        Arrow(l2.get_bottom(), plus.get_top(), buff=0.05, color=T.MUTED, stroke_width=3),
                        Arrow(plus.get_bottom(), out.get_top(), buff=0.05, color=T.MUTED, stroke_width=3))
        skip = VMobject(color=T.SUCCESS, stroke_width=4).set_points_as_corners(
            [x_in.get_right(), x_in.get_right() + RIGHT * 1.8, plus.get_right() + RIGHT * 1.55, plus.get_right()])
        sl = label("skip", size=24, color=T.SUCCESS).next_to(skip, RIGHT, buff=0.1)
        with self.voiceover("r1"):
            self.play(FadeIn(t), run_time=0.5)
            self.play(FadeIn(x_in), GrowArrow(arrows[0]), FadeIn(l1), GrowArrow(arrows[1]), FadeIn(l2), run_time=0.8)
            self.until(0.4)
            self.play(Create(skip), FadeIn(sl), run_time=0.7)
            self.play(GrowArrow(arrows[2]), FadeIn(plus), GrowArrow(arrows[3]), FadeIn(out), run_time=0.6)
        with self.voiceover("r2"):
            z = label("F(x) = 0 → output = x", size=26, color=T.PROGRESS).move_to(DOWN * 1.2)
            self.play(FadeIn(z), run_time=0.5)
            self.until(0.55)
            self.play(ShowPassingFlash(skip.copy().set_stroke(T.FG, width=8), time_width=0.6), run_time=0.8)
            g = label("gradient highway", size=24, color=T.SUCCESS).move_to(DOWN * 1.75)
            self.play(FadeIn(g), run_time=0.3)
        with self.voiceover("r3"):
            self.play(FadeOut(VGroup(z, g)), run_time=0.3)
            r = VGroup(tag("152 layers", T.SUCCESS, 26), tag("3.6% error", T.SUCCESS, 26), tag("humans ≈ 5%", T.MUTED, 26))
            r.arrange(RIGHT, buff=0.2).move_to(DOWN * 1.4)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.1) for x in r], lag_ratio=0.3), run_time=1.0)
        self.clear()


class Timeline(MLReel):
    def construct(self):
        h = heading("ImageNet top-5 error")
        data = [("2011", 26), ("2012\nAlexNet", 16), ("2013", 12), ("2014\nVGG", 7.3), ("2015\nResNet", 3.6)]
        bars = VGroup()
        for i, (name, v) in enumerate(data):
            r = Rectangle(width=0.9, height=v * 0.12, stroke_width=0, fill_color=T.SUCCESS if v < 5 else T.NORMAL,
                          fill_opacity=0.85)
            r.move_to([-2.8 + i * 1.4, 1.2 + r.height / 2, 0])
            bars.add(VGroup(r, label(f"{v:g}%", size=22).next_to(r, UP, buff=0.08),
                            label(name, size=18, color=T.MUTED).next_to(r, DOWN, buff=0.1)))
        with self.voiceover("t1"):
            self.play(Write(h), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in bars], lag_ratio=0.2), run_time=1.5)
            self.until(0.6)
            s = tag("skip connections: now everywhere", T.SUCCESS, 26).move_to(DOWN * 0.3)
            self.play(FadeIn(s), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("LeNet: digits, 1998", T.NORMAL), ("AlexNet: the 2012 boom", T.FAILURE),
                          ("VGG: deep 3×3 stacks", T.PROGRESS), ("ResNet: skip connections", T.SUCCESS)],
                   "o2", "Why does adding x back make it easy\nfor a block to do nothing?",
                   "Transfer learning and fine-tuning", 32)
