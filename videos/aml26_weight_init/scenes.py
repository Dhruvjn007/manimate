"""AI/ML Playlist #26: Weight initialization (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Table, big_text, tag
from common.ml import MLReel, NeuralNet, series_badge

T.apply(vertical=True)


def spread_row(stds, color, y, title):
    """One row: ten small 'histogram' bars (height ~ spread of activations per layer)."""
    bars = VGroup()
    for s in stds:
        h = max(0.04, min(1.3, s))
        bars.add(Rectangle(width=0.42, height=h, stroke_width=0, fill_color=color, fill_opacity=0.85))
    bars.arrange(RIGHT, buff=0.18, aligned_edge=DOWN)
    base = Line(bars.get_corner(DL) + LEFT * 0.1, bars.get_corner(DR) + RIGHT * 0.1, color=T.MUTED, stroke_width=1.5)
    g = VGroup(bars, base)
    t = tag(title, color, 22).next_to(g, LEFT, buff=0.25)
    full = VGroup(t, g)
    full.move_to(UP * y)
    if full.width > 7.1:
        full.scale_to_fit_width(7.1)
    return full


class Hook(MLReel):
    def construct(self):
        badge = series_badge(26).move_to(UP * 4.9)
        n = NeuralNet([3, 4, 2], width=4.6, height=2.6, r=0.22).move_to(UP * 2.9)
        zeros = VGroup(*[label("0", size=20, color=T.FAILURE).move_to(e.point_from_proportion(0.5))
                         for e in n.edges[0][::3]])
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(n), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(zeros), run_time=0.5)
        with self.voiceover("h2"):
            self.play(*[c.animate.set_fill(T.PROGRESS, opacity=0.6) for c in n.layers[1]], run_time=0.6)
            same = tag("all neurons identical", T.FAILURE, 26).move_to(UP * 0.9)
            self.play(FadeIn(same), run_time=0.4)
            self.until(0.6)
            t = big_text("100 neurons = 1 neuron", T.FAILURE, 34).move_to(DOWN * 0.1)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Scale(MLReel):
    def construct(self):
        h = heading("Signal through 10 layers")
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.5)
            ll = label("layer 1 → layer 10", size=24, color=T.MUTED).move_to(UP * 4.1)
            self.play(FadeIn(ll), run_time=0.4)
        small = spread_row([1.2 * 0.5 ** i for i in range(10)], T.NORMAL, 3.1, "too small")
        with self.voiceover("s2"):
            self.play(FadeIn(small[0]), Create(small[1][1]),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in small[1][0]], lag_ratio=0.1), run_time=1.2)
            v = label("→ vanish", size=24, color=T.NORMAL).next_to(small, DOWN, buff=0.1).align_to(small, RIGHT)
            self.play(FadeIn(v), run_time=0.3)
        big = spread_row([0.06 * 1.45 ** i for i in range(10)], T.FAILURE, 1.3, "too big")
        with self.voiceover("s3"):
            self.play(FadeIn(big[0]), Create(big[1][1]),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in big[1][0]], lag_ratio=0.1), run_time=1.2)
            e = label("→ explode", size=24, color=T.FAILURE).next_to(big, DOWN, buff=0.1).align_to(big, RIGHT)
            self.play(FadeIn(e), run_time=0.3)
        good = spread_row([0.75 + 0.05 * ((-1) ** i) for i in range(10)], T.SUCCESS, -0.5, "just right")
        with self.voiceover("s4"):
            self.play(FadeIn(good[0]), Create(good[1][1]),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in good[1][0]], lag_ratio=0.1), run_time=1.2)
            s = label("→ steady", size=24, color=T.SUCCESS).next_to(good, DOWN, buff=0.1).align_to(good, RIGHT)
            self.play(FadeIn(s), run_time=0.3)
        self.clear()


class Rules(MLReel):
    def construct(self):
        h = heading("Scale by fan-in")
        n = NeuralNet([5, 1], width=2.6, height=2.4, r=0.18).move_to(UP * 3.0 + LEFT * 1.6)
        fl = label("fan-in = 5", size=26, color=T.PROGRESS).next_to(n, RIGHT, buff=0.4)
        with self.voiceover("x1"):
            self.play(Write(h), FadeIn(n), run_time=0.6)
            self.until(0.45)
            self.play(FadeIn(fl), run_time=0.4)
            r = tag("more inputs → smaller weights", T.NORMAL, 24).move_to(UP * 1.3)
            self.play(FadeIn(r), run_time=0.4)
        tb = Table(["name", "variance", "for"], [["Xavier / Glorot", "1 / fan_in", "tanh, sigmoid"],
                                                ["He / Kaiming", "2 / fan_in", "ReLU"]],
                   col_w=[2.6, 2.0, 2.4], row_h=0.75, size=26).move_to(DOWN * 0.45)
        with self.voiceover("x2"):
            self.play(FadeIn(tb.rows[0]), run_time=0.3)
            self.until(0.1)
            self.play(FadeIn(tb.rows[1]), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(tb.rows[2]), run_time=0.4)
            self.until(0.8)
            self.play(tb.highlight(2, T.SUCCESS, 0.25), run_time=0.4)
        with self.voiceover("x3"):
            self.play(FadeOut(n), FadeOut(fl), FadeOut(r), tb.animate.move_to(UP * 3.3), run_time=0.5)
            pt = tag("PyTorch does this by default", T.SUCCESS, 26).move_to(UP * 1.6)
            self.play(FadeIn(pt), run_time=0.4)
            self.until(0.55)
            g = tag("GPT: normal(0, 0.02)", T.PROGRESS, 26).move_to(UP * 0.7)
            self.play(FadeIn(g), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Random, never all equal", T.FAILURE), ("Scale by fan-in", T.PROGRESS),
                          ("Xavier for tanh", T.NORMAL), ("He for ReLU", T.SUCCESS)],
                   "o2", "Why does setting every weight to 0.5\nfail just like setting them to 0?",
                   "Your first network in PyTorch", 27)
