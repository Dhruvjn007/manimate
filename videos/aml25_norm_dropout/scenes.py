"""AI/ML Playlist #25: Batch Norm, Layer Norm and Dropout (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, NeuralNet, series_badge

T.apply(vertical=True)

VALS = [[50, 0.2, 7], [42, 0.9, 3], [61, 0.4, 9], [47, 0.7, 5]]
BN = [[-0.1, -1.4, 0.4], [-1.2, 1.3, -1.3], [1.6, -0.6, 1.3], [-0.4, 0.6, -0.4]]
LN = [[1.4, -0.9, -0.5], [1.4, -0.9, -0.5], [1.4, -0.9, -0.5], [1.4, -0.8, -0.6]]


def grid(vals, cw=1.5, ch=0.6, size=26):
    g = VGroup()
    for r, row in enumerate(vals):
        for c, v in enumerate(row):
            box = Rectangle(width=cw, height=ch, stroke_color=T.NORMAL, stroke_width=1.5, fill_color=T.PANEL,
                            fill_opacity=1).move_to([c * cw, -r * ch, 0])
            g.add(VGroup(box, Text(f"{v:g}", font=T.FONT, font_size=size, color=T.FG).move_to(box)))
    g.center()
    g.rows, g.cols = len(vals), len(vals[0])
    g.cell = lambda r, c: g[r * g.cols + c]
    return g


def headers(g, names):
    return VGroup(*[label(n, size=22, color=T.MUTED).next_to(g.cell(0, c), UP, buff=0.12) for c, n in enumerate(names)])


class Hook(MLReel):
    def construct(self):
        badge = series_badge(25).move_to(UP * 4.9)
        b1 = VGroup(label("batch 1 mean", size=26, color=T.MUTED), big_text("50", T.FAILURE, 48)).arrange(DOWN, buff=0.1)
        b2 = VGroup(label("batch 2 mean", size=26, color=T.MUTED), big_text("0.3", T.NORMAL, 48)).arrange(DOWN, buff=0.1)
        VGroup(b1, b2).arrange(RIGHT, buff=1.2).move_to(UP * 3.5)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), run_time=0.3)
            self.until(0.45)
            self.play(FadeIn(b1, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(b2, shift=UP * 0.2), run_time=0.5)
        with self.voiceover("h2"):
            tgt = Circle(radius=0.4, color=T.PROGRESS, stroke_width=4).move_to(UP * 1.6 + LEFT * 1.5)
            self.play(Create(tgt), run_time=0.3)
            self.play(tgt.animate.shift(RIGHT * 3), run_time=0.5)
            self.play(tgt.animate.shift(LEFT * 2), run_time=0.4)
            self.until(0.55)
            t = big_text("Normalisation", T.SUCCESS, 42).move_to(UP * 0.2)
            self.play(Write(t), run_time=0.6)
        self.clear()


class BatchNorm(MLReel):
    def construct(self):
        h = heading("Batch Norm")
        g = grid(VALS).move_to(UP * 2.6)
        hd = headers(g, ["feature 1", "feature 2", "feature 3"])
        rl = VGroup(*[label(f"ex {i + 1}", size=20, color=T.MUTED).next_to(g.cell(i, 0), LEFT, buff=0.12) for i in range(4)])
        col = SurroundingRectangle(VGroup(*[g.cell(r, 0) for r in range(4)]), color=T.PROGRESS, buff=0.05)
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(g), FadeIn(hd), FadeIn(rl), run_time=0.7)
            self.play(Create(col), run_time=0.4)
            f = Text("(x − batch mean) / std", font=T.FONT, font_size=30, color=T.PROGRESS).move_to(UP * 0.6)
            self.until(0.3)
            self.play(Write(f), run_time=0.8)
            self.until(0.6)
            self.play(*[Transform(g.cell(r, c)[1], Text(f"{BN[r][c]:g}", font=T.FONT, font_size=26, color=T.SUCCESS)
                                  .move_to(g.cell(r, c)[0])) for r in range(4) for c in range(3)],
                      col.animate.stretch_to_fit_width(g.width + 0.1).move_to(g), run_time=1.0)
        with self.voiceover("b2"):
            gb = Text("y = γ · x̂ + β", font=T.FONT, font_size=34, color=T.NORMAL).move_to(DOWN * 0.3)
            self.play(Write(gb), run_time=0.8)
            lrn = label("γ, β are learned", size=24, color=T.MUTED).next_to(gb, DOWN, buff=0.15)
            self.play(FadeIn(lrn), run_time=0.3)
        with self.voiceover("b3"):
            self.play(FadeOut(lrn), run_time=0.2)
            ra = tag("test time: running averages", T.PROGRESS, 24).move_to(DOWN * 1.2)
            self.play(FadeIn(ra), run_time=0.4)
            self.until(0.6)
            cnn = tag("great for CNNs · needs decent batches", T.MUTED, 22).move_to(DOWN * 1.8)
            self.play(FadeIn(cnn), run_time=0.4)
        self.clear()


class LayerNorm(MLReel):
    def construct(self):
        h = heading("Layer Norm")
        g = grid(VALS).move_to(UP * 2.6)
        hd = headers(g, ["feature 1", "feature 2", "feature 3"])
        row = SurroundingRectangle(VGroup(*[g.cell(0, c) for c in range(3)]), color=T.SUCCESS, buff=0.05)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(g), FadeIn(hd), run_time=0.6)
            self.play(Create(row), run_time=0.4)
            s = tag("across features, one example at a time", T.SUCCESS, 24).move_to(UP * 0.6)
            self.play(FadeIn(s), run_time=0.4)
            self.until(0.35)
            for r in range(4):
                self.play(row.animate.move_to(VGroup(*[g.cell(r, c) for c in range(3)])),
                          *[Transform(g.cell(r, c)[1], Text(f"{LN[r][c]:g}", font=T.FONT, font_size=26,
                                                            color=T.SUCCESS).move_to(g.cell(r, c)[0])) for c in range(3)],
                          run_time=0.4)
            self.until(0.75)
            tr = tag("no batch needed → transformers", T.PROGRESS, 26).move_to(DOWN * 0.4)
            self.play(FadeIn(tr), run_time=0.4)
        self.clear()


class Dropout(MLReel):
    def construct(self):
        h = heading("Dropout")
        n = NeuralNet([4, 6, 6, 2], width=5.4, height=3.2, r=0.18).move_to(UP * 2.4)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(n), run_time=0.6)
            self.until(0.35)
            import random
            rnd = random.Random(3)
            for step in range(3):
                off = [(l, i) for l in (1, 2) for i in range(6) if rnd.random() < 0.4]
                anims = [n.layers[l][i].animate.set_stroke(opacity=0.15).set_fill(opacity=0.1) for l, i in off]
                self.play(*anims, run_time=0.35)
                self.play(*[n.layers[l][i].animate.set_stroke(opacity=1).set_fill(opacity=1) for l, i in off],
                          run_time=0.25)
            p = tag("training: drop 10–50% each step", T.PROGRESS, 24).move_to(DOWN * 0.1)
            self.play(FadeIn(p), run_time=0.4)
        with self.voiceover("d2"):
            team = VGroup(*[Circle(radius=0.22, stroke_color=T.SUCCESS, stroke_width=3, fill_color=T.PANEL,
                                   fill_opacity=1) for _ in range(11)]).arrange(RIGHT, buff=0.12).move_to(DOWN * 1.0)
            self.play(FadeIn(team), run_time=0.4)
            self.play(team[2].animate.set_opacity(0.15), team[7].animate.set_opacity(0.15), run_time=0.4)
            self.until(0.7)
            self.play(team[2].animate.set_opacity(1), team[7].animate.set_opacity(1), run_time=0.4)
            tt = tag("test time: everyone plays", T.SUCCESS, 24).move_to(DOWN * 1.7)
            self.play(FadeIn(tt), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Batch Norm: across the batch", T.PROGRESS), ("Layer Norm: across features", T.SUCCESS),
                          ("Dropout: silence neurons", T.NORMAL)],
                   "o2", "Why does batch norm behave badly\nwith a batch size of 1?",
                   "Weight initialization", 26)
