"""AI/ML Playlist #24: Vanishing and exploding gradients (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

N = 10


def layer_row(y=3.4):
    boxes = VGroup(*[RoundedRectangle(width=0.5, height=1.1, corner_radius=0.08, stroke_color=T.NORMAL, stroke_width=2,
                                      fill_color=T.PANEL, fill_opacity=1) for _ in range(N)])
    boxes.arrange(RIGHT, buff=0.16).move_to(UP * y)
    return boxes


def grad_bars(boxes, sizes, color, base_y):
    g = VGroup()
    for b, s in zip(boxes, sizes):
        h = max(0.03, min(2.4, s))
        r = Rectangle(width=0.36, height=h, stroke_width=0, fill_color=color, fill_opacity=0.85)
        r.move_to([b.get_x(), base_y + h / 2, 0])
        g.add(r)
    return g


class Hook(MLReel):
    def construct(self):
        badge = series_badge(24).move_to(UP * 4.9)
        boxes = layer_row()
        lab = VGroup(label("first layers", size=22, color=T.MUTED).next_to(boxes[:3], DOWN, buff=0.15),
                     label("last layers", size=22, color=T.MUTED).next_to(boxes[-3:], DOWN, buff=0.15))
        with self.voiceover("h1"):
            self.play(FadeIn(badge), LaggedStart(*[FadeIn(b) for b in boxes], lag_ratio=0.05), FadeIn(lab), run_time=1.0)
            self.until(0.45)
            self.play(*[b.animate.set_fill(T.SUCCESS, opacity=0.5) for b in boxes[-4:]], run_time=0.6)
            self.until(0.7)
            stuck = tag("barely change", T.FAILURE, 26).move_to(UP * 1.7 + LEFT * 1.8)
            self.play(FadeIn(stuck), *[Wiggle(b) for b in boxes[:3]], run_time=0.8)
        with self.voiceover("h2"):
            back = Arrow(boxes[-1].get_bottom() + DOWN * 1.8, boxes[0].get_bottom() + DOWN * 1.8, buff=0,
                         color=T.FAILURE, stroke_width=5)
            back.set_stroke(opacity=1)
            self.play(GrowArrow(back), run_time=0.8)
            self.play(back.animate.set_stroke(opacity=0.1), run_time=0.6)
            t = big_text("Vanishing gradients", T.FAILURE, 40).move_to(DOWN * 0.8)
            self.play(Write(t), run_time=0.5)
        self.clear()


class Vanish(MLReel):
    def construct(self):
        h = heading("Vanishing")
        boxes = layer_row(3.6)
        with self.voiceover("v1"):
            self.play(Write(h), FadeIn(boxes), run_time=0.6)
            f = Text("sigmoid slope ≤ 0.25", font=T.FONT, font_size=32, color=T.FAILURE).move_to(UP * 2.4)
            self.until(0.5)
            self.play(Write(f), run_time=0.7)
        sizes = [2.4 * 0.55 ** (N - 1 - i) for i in range(N)]
        bars = grad_bars(boxes, sizes, T.FAILURE, -0.3)
        base = Line(LEFT * 3.4, RIGHT * 3.4, color=T.MUTED).move_to(DOWN * 0.3)
        gl = label("gradient size", size=22, color=T.MUTED).next_to(base, DOWN, buff=0.1)
        with self.voiceover("v2"):
            self.play(Create(base), FadeIn(gl), run_time=0.3)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in reversed(bars)], lag_ratio=0.12), run_time=1.4)
            m = Text("0.25²⁰ ≈ 0.000000000001", font=T.FONT, font_size=30, color=T.FG).move_to(DOWN * 1.3)
            self.until(0.35)
            self.play(Write(m), run_time=0.9)
            self.until(0.75)
            self.play(*[boxes[i].animate.set_stroke(T.FAILURE, width=3) for i in range(3)], run_time=0.5)
        self.clear()


class Explode(MLReel):
    def construct(self):
        h = heading("Exploding")
        boxes = layer_row(3.6)
        sizes = [0.12 * 1.5 ** (N - 1 - i) for i in range(N)]
        bars = grad_bars(boxes, sizes, T.PROGRESS, -0.3)
        base = Line(LEFT * 3.4, RIGHT * 3.4, color=T.MUTED).move_to(DOWN * 0.3)
        with self.voiceover("e1"):
            self.play(Write(h), FadeIn(boxes), Create(base), run_time=0.6)
            f = Text("1.5⁵⁰ ≈ 637,000,000", font=T.FONT, font_size=32, color=T.PROGRESS).move_to(UP * 2.4)
            self.until(0.3)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in reversed(bars)], lag_ratio=0.12), run_time=1.4)
            self.until(0.6)
            self.play(Write(f), run_time=0.8)
        with self.voiceover("e2"):
            loss = VGroup(label("loss:", size=30, color=T.MUTED), label("2.3 → 41 → 9e8 → NaN", size=32, color=T.FAILURE))
            loss.arrange(RIGHT, buff=0.2).move_to(DOWN * 1.1)
            self.play(FadeIn(loss), run_time=0.6)
            self.play(Wiggle(loss[1]), run_time=0.6)
            self.until(0.7)
            w = tag("common in RNNs and huge models", T.MUTED, 24).move_to(DOWN * 1.8)
            self.play(FadeIn(w), run_time=0.4)
        self.clear()


class Fixes(MLReel):
    def construct(self):
        h = heading("The fixes")
        items = [("ReLU / GELU activations", T.SUCCESS, "#22"), ("careful weight init", T.SUCCESS, "#26"),
                 ("normalisation layers", T.NORMAL, "#25"), ("skip connections (ResNet)", T.NORMAL, "#31"),
                 ("gradient clipping", T.PROGRESS, "exploding")]
        rows = VGroup(*[VGroup(tag(t, c, 26), label(r, size=20, color=T.MUTED)).arrange(RIGHT, buff=0.2)
                        for t, c, r in items]).arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(UP * 2.6)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.35)
            self.play(FadeIn(rows[0], shift=UP * 0.1), run_time=0.4)
            self.until(0.65)
            self.play(FadeIn(rows[1], shift=UP * 0.1), run_time=0.4)
        with self.voiceover("f2"):
            self.play(FadeIn(rows[2], shift=UP * 0.1), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(rows[3], shift=UP * 0.1), run_time=0.4)
            hw = CurvedArrow(RIGHT * 2.5 + DOWN * 0.6, LEFT * 2.5 + DOWN * 0.6, angle=-PI / 3, color=T.SUCCESS)
            hl = label("gradient highway", size=22, color=T.SUCCESS).next_to(hw, DOWN, buff=0.1)
            self.play(Create(hw), FadeIn(hl), run_time=0.7)
            self.until(0.7)
            self.play(FadeIn(rows[4], shift=UP * 0.1), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Many multiplications", T.NORMAL), ("Tiny factors → vanish", T.FAILURE),
                          ("Big factors → explode", T.PROGRESS), ("Fix: ReLU, init, norm, skips", T.SUCCESS)],
                   "o2", "Gradient clipping fixes exploding gradients.\nWhy can't it fix vanishing ones?",
                   "Batch Norm, Layer Norm and Dropout", 25)
