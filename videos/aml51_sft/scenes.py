"""AI/ML Playlist #51: Instruction tuning and SFT (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def pair(prompt, answer, y):
    p = tag(prompt, T.NORMAL, 20)
    a = tag(answer, T.SUCCESS, 20)
    g = VGroup(p, a).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
    if g.width > 7.0:
        g.scale_to_fit_width(7.0)
    return g.move_to(UP * y)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(51).move_to(UP * 4.9)
        q = VGroup(label("you:", size=24, color=T.MUTED), tag("How do I make chai?", T.NORMAL, 24)).arrange(RIGHT, buff=0.2)
        a = VGroup(label("base:", size=24, color=T.MUTED), tag("How do I make coffee? How do I...", T.FAILURE, 24)).arrange(RIGHT, buff=0.2)
        b = VGroup(label("tuned:", size=24, color=T.MUTED), tag("Boil water, add tea leaves...", T.SUCCESS, 24)).arrange(RIGHT, buff=0.2)
        VGroup(q, a, b).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(UP * 3.2)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(q), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(a), run_time=0.4)
            self.until(0.75)
            self.play(FadeIn(b), run_time=0.4)
        with self.voiceover("h2"):
            t = VGroup(big_text("SFT", T.SUCCESS, 50), label("supervised fine-tuning", size=26, color=T.MUTED)).arrange(DOWN, buff=0.1)
            t.move_to(UP * 0.8)
            self.play(Write(t[0]), FadeIn(t[1]), run_time=0.7)
        self.clear()


class Data(MLReel):
    def construct(self):
        h = heading("Prompt → ideal answer")
        ps = VGroup(pair("Explain photosynthesis to a 10-year-old", "Plants are like tiny chefs that cook with sunlight...", 3.8),
                    pair("Write a polite leave application", "Respected Sir/Madam, I request leave on...", 2.6),
                    pair("Fix this Python bug", "The loop runs one step too far. Change range(n+1)...", 1.4))
        with self.voiceover("d1"):
            self.play(Write(h), run_time=0.4)
            for i, f in enumerate((0.2, 0.45, 0.7)):
                self.until(f)
                self.play(FadeIn(ps[i], shift=UP * 0.1), run_time=0.5)
        with self.voiceover("d2"):
            who = VGroup(tag("skilled people", T.PROGRESS, 24), tag("strong models + checks", T.PROGRESS, 24)).arrange(RIGHT, buff=0.2)
            who.move_to(UP * 0.1)
            self.play(FadeIn(who), run_time=0.5)
            self.until(0.6)
            n = tag("10K – a few million examples", T.NORMAL, 24).move_to(DOWN * 0.8)
            self.play(FadeIn(n), run_time=0.4)
        self.clear()


class Template(MLReel):
    def construct(self):
        h = heading("Chat template")
        lines = VGroup(mono_tag("<|system|> You are a helpful assistant.", T.MUTED, 20),
                       mono_tag("<|user|> Write a polite leave application", T.NORMAL, 20),
                       mono_tag("<|assistant|> Respected Sir/Madam, ...", T.SUCCESS, 20)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        if lines.width > 7.1:
            lines.scale_to_fit_width(7.1)
        lines.move_to(UP * 3.0)
        with self.voiceover("t1"):
            self.play(Write(h), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.1) for l in lines], lag_ratio=0.35), run_time=1.4)
            self.until(0.7)
            t = tag("whose turn is it?", T.PROGRESS, 26).move_to(UP * 1.2)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Loss(MLReel):
    def construct(self):
        h = heading("Loss only on the answer")
        toks = VGroup(*[mono_tag(w, T.NORMAL if i < 5 else T.SUCCESS, 20) for i, w in
                        enumerate(["<user>", "Explain", "gravity", "simply", "<asst>", "Things", "fall", "because", "..."])])
        toks.arrange(RIGHT, buff=0.05)
        if toks.width > 7.1:
            toks.scale_to_fit_width(7.1)
        toks.move_to(UP * 3.4)
        mask = VGroup(*[label("✗" if i < 5 else "✓", size=24, color=T.MUTED if i < 5 else T.SUCCESS).next_to(t, DOWN, buff=0.12)
                        for i, t in enumerate(toks)])
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(toks), run_time=0.7)
            self.until(0.45)
            self.play(LaggedStart(*[FadeIn(m) for m in mask], lag_ratio=0.08), run_time=1.0)
            r = tag("learns to respond, not to imitate users", T.SUCCESS, 22).move_to(UP * 1.8)
            self.play(FadeIn(r), run_time=0.4)
        self.clear()


class Small(MLReel):
    def construct(self):
        h = heading("Tiny compared to pretraining")
        rows = VGroup()
        for name, w, txt, col in (("pretraining", 6.0, "trillions of tokens · months", T.NORMAL),
                                  ("SFT", 0.25, "thousands of examples · hours", T.SUCCESS)):
            r = Rectangle(width=w, height=0.45, stroke_width=0, fill_color=col, fill_opacity=0.8)
            rows.add(VGroup(label(name, size=24, color=col), r, label(txt, size=20, color=T.MUTED)).arrange(DOWN, buff=0.08,
                                                                                                         aligned_edge=LEFT))
        rows.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(UP * 3.1)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(rows[0]), run_time=0.6)
            self.play(FadeIn(rows[1]), run_time=0.5)
            self.until(0.35)
            b = VGroup(tag("teaches format + behaviour", T.SUCCESS, 24), tag("not new knowledge", T.FAILURE, 24)).arrange(RIGHT, buff=0.2)
            if b.width > 7.1:
                b.scale_to_fit_width(7.1)
            b.move_to(UP * 0.9)
            self.play(FadeIn(b), run_time=0.5)
            self.until(0.75)
            l = tag("~1,000 great examples go a long way", T.PROGRESS, 22).move_to(UP * 0.1)
            self.play(FadeIn(l), run_time=0.4)
        self.clear()


class Limit(MLReel):
    def construct(self):
        h = heading("SFT only imitates")
        a = VGroup(tag("answer A", T.NORMAL, 26), tag("answer B", T.NORMAL, 26)).arrange(RIGHT, buff=0.6).move_to(UP * 3.5)
        q = label("both OK... which do people prefer?", size=26, color=T.PROGRESS).move_to(UP * 2.4)
        with self.voiceover("x1"):
            self.play(Write(h), FadeIn(a), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(q), run_time=0.4)
            self.until(0.75)
            n = tag("next: RLHF", T.SUCCESS, 28).move_to(UP * 1.2)
            self.play(FadeIn(n), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Prompt + ideal answer pairs", T.NORMAL), ("Chat template tokens", T.MUTED),
                          ("Loss only on the answer", T.SUCCESS), ("Autocomplete → assistant", T.PROGRESS)],
                   "o2", "Why not compute the loss on the\nuser's prompt tokens too?",
                   "RLHF, DPO and alignment", 52)
