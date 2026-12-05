"""AI/ML Playlist #28: The training loop explained (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math
from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, plot_axes, series_badge

T.apply(vertical=True)

LOOP = """for epoch in range(20):
    model.train()
    for x, y in train_loader:
        x, y = x.to(dev), y.to(dev)
        loss = loss_fn(model(x), y)
        opt.zero_grad(); loss.backward(); opt.step()

    model.eval()
    with torch.no_grad():
        val = sum(loss_fn(model(x), y) for x, y in val_loader)
    if val < best:
        best = val
        torch.save(model.state_dict(), "best.pt")"""


class Hook(MLReel):
    def construct(self):
        badge = series_badge(28).move_to(UP * 4.9)
        four = CodeBlock("logits = model(x)\nloss = loss_fn(logits, y)\nloss.backward()\nopt.step()", size=24).move_to(UP * 3.3)
        more = VGroup(*[tag(t, T.PROGRESS, 24) for t in ("epochs", "train / eval", "validation", "checkpoints",
                                                         "early stopping")]).arrange_in_grid(2, 3, buff=0.2)
        more.move_to(UP * 0.9)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(four), run_time=0.6)
            self.until(0.35)
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in more], lag_ratio=0.2), run_time=1.2)
        self.clear()


class Epochs(MLReel):
    def construct(self):
        h = heading("Epoch = one full pass")
        data = VGroup(*[Rectangle(width=0.22, height=1.0, stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.35 + 0.3 * (i % 2))
                        for i in range(28)]).arrange(RIGHT, buff=0.02).move_to(UP * 3.4)
        dl = label("60,000 images", size=24, color=T.MUTED).next_to(data, UP, buff=0.12)
        cursor = Rectangle(width=0.5, height=1.2, stroke_color=T.PROGRESS, stroke_width=3).move_to(data[0:2])
        with self.voiceover("e1"):
            self.play(Write(h), FadeIn(data), FadeIn(dl), run_time=0.6)
            self.add(cursor)
            self.play(cursor.animate.move_to(data[26:28]), run_time=2.0, rate_func=linear)
            calc = Text("60,000 / 64 ≈ 940 steps", font=T.FONT, font_size=34, color=T.FG).move_to(UP * 1.6)
            self.play(Write(calc), run_time=0.8)
            self.until(0.8)
            many = tag("train for many epochs", T.PROGRESS, 26).move_to(UP * 0.6)
            self.play(FadeIn(many), run_time=0.4)
        self.clear()


class Loop(MLReel):
    def construct(self):
        h = heading("The full loop")
        code = CodeBlock(LOOP, size=18, title="train.py")
        code.shift(UP * (4.3 - code.get_top()[1]))
        notes = {}
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(0), run_time=0.3)
            self.until(0.35)
            self.play(code.focus(1, T.SUCCESS), run_time=0.3)
            notes[1] = tag("dropout on, BN updates", T.SUCCESS, 22).next_to(code, DOWN, buff=0.25)
            self.play(FadeIn(notes[1]), run_time=0.3)
        with self.voiceover("c2"):
            self.play(FadeOut(notes[1]), code.focus([2, 3, 4, 5], T.PROGRESS), run_time=0.4)
        with self.voiceover("c3"):
            self.play(code.focus([7, 8, 9], T.NORMAL), run_time=0.4)
            n2 = tag("no gradients: faster, less memory", T.NORMAL, 22).next_to(code, DOWN, buff=0.25)
            self.until(0.5)
            self.play(FadeIn(n2), run_time=0.3)
        with self.voiceover("c4"):
            self.play(FadeOut(n2), code.focus([10, 11, 12], T.SUCCESS), run_time=0.4)
            n3 = tag("keep the best model", T.SUCCESS, 22).next_to(code, DOWN, buff=0.25)
            self.play(FadeIn(n3), run_time=0.3)
        self.clear()


class Curves(MLReel):
    def construct(self):
        ax = plot_axes(x_range=(0, 20, 5), y_range=(0, 2.5, 0.5), width=6.0, height=4.4, x_label="epoch",
                       y_label="loss", numbers=True).move_to(UP * 2.4 + RIGHT * 0.2)
        tr = ax.plot(lambda e: 2.2 * math.exp(-e / 4) + 0.08, x_range=[0, 20], color=T.NORMAL, stroke_width=4)
        va = ax.plot(lambda e: 2.2 * math.exp(-e / 4) + 0.3 + 0.005 * max(0, e - 6) ** 2, x_range=[0, 20],
                     color=T.PROGRESS, stroke_width=4)
        leg = VGroup(tag("train", T.NORMAL, 22), tag("validation", T.PROGRESS, 22)).arrange(RIGHT, buff=0.3)
        leg.move_to(DOWN * 0.9)
        with self.voiceover("v1"):
            self.play(Create(ax), FadeIn(leg), run_time=0.6)
            self.play(Create(tr), run_time=1.0)
            self.until(0.35)
            self.play(Create(va), run_time=1.4)
            self.until(0.8)
            of = tag("overfitting starts", T.FAILURE, 24).move_to(ax.c2p(15, 2.0))
            self.play(FadeIn(of), run_time=0.4)
        with self.voiceover("v2"):
            xs = [i / 10 for i in range(201)]
            best = min(xs, key=lambda e: 2.2 * math.exp(-e / 4) + 0.3 + 0.005 * max(0, e - 6) ** 2)
            stop = DashedLine(ax.c2p(best, 0), ax.c2p(best, 2.4), color=T.SUCCESS, stroke_width=3)
            dot = Dot(ax.c2p(best, 2.2 * math.exp(-best / 4) + 0.3), radius=0.12, color=T.SUCCESS)
            self.play(Create(stop), FadeIn(dot), run_time=0.6)
            es = tag("early stopping: ship this checkpoint", T.SUCCESS, 24).move_to(DOWN * 1.6)
            self.play(FadeIn(es), run_time=0.4)
        self.clear()


class Schedule(MLReel):
    def construct(self):
        h = heading("Learning-rate schedule")
        ax = plot_axes(x_range=(0, 100, 25), y_range=(0, 1.2, 0.5), width=6.0, height=3.6, x_label="training step",
                       y_label="learning rate").move_to(UP * 2.4 + RIGHT * 0.2)

        def lr(s):
            return s / 10 if s < 10 else 0.5 * (1 + math.cos(math.pi * (s - 10) / 90))
        c = ax.plot(lr, x_range=[0, 100], color=T.SUCCESS, stroke_width=5)
        with self.voiceover("s1"):
            self.play(Write(h), Create(ax), run_time=0.6)
            self.until(0.3)
            self.play(Create(c), run_time=1.6)
            labs = VGroup(label("warm-up", size=22, color=T.PROGRESS).move_to(ax.c2p(8, 1.15)),
                          label("cosine decay", size=22, color=T.SUCCESS).move_to(ax.c2p(62, 0.8)))
            self.play(FadeIn(labs), run_time=0.4)
            self.until(0.8)
            t = tag("big steps early, fine steps late", T.NORMAL, 24).move_to(DOWN * 0.5)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Epochs over the data", T.NORMAL), ("train() / eval() + no_grad", T.PROGRESS),
                          ("Checkpoint the best", T.SUCCESS), ("Early stop + LR schedule", T.FAILURE)],
                   "o2", "Train loss keeps falling, but val loss\nrose from epoch 6. What do you do?",
                   "Part 3: Convolutions visualized", 29)
