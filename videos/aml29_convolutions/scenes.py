"""AI/ML Playlist #29: Convolutions visualized: kernels and filters (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

# 6x6 image: dark left half (0), bright right half (1)
IMG = [[0, 0, 0, 1, 1, 1] for _ in range(6)]
K = [[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]]


def conv(img, k):
    n = len(img) - 2
    return [[sum(img[r + i][c + j] * k[i][j] for i in range(3) for j in range(3)) for c in range(n)] for r in range(n)]


OUT = conv(IMG, K)


def num_grid(vals, cell=0.55, size=24, color_fn=None, stroke=T.MUTED):
    g = VGroup()
    rows, cols = len(vals), len(vals[0])
    for r in range(rows):
        for c in range(cols):
            v = vals[r][c]
            fill = color_fn(v) if color_fn else T.PANEL
            sq = Square(cell, stroke_color=stroke, stroke_width=1.2, fill_color=fill, fill_opacity=1)
            sq.move_to([c * cell, -r * cell, 0])
            t = Text(f"{v:g}", font=T.FONT, font_size=size, color=T.FG if fill != T.FG else T.BG).move_to(sq)
            g.add(VGroup(sq, t))
    g.center()
    g.cols = cols
    g.cell = lambda r, c: g[r * cols + c]
    return g


def img_color(v):
    return T.FG if v > 0.5 else "#2A3245"


def out_color(v):
    return T.SUCCESS if v > 0 else T.PANEL


class Hook(MLReel):
    def construct(self):
        badge = series_badge(29).move_to(UP * 4.9)
        part = big_text("Part 3: Computer Vision", T.PROGRESS, 38).move_to(UP * 4.1)
        px = VGroup(label("12,000,000 pixel values", size=30), label("→ dense layer: billions of weights", size=26,
                                                                       color=T.FAILURE)).arrange(DOWN, buff=0.2)
        px.move_to(UP * 2.8)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Write(part), run_time=0.8)
            self.until(0.35)
            self.play(FadeIn(px[0]), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(px[1]), run_time=0.4)
        a = RoundedRectangle(width=2.6, height=2.0, corner_radius=0.1, stroke_color=T.MUTED).move_to(UP * 0.9 + LEFT * 1.7)
        b = a.copy().move_to(UP * 0.9 + RIGHT * 1.7)
        ca = label("cat", size=24, color=T.PROGRESS).move_to(a.get_corner(UL) + np.array([0.45, -0.35, 0]))
        cb = label("cat", size=24, color=T.PROGRESS).move_to(b.get_corner(DR) + np.array([-0.45, 0.35, 0]))
        with self.voiceover("h2"):
            self.play(Create(a), Create(b), FadeIn(ca), FadeIn(cb), run_time=0.7)
            ne = label("look different to a dense layer", size=26, color=T.FAILURE).next_to(VGroup(a, b), DOWN, buff=0.2)
            self.play(FadeIn(ne), run_time=0.3)
            self.until(0.7)
            t = big_text("Convolutions", T.SUCCESS, 44).move_to(DOWN * 1.2)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Slide(MLReel):
    def construct(self):
        img = num_grid(IMG, 0.62, 24, img_color).move_to(UP * 3.0 + LEFT * 1.6)
        kern = num_grid(K, 0.55, 24, stroke=T.PROGRESS).move_to(UP * 3.6 + RIGHT * 2.3)
        kl = label("kernel 3×3", size=22, color=T.PROGRESS).next_to(kern, UP, buff=0.12)
        out = num_grid([[0] * 4 for _ in range(4)], 0.55, 22).move_to(UP * 0.6 + RIGHT * 1.6)
        ol = label("feature map", size=22, color=T.SUCCESS).next_to(out, UP, buff=0.12)
        for m in out:
            m[1].set_opacity(0)
        with self.voiceover("k1"):
            self.play(FadeIn(img), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(kern), FadeIn(kl), run_time=0.5)
        win = Square(0.62 * 3, stroke_color=T.PROGRESS, stroke_width=5).move_to(VGroup(*[img.cell(r, c) for r in range(3)
                                                                                         for c in range(3)]))
        with self.voiceover("k2"):
            self.play(Create(win), run_time=0.5)
            calc = Text("Σ pixel × weight = 0", font=T.FONT, font_size=28, color=T.FG).move_to(DOWN * 1.1)
            self.until(0.3)
            self.play(Write(calc), run_time=0.8)
            self.play(FadeIn(out), FadeIn(ol), run_time=0.4)
            first = Text(f"{OUT[0][0]:g}", font=T.FONT, font_size=22, color=T.FG).move_to(out.cell(0, 0))
            self.play(TransformFromCopy(win, out.cell(0, 0)[0]), FadeIn(first),
                      out.cell(0, 0)[0].animate.set_fill(out_color(OUT[0][0])), run_time=0.6)
        with self.voiceover("k3"):
            self.play(FadeOut(calc), run_time=0.2)
            for r in range(4):
                for c in range(4):
                    if r == 0 and c == 0:
                        continue
                    tgt = VGroup(*[img.cell(r + i, c + j) for i in range(3) for j in range(3)])
                    v = OUT[r][c]
                    t = Text(f"{v:g}", font=T.FONT, font_size=22, color=T.FG).move_to(out.cell(r, c))
                    self.play(win.animate.move_to(tgt), FadeIn(t), out.cell(r, c)[0].animate.set_fill(out_color(v)),
                              run_time=0.18 if r else 0.3)
        self.wait(0.2)


class Edges(MLReel):
    def construct(self):
        img = num_grid(IMG, 0.62, 24, img_color).move_to(UP * 3.0 + LEFT * 1.6)
        kern = num_grid(K, 0.55, 24, stroke=T.PROGRESS).move_to(UP * 3.6 + RIGHT * 2.3)
        out = num_grid(OUT, 0.55, 22, out_color).move_to(UP * 0.6 + RIGHT * 1.6)
        self.add(img, kern, out)
        with self.voiceover("e1"):
            self.play(Circumscribe(VGroup(*[kern.cell(r, 0) for r in range(3)]), color=T.FAILURE), run_time=0.7)
            self.play(Circumscribe(VGroup(*[kern.cell(r, 2) for r in range(3)]), color=T.SUCCESS), run_time=0.7)
            self.until(0.55)
            edge = Line(img.cell(0, 3).get_corner(UL), img.cell(5, 3).get_corner(DL), color=T.SUCCESS, stroke_width=6)
            self.play(Create(edge), Circumscribe(out, color=T.SUCCESS), run_time=0.8)
            ve = tag("vertical edge detector", T.SUCCESS, 26).move_to(DOWN * 1.2)
            self.play(FadeIn(ve), run_time=0.4)
        self.clear(run_time=0.4)
        kinds = VGroup()
        for name, vals, col in (("horizontal edge", [[-1, -1, -1], [0, 0, 0], [1, 1, 1]], T.NORMAL),
                                ("blur", [[1, 1, 1], [1, 1, 1], [1, 1, 1]], T.MUTED),
                                ("sharpen", [[0, -1, 0], [-1, 5, -1], [0, -1, 0]], T.PROGRESS)):
            g = num_grid(vals, 0.5, 22, stroke=col)
            kinds.add(VGroup(g, label(name, size=22, color=col).next_to(g, DOWN, buff=0.12)))
        kinds.arrange(RIGHT, buff=0.45).move_to(UP * 3.0)
        with self.voiceover("e2"):
            self.play(LaggedStart(*[FadeIn(k, shift=UP * 0.2) for k in kinds], lag_ratio=0.3), run_time=1.2)
            self.until(0.5)
            l = tag("a CNN learns its own kernels", T.SUCCESS, 28).move_to(UP * 0.8)
            self.play(FadeIn(l, scale=0.9), run_time=0.5)
        self.clear()


class Why(MLReel):
    def construct(self):
        h = heading("Why it works")
        w = VGroup(tag("same 9 weights everywhere", T.SUCCESS, 28), label("→ very few parameters", size=26))
        w.arrange(DOWN, buff=0.15).move_to(UP * 3.6)
        p = VGroup(tag("detects a pattern anywhere", T.SUCCESS, 28), label("→ cat top-left = cat bottom-right", size=26))
        p.arrange(DOWN, buff=0.15).move_to(UP * 1.9)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.15)
            self.play(FadeIn(w, shift=UP * 0.2), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(p, shift=UP * 0.2), run_time=0.6)
        self.clear()


CODE = """conv = nn.Conv2d(in_channels=3, out_channels=16,
                 kernel_size=3, padding=1)

x = torch.randn(1, 3, 32, 32)    # one RGB image
y = conv(x)
print(y.shape)   # [1, 16, 32, 32]
print(sum(p.numel() for p in conv.parameters()))  # 448"""


class Code(MLReel):
    def construct(self):
        h = heading("In PyTorch")
        code = CodeBlock(CODE, size=20, title="conv.py").move_to(UP * 2.8)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([0, 1]), run_time=0.4)
        with self.voiceover("c2"):
            self.play(code.focus([3, 4, 5], T.NORMAL), run_time=0.4)
            self.until(0.55)
            self.play(code.focus(6, T.SUCCESS), run_time=0.4)
            t = tag("3 × 16 × 9 + 16 biases = 448", T.SUCCESS, 24).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Small kernel slides over image", T.PROGRESS), ("Multiply + add → feature map", T.SUCCESS),
                          ("Weights shared everywhere", T.NORMAL), ("CNNs learn the kernels", T.FAILURE)],
                   "o2", "What would a kernel with every\nweight = 1/9 do to an image?",
                   "Pooling, strides and padding", 30)
