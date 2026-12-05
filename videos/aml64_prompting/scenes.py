"""AI/ML Playlist #64: Prompt engineering techniques: few-shot, chain-of-thought (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)


def bubble_box(lines, color, width=6.8, size=20):
    t = VGroup(*[label(l, size=size) for l in lines]).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
    if t.width > width - 0.4:
        t.scale_to_fit_width(width - 0.4)
    r = RoundedRectangle(width=width, height=t.height + 0.35, corner_radius=0.15, stroke_color=color, stroke_width=2,
                         fill_color=color, fill_opacity=0.1)
    return VGroup(r, t.move_to(r).align_to(r, LEFT).shift(RIGHT * 0.2))


class Hook(MLReel):
    def construct(self):
        badge = series_badge(64).move_to(UP * 4.9)
        part = big_text("Part 8: Building with LLMs", T.PROGRESS, 36).move_to(UP * 4.1)
        bad = VGroup(tag("prompt A", T.FAILURE, 22), label("→ vague, generic", size=24, color=T.FAILURE)).arrange(RIGHT, buff=0.2)
        good = VGroup(tag("prompt B", T.SUCCESS, 22), label("→ exactly what you need", size=24, color=T.SUCCESS)).arrange(RIGHT, buff=0.2)
        VGroup(bad, good).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(UP * 2.7)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Write(part), run_time=0.8)
            self.until(0.35)
            self.play(FadeIn(bad), run_time=0.4)
            self.play(FadeIn(good), run_time=0.4)
            self.until(0.8)
            t = big_text("Prompt engineering", T.SUCCESS, 40).move_to(UP * 1.1)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Clear(MLReel):
    def construct(self):
        h = heading("1. Be specific")
        weak = bubble_box(["write about UPI"], T.FAILURE).move_to(UP * 3.9)
        strong = bubble_box(["Role: you're a fintech teacher.", "Task: explain UPI to first-year students.",
                             "Format: 5 bullet points,", "one Indian example each."], T.SUCCESS).move_to(UP * 2.2)
        parts = VGroup(*[tag(t, T.NORMAL, 20) for t in ("role", "context", "task", "format")]).arrange(RIGHT, buff=0.15).move_to(UP * 0.6)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.15)
            self.play(LaggedStart(*[FadeIn(p) for p in parts], lag_ratio=0.2), run_time=0.8)
            self.until(0.4)
            self.play(FadeIn(weak), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(strong), run_time=0.6)
        self.clear()


class FewShot(MLReel):
    def construct(self):
        h = heading("2. Few-shot")
        exs = VGroup(bubble_box(["Review: \"Food was amazing!\"  →  positive"], T.MUTED),
                     bubble_box(["Review: \"Delivery took 2 hours.\"  →  negative"], T.MUTED),
                     bubble_box(["Review: \"Biryani was cold but tasty.\"  →  ?"], T.NORMAL)).arrange(DOWN, buff=0.15).move_to(UP * 3.0)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.4)
            self.play(FadeIn(exs[0]), run_time=0.4)
            self.play(FadeIn(exs[1]), run_time=0.4)
        with self.voiceover("f2"):
            self.play(FadeIn(exs[2]), run_time=0.4)
            self.until(0.45)
            ans = tag("mixed", T.SUCCESS, 26).next_to(exs, DOWN, buff=0.25)
            self.play(FadeIn(ans, scale=0.9), run_time=0.4)
            self.until(0.7)
            nt = label("no training — just examples", size=22, color=T.MUTED).next_to(ans, DOWN, buff=0.15)
            self.play(FadeIn(nt), run_time=0.3)
        self.clear()


class CoT(MLReel):
    def construct(self):
        h = heading("3. Chain-of-thought")
        q = bubble_box(["Pens cost ₹12 each. Buy 5, get 1 free.", "How much for 12 pens?"], T.NORMAL).move_to(UP * 3.9)
        with self.voiceover("t1"):
            self.play(Write(h), run_time=0.3)
            add = tag("\"Let's think step by step.\"", T.PROGRESS, 24).move_to(UP * 2.8)
            self.until(0.5)
            self.play(FadeIn(add), run_time=0.4)
        with self.voiceover("t2"):
            self.play(FadeIn(q), FadeOut(add), run_time=0.4)
            self.until(0.3)
            fast = VGroup(label("instant:", size=22, color=T.MUTED), tag("₹144", T.FAILURE, 24)).arrange(RIGHT, buff=0.2).move_to(UP * 2.7)
            self.play(FadeIn(fast), run_time=0.4)
            self.until(0.5)
            steps = VGroup(label("every 6 pens: pay for 5", size=22), label("12 pens = 2 groups → pay for 10", size=22),
                           label("10 × ₹12 = ₹120", size=24, color=T.SUCCESS)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
            steps.move_to(UP * 1.4)
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.1) for s in steps], lag_ratio=0.4), run_time=1.2)
        self.clear()


class Structure(MLReel):
    def construct(self):
        h = heading("More tricks")
        t = VGroup(mono_tag('"""paste the document here"""', T.NORMAL, 20), mono_tag("<review>...</review>", T.NORMAL, 20)).arrange(DOWN, buff=0.12)
        t.move_to(UP * 3.7)
        d = label("delimiters separate instructions from data", size=22, color=T.MUTED).next_to(t, DOWN, buff=0.12)
        j = mono_tag('{"sentiment": "mixed", "score": 0.4}', T.SUCCESS, 20).move_to(UP * 2.1)
        jl = label("ask for JSON when code reads it", size=22, color=T.MUTED).next_to(j, DOWN, buff=0.12)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(t), FadeIn(d), run_time=0.7)
            self.until(0.35)
            self.play(FadeIn(j), FadeIn(jl), run_time=0.5)
            self.until(0.7)
            k = tag("key instructions at start or end", T.PROGRESS, 22).move_to(UP * 0.8)
            self.play(FadeIn(k), run_time=0.4)
        self.clear()


CODE = """messages = [
    {"role": "system", "content": "Classify review sentiment."},
    {"role": "user", "content": "Food was amazing!"},
    {"role": "assistant", "content": "positive"},
    {"role": "user", "content": "Delivery took 2 hours."},
    {"role": "assistant", "content": "negative"},
    {"role": "user", "content": "Biryani was cold but tasty."},
]"""


class Code(MLReel):
    def construct(self):
        h = heading("Few-shot in code")
        code = CodeBlock(CODE, size=18, title="prompt.py").move_to(UP * 2.8)
        with self.voiceover("k1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(1), run_time=0.3)
            self.until(0.4)
            self.play(code.focus([2, 3, 4, 5], T.MUTED), run_time=0.3)
            self.until(0.75)
            self.play(code.focus(6, T.SUCCESS), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Be specific: role, task, format", T.NORMAL), ("Few-shot examples", T.PROGRESS),
                          ("Think step by step", T.SUCCESS), ("Delimiters + JSON", T.FAILURE)],
                   "o2", "Rewrite this weak prompt:\n\"write something about cricket\"",
                   "Calling LLM APIs and structured outputs", 65)
