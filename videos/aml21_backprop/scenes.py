"""AI/ML Playlist #21: Backpropagation step by step (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, NeuralNet, series_badge

T.apply(vertical=True)

Y = 3.4
XS = [-2.9, -0.9, 1.1, 3.0]


def chain():
    names = ["x", "h", "ŷ", "L"]
    cols = [T.NORMAL, T.NORMAL, T.SUCCESS, T.FAILURE]
    nodes = VGroup(*[Circle(radius=0.42, stroke_color=c, stroke_width=4, fill_color=T.PANEL, fill_opacity=1)
                     .move_to(RIGHT * x + UP * Y) for x, c in zip(XS, cols)])
    names_m = VGroup(*[label(n, size=30, color=c).move_to(nd) for n, c, nd in zip(names, cols, nodes)])
    edges = VGroup(*[Arrow(nodes[i].get_right(), nodes[i + 1].get_left(), buff=0.05, color=T.MUTED,
                           stroke_width=3) for i in range(3)])
    wl = VGroup(label("w₁ = 0.5", size=24, color=T.PROGRESS).next_to(edges[0], UP, buff=0.12),
                label("w₂ = 0.3", size=24, color=T.PROGRESS).next_to(edges[1], UP, buff=0.12),
                label("(ŷ − y)²", size=22, color=T.MUTED).next_to(edges[2], UP, buff=0.12))
    return nodes, names_m, edges, wl


def val(t, node, color=T.FG, side=DOWN):
    return label(t, size=26, color=color).next_to(node, side, buff=0.15)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(21).move_to(UP * 4.9)
        out = VGroup(tag("said: 0.3", T.FAILURE, 30), tag("answer: 1", T.SUCCESS, 30)).arrange(RIGHT, buff=0.4)
        out.move_to(UP * 4.0)
        n = NeuralNet([4, 5, 5, 1], width=5.4, height=2.6, r=0.16).move_to(UP * 1.8)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(out), run_time=0.5)
            self.play(FadeIn(n), run_time=0.6)
            self.until(0.6)
            q = big_text("Who's to blame?", T.PROGRESS, 36).move_to(DOWN * 0.3)
            self.play(Write(q), run_time=0.6)
        with self.voiceover("h2"):
            for k in (2, 1, 0):
                self.play(*[ShowPassingFlash(e.copy().set_stroke(T.FAILURE, width=3, opacity=1), time_width=0.6)
                            for e in n.edges[k]], run_time=0.5)
            t = big_text("Backpropagation", T.SUCCESS, 40).move_to(DOWN * 1.3)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Forward(MLReel):
    def construct(self):
        nodes, names, edges, wl = chain()
        fl = label("forward →", size=24, color=T.MUTED).move_to(UP * 4.6)
        with self.voiceover("f1"):
            self.play(FadeIn(fl), FadeIn(nodes[0]), FadeIn(names[0]), run_time=0.5)
            self.play(FadeIn(val("2", nodes[0])), run_time=0.3)
            self.until(0.3)
            self.play(GrowArrow(edges[0]), FadeIn(wl[0]), FadeIn(nodes[1]), FadeIn(names[1]), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(val("2×0.5 = 1", nodes[1])), run_time=0.4)
            self.until(0.8)
            self.play(FadeIn(label("ReLU(1) = 1", size=22, color=T.MUTED).next_to(nodes[1], DOWN, buff=0.6)),
                      run_time=0.4)
        with self.voiceover("f2"):
            self.play(GrowArrow(edges[1]), FadeIn(wl[1]), FadeIn(nodes[2]), FadeIn(names[2]), run_time=0.6)
            self.play(FadeIn(val("0.3", nodes[2], T.SUCCESS)), run_time=0.3)
            self.until(0.45)
            self.play(GrowArrow(edges[2]), FadeIn(wl[2]), FadeIn(nodes[3]), FadeIn(names[3]), run_time=0.6)
            tg = label("target y = 1", size=24, color=T.MUTED).move_to(UP * 1.9 + RIGHT * 2.2)
            self.play(FadeIn(tg), run_time=0.3)
            self.until(0.75)
            self.play(FadeIn(val("0.49", nodes[3], T.FAILURE)), run_time=0.4)
        self.wait(0.2)


class Backward(MLReel):
    def construct(self):
        nodes, names, edges, wl = chain()
        vals = VGroup(val("2", nodes[0]), val("1", nodes[1]), val("0.3", nodes[2], T.SUCCESS),
                      val("0.49", nodes[3], T.FAILURE))
        self.add(nodes, names, edges, wl, vals)
        bl = label("← backward", size=24, color=T.FAILURE).move_to(UP * 4.6)
        rows = VGroup()

        def row(text, color=T.FG, size=28):
            t = Text(text, font=T.FONT, font_size=size, color=color)
            if t.width > 7.0:
                t.scale_to_fit_width(7.0)
            return t
        r1 = row("∂L/∂ŷ = 2(0.3 − 1) = −1.4", T.FAILURE)
        r2 = row("∂L/∂w₂ = −1.4 × h(1) = −1.4", T.PROGRESS)
        r3 = row("∂L/∂h = −1.4 × w₂(0.3) = −0.42", T.FAILURE)
        r4 = row("∂L/∂w₁ = −0.42 × 1 × x(2) = −0.84", T.PROGRESS)
        rows = VGroup(r1, r2, r3, r4).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(UP * 0.7)

        def back_flash(i):
            a = Arrow(nodes[i + 1].get_left(), nodes[i].get_right(), buff=0.05, color=T.FAILURE, stroke_width=5)
            return a.shift(DOWN * 0.0)
        with self.voiceover("b1"):
            self.play(FadeIn(bl), run_time=0.3)
            a3 = back_flash(2)
            self.play(ShowPassingFlash(a3, time_width=1.0), run_time=0.6)
            self.until(0.5)
            self.play(Write(r1), run_time=0.8)
        with self.voiceover("b2"):
            self.play(ShowPassingFlash(back_flash(1), time_width=1.0), Indicate(wl[1], color=T.PROGRESS), run_time=0.7)
            self.until(0.35)
            self.play(Write(r2), run_time=0.8)
        with self.voiceover("b3"):
            self.play(ShowPassingFlash(back_flash(1), time_width=1.0), run_time=0.5)
            self.play(Write(r3), run_time=0.8)
            self.until(0.55)
            self.play(ShowPassingFlash(back_flash(0), time_width=1.0), Indicate(wl[0], color=T.PROGRESS), run_time=0.7)
            self.until(0.75)
            self.play(Write(r4), run_time=0.8)
        with self.voiceover("b4"):
            cr = tag("chain rule: multiply slopes along the path", T.SUCCESS, 24).move_to(DOWN * 1.4)
            self.play(FadeIn(cr, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Update(MLReel):
    def construct(self):
        h = heading("Take a step (lr = 0.1)")
        u = VGroup(Text("w₂ = 0.3 − 0.1 × (−1.4) = 0.44", font=T.FONT, font_size=30, color=T.PROGRESS),
                   Text("w₁ = 0.5 − 0.1 × (−0.84) = 0.584", font=T.FONT, font_size=30, color=T.PROGRESS))
        u.arrange(DOWN, buff=0.3).move_to(UP * 3.4)
        out = VGroup(label("new output:", size=28, color=T.MUTED), label("0.3 → 0.51", size=34, color=T.SUCCESS))
        out.arrange(RIGHT, buff=0.25).move_to(UP * 1.7)
        with self.voiceover("u1"):
            self.play(Write(h), run_time=0.4)
            neg = tag("negative gradient → increase weight", T.NORMAL, 24).move_to(UP * 4.3)
            self.play(FadeOut(h), FadeIn(neg), run_time=0.4)
            self.until(0.3)
            self.play(Write(u[0]), run_time=0.8)
            self.until(0.5)
            self.play(Write(u[1]), run_time=0.8)
            self.until(0.8)
            self.play(FadeIn(out, shift=UP * 0.2), run_time=0.5)
        self.clear()


CODE = """h = np.maximum(0, X @ W1 + b1)       # forward
y_hat = h @ W2 + b2
loss = ((y_hat - y) ** 2).mean()

d_yhat = 2 * (y_hat - y) / len(y)    # backward
dW2 = h.T @ d_yhat
dh = d_yhat @ W2.T
dh[h <= 0] = 0                        # ReLU gate
dW1 = X.T @ dh
W1 -= lr * dW1;  W2 -= lr * dW2"""


class Code(MLReel):
    def construct(self):
        h = heading("Backprop in NumPy")
        code = CodeBlock(CODE, size=20, title="backprop.py").move_to(UP * 2.4)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([0, 1, 2]), run_time=0.4)
        with self.voiceover("c2"):
            for i, f in zip((4, 5, 6, 7, 8), (0.05, 0.2, 0.35, 0.5, 0.65)):
                self.until(f)
                self.play(code.focus(i, T.FAILURE if i != 7 else T.PROGRESS), run_time=0.3)
            self.until(0.8)
            pt = tag("PyTorch autograd does this for you", T.SUCCESS, 24).next_to(code, DOWN, buff=0.3)
            self.play(code.focus(9, T.SUCCESS), FadeIn(pt), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Forward → loss", T.NORMAL), ("Backward → gradients", T.FAILURE),
                          ("Chain rule multiplies slopes", T.PROGRESS), ("Step every weight", T.SUCCESS)],
                   "o2", "Why sweep backwards instead of computing\neach weight's gradient separately?",
                   "Activation functions: ReLU, sigmoid, tanh, GELU", 22)
