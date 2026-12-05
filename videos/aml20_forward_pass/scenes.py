"""AI/ML Playlist #20: Neural networks: forward pass visualized (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, NeuralNet, series_badge

T.apply(vertical=True)

SEVEN = ["........", "..######", ".......#", "......#.", ".....#..", "....#...", "...#....", "...#...."]


def digit_grid(cell=0.32):
    g = VGroup()
    for r, row in enumerate(SEVEN):
        for c, ch in enumerate(row):
            sq = Square(cell, stroke_color=T.MUTED, stroke_width=0.8,
                        fill_color=T.FG if ch == "#" else T.PANEL, fill_opacity=1)
            sq.move_to([c * cell, -r * cell, 0])
            g.add(sq)
    return g.center()


def net():
    n = NeuralNet([6, 5, 4, 3], width=5.6, height=3.6, r=0.2,
                  colors=[T.MUTED, T.NORMAL, T.NORMAL, T.SUCCESS]).move_to(UP * 2.3)
    return n


class Hook(MLReel):
    def construct(self):
        badge = series_badge(20).move_to(UP * 4.9)
        d = digit_grid(0.42).move_to(UP * 2.8)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(d, lag_ratio=0.01), run_time=1.0)
            self.until(0.5)
            q = big_text("How does a network read it?", T.PROGRESS, 34).move_to(DOWN * 0.4)
            self.play(Write(q), run_time=0.7)
        self.clear()


class Input(MLReel):
    def construct(self):
        d = digit_grid(0.36).move_to(UP * 3.3)
        dl = label("28 × 28 pixels (shown simplified)", size=24, color=T.MUTED).next_to(d, DOWN, buff=0.2)
        with self.voiceover("i1"):
            self.play(FadeIn(d), FadeIn(dl), run_time=0.6)
            self.until(0.3)
            nums = VGroup(*[label("1" if sq.get_fill_color().to_hex().upper() == T.FG.upper() else "0", size=16,
                                  color=T.FG).move_to(sq) for sq in d])
            self.play(FadeIn(nums), run_time=0.6)
            self.until(0.55)
            col = VGroup(*[Circle(radius=0.11, stroke_color=T.MUTED, stroke_width=2,
                                  fill_color=T.FG if i in (2, 5, 9) else T.PANEL, fill_opacity=1) for i in range(14)])
            col.arrange(RIGHT, buff=0.08).move_to(UP * 0.4)
            dots = label("...", size=30, color=T.MUTED).next_to(col, RIGHT, buff=0.1)
            self.play(ReplacementTransform(VGroup(d.copy(), nums.copy()), col), FadeIn(dots), run_time=1.0)
            t = tag("784 inputs = input layer", T.NORMAL, 28).move_to(DOWN * 0.6)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Layers(MLReel):
    def construct(self):
        n = net()
        names = VGroup(*[label(t, size=22, color=c).next_to(layer, DOWN, buff=0.3)
                         for t, c, layer in zip(("784", "128", "64", "10"), (T.MUTED, T.NORMAL, T.NORMAL, T.SUCCESS),
                                                n.layers)])
        kinds = VGroup(label("input", size=20, color=T.MUTED).next_to(names[0], DOWN, buff=0.1),
                       label("hidden", size=20, color=T.NORMAL).next_to(VGroup(names[1], names[2]), DOWN, buff=0.1),
                       label("output", size=20, color=T.SUCCESS).next_to(names[3], DOWN, buff=0.1))
        with self.voiceover("n1"):
            self.play(FadeIn(n.layers[0]), FadeIn(names[0]), FadeIn(kinds[0]), run_time=0.5)
            self.until(0.2)
            self.play(Create(n.edges[0]), FadeIn(n.layers[1]), FadeIn(names[1]), run_time=0.8)
            self.play(Create(n.edges[1]), FadeIn(n.layers[2]), FadeIn(names[2]), FadeIn(kinds[1]), run_time=0.8)
        with self.voiceover("n2"):
            self.play(Create(n.edges[2]), FadeIn(n.layers[3]), FadeIn(names[3]), FadeIn(kinds[2]), run_time=0.8)
            digits = VGroup(*[label(s, size=20, color=T.SUCCESS).next_to(c, RIGHT, buff=0.12)
                              for s, c in zip(("0", "...", "9"), n.layers[3])])
            self.play(FadeIn(digits), run_time=0.4)
        self.wait(0.2)


class Flow(MLReel):
    def construct(self):
        n = net()
        self.add(n)
        one = n.layers[1][1]
        with self.voiceover("f1"):
            self.play(*[e.animate.set_stroke(opacity=0.12) for e in n.edges], run_time=0.4)
            inc = VGroup(*[Line(p.get_center(), one.get_center(), buff=0.2, color=T.PROGRESS, stroke_width=3)
                           for p in n.layers[0]])
            self.play(Create(inc), one.animate.set_fill(T.PROGRESS, opacity=0.5), run_time=0.8)
            f = Text("Σ w·x + b  →  activation", font=T.FONT, font_size=30, color=T.PROGRESS).move_to(DOWN * 0.4)
            self.play(Write(f), run_time=0.8)
            self.until(0.7)
            sm = tag("smooth, not a hard step", T.MUTED, 24).move_to(DOWN * 1.3)
            self.play(FadeIn(sm), run_time=0.4)
        with self.voiceover("f2"):
            self.play(FadeOut(inc), FadeOut(f), FadeOut(sm), one.animate.set_fill(T.PANEL, opacity=1), run_time=0.4)
            for k in range(3):
                pulses = [ShowPassingFlash(e.copy().set_stroke(T.SUCCESS, width=3, opacity=1), time_width=0.6)
                          for e in n.edges[k]]
                self.play(*pulses, *[c.animate.set_fill(T.SUCCESS, opacity=0.5) for c in n.layers[k + 1]], run_time=0.6)
        with self.voiceover("f3"):
            m = Text("h = activation( W x + b )", font=T.FONT, font_size=34, color=T.FG).move_to(DOWN * 0.4)
            self.play(Write(m), run_time=0.9)
            self.until(0.5)
            gpu = tag("one matrix multiply → GPUs", T.SUCCESS, 26).move_to(DOWN * 1.3)
            self.play(FadeIn(gpu), run_time=0.4)
        self.clear()


class Output(MLReel):
    def construct(self):
        h = heading("Softmax output")
        probs = [("7", 0.92, T.SUCCESS), ("1", 0.05, T.MUTED), ("9", 0.02, T.MUTED), ("others", 0.01, T.MUTED)]
        rows = VGroup()
        for n, p, c in probs:
            r = VGroup(label(n, size=28).set_width(min(1.0, 0.25 * len(n))),
                       Rectangle(width=max(0.05, 5.0 * p), height=0.45, stroke_width=0, fill_color=c, fill_opacity=0.85),
                       label(f"{int(p * 100)}%", size=24))
            r[1].move_to(LEFT * 1.8, aligned_edge=LEFT)
            r[0].next_to(r[1], LEFT, buff=0.25)
            r[2].next_to(r[1], RIGHT, buff=0.15)
            rows.add(r)
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(UP * 2.8)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(r[0]) for r in rows], lag_ratio=0.1), run_time=0.4)
            self.until(0.35)
            self.play(*[GrowFromEdge(r[1], LEFT) for r in rows], *[FadeIn(r[2]) for r in rows], run_time=0.9)
            self.until(0.85)
            say = tag("It's a 7", T.SUCCESS, 32).move_to(UP * 0.7)
            self.play(FadeIn(say, scale=0.9), run_time=0.4)
        with self.voiceover("s2"):
            cnt = VGroup(label("this net:", size=28, color=T.MUTED), big_text("109,386 weights", T.NORMAL, 36))
            cnt.arrange(DOWN, buff=0.1).move_to(DOWN * 0.4)
            self.play(FadeIn(cnt), run_time=0.6)
            self.until(0.5)
            gpt = tag("GPT-3: 175,000,000,000", T.PROGRESS, 28).move_to(DOWN * 1.55)
            self.play(FadeIn(gpt, scale=0.9), run_time=0.5)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Pixels → input layer", T.MUTED), ("Weighted sums + activations", T.NORMAL),
                          ("Layer = matrix multiply", T.PROGRESS), ("Softmax → probabilities", T.SUCCESS)],
                   "o2", "784 inputs → 128 neurons.\nHow many weights and biases?",
                   "Backpropagation, step by step", 21)
