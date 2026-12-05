"""AI/ML Playlist #32: Transfer learning and fine-tuning (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

FOODS = ["pani puri", "vada pav", "dosa", "momos", "samosa"]


def backbone(n=6, w=0.55, h=1.8, y=2.6, x0=-2.6):
    blocks = VGroup(*[RoundedRectangle(width=w, height=h - 0.1 * i, corner_radius=0.06, stroke_color=T.NORMAL,
                                       stroke_width=2, fill_color=T.NORMAL, fill_opacity=0.25) for i in range(n)])
    blocks.arrange(RIGHT, buff=0.12).move_to(UP * y + RIGHT * (x0 + blocks.width / 2 if False else 0))
    blocks.shift(LEFT * 0.7)
    return blocks


def lock_icon(color=T.MUTED):
    body = RoundedRectangle(width=0.36, height=0.3, corner_radius=0.05, stroke_color=color, fill_color=color, fill_opacity=1)
    arc = Arc(radius=0.12, start_angle=0, angle=PI, color=color, stroke_width=4).next_to(body, UP, buff=-0.02)
    return VGroup(body, arc)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(32).move_to(UP * 4.9)
        foods = VGroup(*[tag(f, T.PROGRESS, 26) for f in FOODS]).arrange_in_grid(2, 3, buff=0.2).move_to(UP * 3.7)
        n = label("only 500 photos", size=28, color=T.MUTED).move_to(UP * 2.5)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), LaggedStart(*[FadeIn(f, shift=UP * 0.1) for f in foods], lag_ratio=0.15), run_time=1.0)
            self.until(0.7)
            self.play(FadeIn(n), run_time=0.4)
        with self.voiceover("h2"):
            scratch = tag("from scratch: millions of images", T.FAILURE, 26).move_to(UP * 1.5)
            self.play(FadeIn(scratch), run_time=0.4)
            self.until(0.4)
            self.play(scratch.animate.set_opacity(0.3), run_time=0.3)
            t = big_text("Transfer learning", T.SUCCESS, 42).move_to(UP * 0.3)
            self.until(0.7)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Idea(MLReel):
    def construct(self):
        h = heading("What a pretrained net knows")
        bb = backbone()
        head = RoundedRectangle(width=0.55, height=1.0, corner_radius=0.06, stroke_color=T.FAILURE, stroke_width=2,
                                fill_color=T.FAILURE, fill_opacity=0.3).next_to(bb, RIGHT, buff=0.25)
        labels = VGroup(label("edges,\ncolours", size=20, color=T.NORMAL).next_to(bb[0:2], DOWN, buff=0.2),
                        label("textures,\nshapes", size=20, color=T.NORMAL).next_to(bb[2:5], DOWN, buff=0.2),
                        label("1000\nclasses", size=20, color=T.FAILURE).next_to(head, DOWN, buff=0.2))
        with self.voiceover("i1"):
            self.play(Write(h), LaggedStart(*[FadeIn(b) for b in bb], lag_ratio=0.1), run_time=1.0)
            self.until(0.3)
            self.play(FadeIn(labels[0]), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(labels[1]), run_time=0.4)
            self.until(0.8)
            u = tag("useful for almost any image", T.SUCCESS, 26).move_to(UP * 0.0)
            self.play(FadeIn(u), run_time=0.4)
        with self.voiceover("i2"):
            self.play(FadeIn(head), FadeIn(labels[2]), run_time=0.5)
            self.play(Indicate(head, color=T.FAILURE), run_time=0.6)
        self.wait(0.2)


class Freeze(MLReel):
    def construct(self):
        bb = backbone()
        head = RoundedRectangle(width=0.55, height=1.0, corner_radius=0.06, stroke_color=T.FAILURE, stroke_width=2,
                                fill_color=T.FAILURE, fill_opacity=0.3).next_to(bb, RIGHT, buff=0.25)
        self.add(bb, head)
        locks = VGroup(*[lock_icon().next_to(b, UP, buff=0.12) for b in bb])
        new = RoundedRectangle(width=0.55, height=1.0, corner_radius=0.06, stroke_color=T.SUCCESS, stroke_width=3,
                               fill_color=T.SUCCESS, fill_opacity=0.35).move_to(head)
        outs = VGroup(*[label(f, size=20, color=T.SUCCESS) for f in FOODS]).arrange(DOWN, buff=0.08)
        outs.next_to(new, RIGHT, buff=0.2)
        with self.voiceover("f1"):
            self.play(LaggedStart(*[FadeIn(l, shift=DOWN * 0.1) for l in locks], lag_ratio=0.1),
                      *[b.animate.set_fill(T.MUTED, opacity=0.25).set_stroke(T.MUTED) for b in bb], run_time=0.9)
            fr = tag("frozen backbone", T.MUTED, 24).move_to(UP * 0.7 + LEFT * 0.8)
            self.play(FadeIn(fr), run_time=0.3)
            self.until(0.5)
            self.play(head.animate.shift(UP * 1.6).set_opacity(0), run_time=0.5)
            self.play(FadeIn(new), FadeIn(outs), run_time=0.6)
        with self.voiceover("f2"):
            self.play(Indicate(new, color=T.SUCCESS, scale_factor=1.2), run_time=0.7)
            tr = tag("train only the new head", T.SUCCESS, 26).move_to(DOWN * 0.3)
            self.play(FadeIn(tr), run_time=0.4)
            self.until(0.6)
            f = tag("fast · works with 500 photos", T.PROGRESS, 24).move_to(DOWN * 1.1)
            self.play(FadeIn(f), run_time=0.4)
        self.clear()


class Tune(MLReel):
    def construct(self):
        h = heading("Fine-tuning")
        bb = backbone()
        for b in bb[:4]:
            b.set_fill(T.MUTED, opacity=0.25).set_stroke(T.MUTED)
        locks = VGroup(*[lock_icon().next_to(b, UP, buff=0.12) for b in bb])
        new = RoundedRectangle(width=0.55, height=1.0, corner_radius=0.06, stroke_color=T.SUCCESS, stroke_width=3,
                               fill_color=T.SUCCESS, fill_opacity=0.35).next_to(bb, RIGHT, buff=0.25)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(bb), FadeIn(locks), FadeIn(new), run_time=0.6)
            self.until(0.2)
            self.play(FadeOut(locks[4:]), *[b.animate.set_fill(T.PROGRESS, opacity=0.35).set_stroke(T.PROGRESS)
                                             for b in bb[4:]], run_time=0.6)
            lr = tag("tiny learning rate: 1e-5", T.PROGRESS, 26).move_to(UP * 0.6)
            self.until(0.5)
            self.play(FadeIn(lr), run_time=0.4)
        with self.voiceover("t2"):
            rule = VGroup(tag("little data, similar images → freeze more", T.NORMAL, 22),
                          tag("more data, different images → tune more", T.PROGRESS, 22)).arrange(DOWN, buff=0.18)
            rule.move_to(DOWN * 0.7)
            self.play(FadeIn(rule[0]), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(rule[1]), run_time=0.4)
        self.clear()


CODE = """from torchvision import models

model = models.resnet50(weights="IMAGENET1K_V2")
for p in model.parameters():
    p.requires_grad = False                 # freeze
model.fc = nn.Linear(model.fc.in_features, 5)   # new head

opt = torch.optim.Adam(model.fc.parameters(), lr=1e-3)
# later: unfreeze model.layer4 with lr=1e-5"""


class Code(MLReel):
    def construct(self):
        h = heading("With torchvision")
        code = CodeBlock(CODE, size=19, title="transfer.py").move_to(UP * 2.6)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(2), run_time=0.3)
            self.until(0.45)
            self.play(code.focus([3, 4], T.MUTED), run_time=0.3)
            self.until(0.7)
            self.play(code.focus(5, T.SUCCESS), run_time=0.3)
        with self.voiceover("c2"):
            self.play(code.focus(7, T.SUCCESS), run_time=0.3)
            self.until(0.35)
            self.play(code.focus(8, T.PROGRESS), run_time=0.3)
            self.until(0.65)
            l = tag("same idea → fine-tuning LLMs (#53)", T.NORMAL, 24).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(l), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Borrow a pretrained backbone", T.NORMAL), ("Swap + train the head", T.SUCCESS),
                          ("Fine-tune with tiny LR", T.PROGRESS)],
                   "o2", "X-rays look nothing like ImageNet.\nFreeze the backbone or fine-tune more?",
                   "Object detection basics with YOLO", 33)
