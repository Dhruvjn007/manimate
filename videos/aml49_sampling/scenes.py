"""AI/ML Playlist #49: Sampling: temperature, top-k, top-p (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math
from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Table, big_text, tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

WORDS = ["hot", "fresh", "masala", "kadak", "happy", "cosmic"]
LOGITS = [2.6, 2.1, 1.7, 1.4, 0.6, -0.4]


def softmax(ls, t=1.0):
    e = [math.exp(l / t) for l in ls]
    s = sum(e)
    return [x / s for x in e]


class Bars(VGroup):
    def __init__(self, probs, y=2.3, maxh=2.4, **kw):
        super().__init__(**kw)
        self.maxh, self.base_y = maxh, y - maxh / 2
        self.cols = VGroup()
        for i, (w, p) in enumerate(zip(WORDS, probs)):
            r = Rectangle(width=0.8, height=max(0.03, p * maxh / 0.6), stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.85)
            r.move_to([-3.0 + i * 1.2, self.base_y + r.height / 2, 0])
            pl = label(f"{p:.2f}", size=18).next_to(r, UP, buff=0.05)
            wl = label(w, size=20, color=T.MUTED).move_to([-3.0 + i * 1.2, self.base_y - 0.25, 0])
            self.cols.add(VGroup(r, pl, wl))
        self.add(self.cols)

    def to(self, probs, keep=None):
        self.generate_target()
        for i, (c, p) in enumerate(zip(self.target.cols, probs)):
            h = max(0.03, min(self.maxh * 1.6, p * self.maxh / 0.6))
            c[0].stretch_to_fit_height(h).move_to([c[0].get_x(), self.base_y + h / 2, 0])
            c[1].become(label(f"{p:.2f}", size=18).next_to(c[0], UP, buff=0.05))
            if keep is not None:
                c[0].set_fill(T.SUCCESS if i in keep else T.MUTED, opacity=0.85 if i in keep else 0.25)
        return MoveToTarget(self)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(49).move_to(UP * 4.9)
        p = tag("Tagline for a chai stall?", T.NORMAL, 28).move_to(UP * 4.0)
        a1 = tag("\"Kadak chai, kadak mood\"", T.SUCCESS, 24).move_to(UP * 2.9)
        a2 = tag("\"Every sip tells a story\"", T.PROGRESS, 24).move_to(UP * 2.1)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(p), run_time=0.5)
            self.until(0.15)
            self.play(FadeIn(a1, shift=UP * 0.1), run_time=0.4)
            self.play(FadeIn(a2, shift=UP * 0.1), run_time=0.4)
            self.until(0.6)
            t = tag("model outputs probabilities → we sample", T.FG, 24).move_to(UP * 0.9)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Greedy(MLReel):
    def construct(self):
        h = heading("Greedy decoding")
        bars = Bars(softmax(LOGITS))
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(bars), run_time=0.7)
            self.until(0.3)
            self.play(bars.cols[0][0].animate.set_fill(T.SUCCESS), Circumscribe(bars.cols[0], color=T.SUCCESS), run_time=0.7)
            self.until(0.6)
            loop = tag("\"hot hot hot hot hot...\"", T.FAILURE, 24).move_to(DOWN * 0.5)
            self.play(FadeIn(loop), run_time=0.4)
        self.clear()


class Temp(MLReel):
    def construct(self):
        h = heading("Temperature")
        bars = Bars(softmax(LOGITS))
        f = Text("softmax( logits / T )", font=T.FONT, font_size=32, color=T.PROGRESS).move_to(DOWN * 0.3)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(bars), run_time=0.6)
            self.until(0.4)
            self.play(Write(f), run_time=0.7)
        tl = tag("T = 1.0", T.NORMAL, 26).move_to(DOWN * 1.2)
        with self.voiceover("t2"):
            self.add(tl)
            self.play(bars.to(softmax(LOGITS, 0.4)), Transform(tl, tag("T = 0.4: focused", T.SUCCESS, 26).move_to(DOWN * 1.2)),
                      run_time=1.0)
            self.until(0.5)
            self.play(bars.to(softmax(LOGITS, 2.0)), Transform(tl, tag("T = 2.0: creative, risky", T.FAILURE, 26)
                                                                   .move_to(DOWN * 1.2)), run_time=1.0)
        self.clear()


class TopK(MLReel):
    def construct(self):
        h = heading("Top-k (k = 3)")
        probs = softmax(LOGITS)
        bars = Bars(probs)
        with self.voiceover("k1"):
            self.play(Write(h), FadeIn(bars), run_time=0.6)
            self.until(0.3)
            kept = probs[:3]
            s = sum(kept)
            new = [p / s if i < 3 else 0.0 for i, p in enumerate(probs)]
            self.play(bars.to(new, keep={0, 1, 2}), run_time=1.0)
            t = tag("no absurd long-tail picks", T.SUCCESS, 24).move_to(DOWN * 0.6)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class TopP(MLReel):
    def construct(self):
        h = heading("Top-p (p = 0.9)")
        probs = softmax(LOGITS)
        bars = Bars(probs)
        cum, keep = 0.0, set()
        for i, p in enumerate(probs):
            if cum < 0.9:
                keep.add(i)
            cum += p
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(bars), run_time=0.6)
            self.until(0.4)
            s = sum(probs[i] for i in keep)
            self.play(bars.to([probs[i] / s if i in keep else 0.0 for i in range(len(probs))], keep=keep), run_time=1.0)
            n = tag(f"{len(keep)} words make up 90%", T.SUCCESS, 24).move_to(DOWN * 0.5)
            self.play(FadeIn(n), run_time=0.4)
        with self.voiceover("p2"):
            c = VGroup(tag("confident → 1–2 words", T.NORMAL, 24), tag("unsure → 20 words", T.PROGRESS, 24)).arrange(DOWN, buff=0.15)
            c.move_to(DOWN * 1.3)
            self.play(FadeIn(c[0]), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(c[1]), run_time=0.4)
        self.clear()


CODE = """def sample(logits, temp=0.8, top_k=50, top_p=0.9):
    logits = logits / temp
    kth = torch.topk(logits, top_k).values[-1]
    logits[logits < kth] = -float("inf")       # top-k
    probs, idx = logits.softmax(-1).sort(descending=True)
    probs[probs.cumsum(-1) - probs > top_p] = 0  # top-p
    choice = torch.multinomial(probs / probs.sum(), 1)
    return idx[choice]"""


class Code(MLReel):
    def construct(self):
        h = heading("In code")
        code = CodeBlock(CODE, size=18, title="sample.py").move_to(UP * 2.8)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            for i, f in zip((1, 3, 5, 6), (0.1, 0.3, 0.55, 0.8)):
                self.until(f)
                self.play(code.focus(i, T.SUCCESS if i == 6 else T.PROGRESS), run_time=0.3)
        self.clear()


class Settings(MLReel):
    def construct(self):
        h = heading("Typical settings")
        tb = Table(["task", "temperature", "top-p"], [["code, facts", "0 – 0.3", "1.0"], ["chat", "0.7", "0.9"],
                                                      ["creative writing", "0.8 – 1.0", "0.9"]],
                   col_w=[2.9, 2.3, 1.5], row_h=0.85, size=28).move_to(UP * 2.8)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(tb.rows[0]), run_time=0.5)
            for i, f in enumerate((0.1, 0.4, 0.6)):
                self.until(f)
                self.play(FadeIn(tb.rows[i + 1], shift=UP * 0.1), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Greedy: always the max", T.MUTED), ("Temperature: randomness", T.PROGRESS),
                          ("Top-k: keep k best", T.NORMAL), ("Top-p: keep 90% mass", T.SUCCESS)],
                   "o2", "An LLM writes SQL for a bank's database.\nWhat temperature would you pick?",
                   "Context windows and the KV cache", 50)
