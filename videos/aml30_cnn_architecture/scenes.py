"""AI/ML Playlist #30: CNN architecture: pooling, strides, padding (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def grid(n, cell=0.45, color=T.NORMAL, fill=T.PANEL, vals=None, size=20):
    g = VGroup()
    for r in range(n):
        for c in range(n):
            sq = Square(cell, stroke_color=color, stroke_width=1.2, fill_color=fill, fill_opacity=1).move_to([c * cell, -r * cell, 0])
            cellg = VGroup(sq)
            if vals:
                cellg.add(Text(str(vals[r][c]), font=T.FONT, font_size=size, color=T.FG).move_to(sq))
            g.add(cellg)
    g.center()
    g.n = n
    g.cell = lambda r, c: g[r * n + c]
    return g


def block3d(w, h, depth, color, label_txt=None):
    """A stack of feature maps drawn as offset rectangles."""
    g = VGroup()
    k = max(1, min(6, depth))
    for i in range(k):
        g.add(Rectangle(width=w, height=h, stroke_color=color, stroke_width=1.5, fill_color=T.PANEL,
                        fill_opacity=1).shift(RIGHT * 0.06 * i + UP * 0.06 * i))
    out = VGroup(g)
    if label_txt:
        out.add(label(label_txt, size=18, color=color).next_to(g, DOWN, buff=0.1))
    return out


class Hook(MLReel):
    def construct(self):
        badge = series_badge(30).move_to(UP * 4.9)
        stages = VGroup(*[tag(t, c, 26) for t, c in (("edges", T.NORMAL), ("textures", T.NORMAL), ("parts", T.PROGRESS),
                                                     ("objects", T.SUCCESS))]).arrange(DOWN, buff=0.35).move_to(UP * 2.8)
        arrs = VGroup(*[Arrow(stages[i].get_bottom(), stages[i + 1].get_top(), buff=0.05, color=T.MUTED,
                              stroke_width=3) for i in range(3)])
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(stages[0]), run_time=0.5)
            for i, f in enumerate((0.3, 0.5, 0.75)):
                self.until(f)
                self.play(GrowArrow(arrs[i]), FadeIn(stages[i + 1]), run_time=0.4)
        with self.voiceover("h2"):
            tools = VGroup(*[tag(t, T.SUCCESS, 26) for t in ("padding", "stride", "pooling")]).arrange(RIGHT, buff=0.3)
            tools.move_to(DOWN * 0.4)
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in tools], lag_ratio=0.3), run_time=0.9)
        self.clear()


class Padding(MLReel):
    def construct(self):
        h = heading("Padding")
        img = grid(5, 0.5).move_to(UP * 3.0 + LEFT * 1.6)
        out = grid(3, 0.5, T.SUCCESS).move_to(UP * 3.0 + RIGHT * 2.0)
        ar = Arrow(img.get_right(), out.get_left(), buff=0.15, color=T.MUTED)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(img), run_time=0.5)
            win = Square(1.5, stroke_color=T.PROGRESS, stroke_width=4).move_to(VGroup(*[img.cell(r, c) for r in range(3) for c in range(3)]))
            self.play(Create(win), run_time=0.4)
            self.until(0.5)
            self.play(GrowArrow(ar), FadeIn(out), run_time=0.5)
            l = label("5×5 → 3×3", size=26, color=T.FAILURE).next_to(out, DOWN, buff=0.2)
            self.play(FadeIn(l), run_time=0.3)
        pad = grid(7, 0.42, T.MUTED).move_to(UP * 0.4 + LEFT * 1.6)
        for r in range(7):
            for c in range(7):
                if r in (0, 6) or c in (0, 6):
                    pad.cell(r, c).add(Text("0", font=T.FONT, font_size=16, color=T.MUTED).move_to(pad.cell(r, c)))
                else:
                    pad.cell(r, c)[0].set_stroke(T.NORMAL)
        out2 = grid(5, 0.42, T.SUCCESS).move_to(UP * 0.4 + RIGHT * 2.0)
        with self.voiceover("p2"):
            self.play(FadeIn(pad), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(out2), run_time=0.5)
            l2 = label("5×5 → 5×5", size=26, color=T.SUCCESS).next_to(out2, DOWN, buff=0.2)
            self.play(FadeIn(l2), run_time=0.3)
        self.clear()


class Stride(MLReel):
    def construct(self):
        h = heading("Stride")
        img = grid(6, 0.5).move_to(UP * 2.8)
        win = Square(1.0, stroke_color=T.PROGRESS, stroke_width=4).move_to(VGroup(img.cell(0, 0), img.cell(1, 1)))
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(img), Create(win), run_time=0.6)
            s1 = tag("stride 1", T.NORMAL, 26).move_to(UP * 0.7)
            self.play(FadeIn(s1), run_time=0.3)
            for c in (1, 2):
                self.play(win.animate.shift(RIGHT * 0.5), run_time=0.3)
            self.play(win.animate.move_to(VGroup(img.cell(0, 0), img.cell(1, 1))), run_time=0.3)
            self.until(0.45)
            s2 = tag("stride 2 → half the size", T.SUCCESS, 26).move_to(UP * 0.7)
            self.play(ReplacementTransform(s1, s2), run_time=0.3)
            for _ in range(2):
                self.play(win.animate.shift(RIGHT * 1.0), run_time=0.4)
        self.clear()


VALS = [[1, 3, 2, 0], [5, 6, 1, 2], [0, 2, 8, 4], [1, 1, 3, 7]]


class Pool(MLReel):
    def construct(self):
        h = heading("Max pooling")
        g = grid(4, 0.75, vals=VALS, size=28).move_to(UP * 3.0 + LEFT * 1.5)
        cols = [T.NORMAL, T.PROGRESS, T.SUCCESS, T.FAILURE]
        blocks = [[(0, 0), (0, 1), (1, 0), (1, 1)], [(0, 2), (0, 3), (1, 2), (1, 3)],
                  [(2, 0), (2, 1), (3, 0), (3, 1)], [(2, 2), (2, 3), (3, 2), (3, 3)]]
        out = grid(2, 0.75, vals=[[6, 2], [2, 8]], size=30).move_to(UP * 3.0 + RIGHT * 2.2)
        for m in out:
            m[1].set_opacity(0)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(g), run_time=0.6)
            self.until(0.4)
            for b, c in zip(blocks, cols):
                self.play(*[g.cell(r, cc)[0].animate.set_fill(c, opacity=0.25) for r, cc in b], run_time=0.25)
        with self.voiceover("m2"):
            self.play(FadeIn(out), run_time=0.3)
            for i, (b, c) in enumerate(zip(blocks, cols)):
                best = max(b, key=lambda rc: VALS[rc[0]][rc[1]])
                self.play(Indicate(g.cell(*best)[1], color=c), out[i][1].animate.set_opacity(1),
                          out[i][0].animate.set_fill(c, opacity=0.25), run_time=0.4)
            l = label("4×4 → 2×2", size=28, color=T.SUCCESS).next_to(out, DOWN, buff=0.25)
            self.play(FadeIn(l), run_time=0.3)
            self.until(0.75)
            t = tag("keeps strong signals, ignores tiny shifts", T.NORMAL, 24).move_to(UP * 0.6)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Formula(MLReel):
    def construct(self):
        h = heading("Output size")
        f = Text("out = (n + 2p − k) / s + 1", font=T.FONT, font_size=40, color=T.PROGRESS).move_to(UP * 3.4)
        ex = Text("(32 + 2·1 − 3) / 1 + 1 = 32", font=T.FONT, font_size=30, color=T.FG).move_to(UP * 2.3)
        with self.voiceover("f1"):
            self.play(Write(h), Write(f), run_time=1.0)
            self.until(0.6)
            self.play(FadeIn(ex), run_time=0.5)
        self.clear()


class Arch(MLReel):
    def construct(self):
        h = heading("A classic CNN")
        b0 = block3d(1.3, 1.3, 3, T.MUTED, "32×32×3")
        b1 = block3d(1.0, 1.0, 4, T.NORMAL, "16×16×16")
        b2 = block3d(0.75, 0.75, 5, T.NORMAL, "8×8×32")
        b3 = block3d(0.5, 0.5, 6, T.PROGRESS, "8×8×64")
        row = VGroup(b0, b1, b2, b3).arrange(RIGHT, buff=0.5, aligned_edge=DOWN).move_to(UP * 3.0)
        arrs = VGroup(*[Arrow(row[i][0].get_right(), row[i + 1][0].get_left(), buff=0.06, color=T.MUTED, stroke_width=2,
                              max_tip_length_to_length_ratio=0.3) for i in range(3)])
        blk = tag("conv → ReLU → pool", T.NORMAL, 24).move_to(UP * 4.3)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(b0), run_time=0.5)
            self.play(FadeOut(h), FadeIn(blk), run_time=0.3)
            for i, f in enumerate((0.3, 0.5, 0.7)):
                self.until(f)
                self.play(GrowArrow(arrs[i]), FadeIn(row[i + 1]), run_time=0.4)
            sm = VGroup(label("smaller →", size=22, color=T.MUTED), label("more channels →", size=22, color=T.PROGRESS))
            sm.arrange(RIGHT, buff=0.6).move_to(UP * 1.5)
            self.play(FadeIn(sm), run_time=0.3)
        fl = VGroup(*[Rectangle(width=0.18, height=0.18, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.8)
                      for _ in range(14)]).arrange(DOWN, buff=0.03).move_to(DOWN * 0.3 + LEFT * 1.6)
        dense = VGroup(*[Circle(radius=0.14, stroke_color=T.SUCCESS, stroke_width=3) for _ in range(5)]).arrange(DOWN, buff=0.12)
        dense.move_to(DOWN * 0.3 + RIGHT * 0.4)
        out = tag("cat 0.91", T.SUCCESS, 24).move_to(DOWN * 0.3 + RIGHT * 2.4)
        with self.voiceover("a2"):
            self.play(FadeIn(fl), run_time=0.4)
            fll = label("flatten", size=20, color=T.MUTED).next_to(fl, LEFT, buff=0.15)
            self.play(FadeIn(fll), run_time=0.2)
            self.until(0.3)
            self.play(FadeIn(dense), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(out), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Padding keeps the size", T.NORMAL), ("Stride skips positions", T.PROGRESS),
                          ("Pooling shrinks maps", T.SUCCESS), ("Stack conv-ReLU-pool", T.FAILURE)],
                   "o2", "32×32 input, kernel 5, no padding,\nstride 1. Output size?",
                   "Famous CNNs: LeNet → AlexNet → VGG → ResNet", 31)
