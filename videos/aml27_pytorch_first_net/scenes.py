"""AI/ML Playlist #27: Building your first network in PyTorch (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, NeuralNet, series_badge

T.apply(vertical=True)

MODEL = """import torch
from torch import nn

class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Flatten(),
            nn.Linear(784, 128), nn.ReLU(),
            nn.Linear(128, 64), nn.ReLU(),
            nn.Linear(64, 10))

    def forward(self, x):
        return self.layers(x)"""

SETUP = """model = Net().to("cuda")
loss_fn = nn.CrossEntropyLoss()
opt = torch.optim.Adam(model.parameters(), lr=1e-3)
loader = DataLoader(mnist, batch_size=64, shuffle=True)"""

STEP = """for x, y in loader:
    logits = model(x)            # forward
    loss = loss_fn(logits, y)    # how wrong
    loss.backward()              # gradients
    opt.step()                   # update
    opt.zero_grad()              # reset"""


class Hook(MLReel):
    def construct(self):
        badge = series_badge(27).move_to(UP * 4.9)
        words = VGroup(*[tag(w, T.NORMAL, 24) for w in ("neurons", "layers", "activations", "backprop", "Adam")])
        words.arrange_in_grid(2, 3, buff=0.2).move_to(UP * 3.6)
        arrow = Arrow(UP * 2.7, UP * 1.8, color=T.MUTED, stroke_width=4)
        t = VGroup(big_text("~15 lines of PyTorch", T.SUCCESS, 40)).move_to(UP * 1.2)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), LaggedStart(*[FadeIn(w, shift=UP * 0.1) for w in words], lag_ratio=0.2), run_time=1.2)
            self.until(0.45)
            self.play(GrowArrow(arrow), Write(t), run_time=0.8)
            self.until(0.8)
            d = tag("goal: read handwritten digits", T.PROGRESS, 26).move_to(UP * 0.2)
            self.play(FadeIn(d), run_time=0.4)
        self.clear()


class Tensors(MLReel):
    def construct(self):
        h = heading("Tensors")
        code = CodeBlock('x = torch.tensor([[1., 2.], [3., 4.]])\nx = x.to("cuda")      # on the GPU\ny = (x ** 2).sum()\ny.backward()          # autograd', size=22).move_to(UP * 3.2)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.until(0.35)
            p = VGroup(tag("lives on a GPU", T.SUCCESS, 26), tag("remembers how it was made", T.PROGRESS, 26))
            p.arrange(DOWN, buff=0.2).next_to(code, DOWN, buff=0.4)
            self.play(FadeIn(p[0]), code.focus(1, T.SUCCESS), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(p[1]), code.focus(3, T.PROGRESS), run_time=0.5)
        self.clear()


class Model(MLReel):
    def construct(self):
        h = heading("The model")
        code = CodeBlock(MODEL, size=19, title="model.py")
        code.shift(UP * (4.3 - code.get_top()[1]))
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(3), run_time=0.3)
            self.until(0.6)
            self.play(code.focus(6), run_time=0.3)
        with self.voiceover("m2"):
            self.play(code.focus(7), run_time=0.3)
            self.until(0.35)
            self.play(code.focus([8, 9, 10], T.SUCCESS), run_time=0.4)
        with self.voiceover("m3"):
            self.play(code.focus([12, 13], T.PROGRESS), run_time=0.4)
            self.until(0.6)
            a = tag("backward pass: automatic", T.SUCCESS, 24).next_to(code, DOWN, buff=0.2)
            self.play(FadeIn(a), run_time=0.4)
        self.clear()


class Setup(MLReel):
    def construct(self):
        h = heading("Loss, optimizer, data")
        code = CodeBlock(SETUP, size=20, title="train.py").move_to(UP * 3.2)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(1), run_time=0.3)
            sm = tag("softmax is built in", T.PROGRESS, 24).next_to(code, DOWN, buff=0.35)
            self.until(0.4)
            self.play(FadeIn(sm), run_time=0.3)
            self.until(0.7)
            self.play(code.focus(2, T.SUCCESS), run_time=0.3)
        with self.voiceover("l2"):
            self.play(code.focus(3, T.NORMAL), run_time=0.3)
            batch = VGroup(*[Square(0.28, stroke_color=T.NORMAL, stroke_width=1.5, fill_color=T.FG,
                                    fill_opacity=0.15) for _ in range(16)]).arrange_in_grid(2, 8, buff=0.08)
            batch.move_to(DOWN * 0.3)
            bl = label("shuffled batches of 64", size=22, color=T.MUTED).next_to(batch, DOWN, buff=0.12)
            self.play(FadeIn(batch, lag_ratio=0.05), FadeIn(bl), run_time=0.7)
        self.clear()


class Step(MLReel):
    def construct(self):
        h = heading("One training step")
        code = CodeBlock(STEP, size=21, title="train.py").move_to(UP * 3.0)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            for i, f in zip((1, 2, 3, 4, 5), (0.15, 0.3, 0.45, 0.65, 0.85)):
                self.until(f)
                self.play(code.focus(i, T.SUCCESS if i == 4 else T.PROGRESS), run_time=0.3)
        with self.voiceover("s2"):
            self.play(code.unfocus(), run_time=0.3)
            acc = VGroup(label("test accuracy", size=28, color=T.MUTED), big_text("≈ 97%", T.SUCCESS, 54))
            acc.arrange(DOWN, buff=0.15).move_to(UP * 0.3)
            self.until(0.4)
            self.play(FadeIn(acc, scale=0.9), run_time=0.6)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Tensors: GPU + autograd", T.NORMAL), ("nn.Module + Sequential", T.SUCCESS),
                          ("Loss + optimizer", T.PROGRESS), ("4-line training step", T.FAILURE)],
                   "o2", "Why don't we add a softmax layer\nat the end of this model?",
                   "The training loop explained", 28)
