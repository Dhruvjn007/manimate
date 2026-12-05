"""AI/ML Playlist #47: How LLMs are trained: pretraining with next-token prediction (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(47).move_to(UP * 4.9)
        srcs = VGroup(*[tag(s, c, 24) for s, c in (("websites", T.NORMAL), ("books", T.PROGRESS), ("Wikipedia", T.SUCCESS),
                                                     ("code", T.FAILURE))]).arrange_in_grid(2, 2, buff=0.25).move_to(UP * 3.6)
        brain = RoundedRectangle(width=2.4, height=1.0, corner_radius=0.2, stroke_color=T.SUCCESS, stroke_width=3).move_to(UP * 1.6)
        bl = label("LLM", size=30, color=T.SUCCESS).move_to(brain)
        arrs = VGroup(*[Arrow(s.get_bottom(), brain.get_top(), buff=0.1, color=T.MUTED, stroke_width=2) for s in srcs])
        with self.voiceover("h1"):
            self.play(FadeIn(badge), LaggedStart(*[FadeIn(s) for s in srcs], lag_ratio=0.2), run_time=1.0)
            self.play(FadeIn(brain), FadeIn(bl), *[GrowArrow(a) for a in arrs], run_time=0.7)
            self.until(0.7)
            t = tag("one task: guess the next token", T.PROGRESS, 28).move_to(UP * 0.2)
            self.play(FadeIn(t, scale=0.9), run_time=0.5)
        self.clear()


class Next(MLReel):
    def construct(self):
        h = heading("Next-token prediction")
        words = ["The", "capital", "of", "India", "is", "New", "Delhi"]
        toks = VGroup(*[mono_tag(w, T.NORMAL, 24) for w in words]).arrange(RIGHT, buff=0.08)
        if toks.width > 7.1:
            toks.scale_to_fit_width(7.1)
        toks.move_to(UP * 3.5)
        for t in toks[5:]:
            t.set_opacity(0)
        with self.voiceover("n1"):
            self.play(Write(h), FadeIn(toks[:5]), run_time=0.7)
            self.until(0.35)
            q = tag("?", T.PROGRESS, 26).next_to(toks[4], RIGHT, buff=0.1)
            self.play(FadeIn(q), run_time=0.3)
            self.until(0.55)
            self.play(FadeOut(q), toks[5].animate.set_opacity(1).set_color(T.SUCCESS), run_time=0.4)
            self.until(0.8)
            self.play(toks[6].animate.set_opacity(1).set_color(T.SUCCESS), run_time=0.4)
        rows = VGroup()
        for i in range(1, 6):
            ctx = " ".join(words[:i])
            rows.add(VGroup(mono_tag(ctx, T.MUTED, 18), label("→", size=22), mono_tag(words[i], T.SUCCESS, 18)).arrange(RIGHT, buff=0.12))
        rows.arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to(UP * 1.2)
        with self.voiceover("n2"):
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in rows], lag_ratio=0.15), run_time=1.0)
            self.until(0.4)
            ss = tag("self-supervised: no labels needed", T.SUCCESS, 24).move_to(DOWN * 0.7)
            self.play(FadeIn(ss), run_time=0.4)
            self.until(0.75)
            ce = label("loss: cross-entropy on the true next token", size=22, color=T.MUTED).move_to(DOWN * 1.4)
            self.play(FadeIn(ce), run_time=0.3)
        self.clear()


class Why(MLReel):
    def construct(self):
        h = heading("Why it works")
        need = VGroup(*[tag(t, T.NORMAL, 26) for t in ("grammar", "facts", "reasoning patterns")]).arrange(RIGHT, buff=0.2)
        need.move_to(UP * 3.6)
        book = VGroup(label("...and the murderer was", size=28), tag("?", T.PROGRESS, 28)).arrange(RIGHT, buff=0.15)
        book.move_to(UP * 2.0)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(n, shift=UP * 0.1) for n in need], lag_ratio=0.3), run_time=0.9)
            self.until(0.65)
            self.play(FadeIn(book), run_time=0.5)
            u = label("needs to understand the plot", size=24, color=T.PROGRESS).next_to(book, DOWN, buff=0.2)
            self.play(FadeIn(u), run_time=0.3)
        self.clear()


class Scale(MLReel):
    def construct(self):
        h = heading("The scale")
        facts = VGroup(VGroup(big_text("~15T", T.SUCCESS, 44), label("tokens", size=24, color=T.MUTED)).arrange(DOWN, buff=0.05),
                       VGroup(big_text("1000s", T.NORMAL, 44), label("GPUs", size=24, color=T.MUTED)).arrange(DOWN, buff=0.05),
                       VGroup(big_text("months", T.PROGRESS, 44), label("of training", size=24, color=T.MUTED)).arrange(DOWN, buff=0.05),
                       VGroup(big_text("$ millions", T.FAILURE, 44), label("of compute", size=24, color=T.MUTED)).arrange(DOWN, buff=0.05))
        facts.arrange_in_grid(2, 2, buff=(0.8, 0.5)).move_to(UP * 2.6)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            for i, f in enumerate((0.15, 0.4, 0.55, 0.75)):
                self.until(f)
                self.play(FadeIn(facts[i], scale=0.9), run_time=0.4)
        self.clear()


class Data(MLReel):
    def construct(self):
        h = heading("Cleaning the data")
        steps = VGroup(*[tag(t, c, 26) for t, c in (("remove duplicates", T.NORMAL), ("filter low quality + toxic", T.FAILURE),
                                                    ("strip personal info", T.PROGRESS), ("mix in code + maths", T.SUCCESS))])
        steps.arrange(DOWN, buff=0.25).move_to(UP * 2.8)
        with self.voiceover("d1"):
            self.play(Write(h), run_time=0.4)
            for i, f in enumerate((0.15, 0.35, 0.6, 0.8)):
                self.until(f)
                self.play(FadeIn(steps[i], shift=UP * 0.1), run_time=0.35)
        self.clear()


class Base(MLReel):
    def construct(self):
        h = heading("The base model")
        you = VGroup(label("you:", size=24, color=T.MUTED), tag("What is the capital of France?", T.NORMAL, 24)).arrange(RIGHT, buff=0.2)
        it = VGroup(label("base:", size=24, color=T.MUTED), tag("What is the capital of Germany?", T.FAILURE, 24)).arrange(RIGHT, buff=0.2)
        for g in (you, it):
            if g.width > 7.1:
                g.scale_to_fit_width(7.1)
        you.move_to(UP * 3.5)
        it.move_to(UP * 2.5)
        with self.voiceover("b1"):
            self.play(Write(h), run_time=0.4)
            ac = tag("a brilliant autocomplete", T.PROGRESS, 26).move_to(UP * 4.3)
            self.play(FadeOut(h), FadeIn(ac), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(you), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(it), run_time=0.4)
            self.until(0.8)
            nx = tag("fix: instruction tuning (#51)", T.SUCCESS, 26).move_to(UP * 1.2)
            self.play(FadeIn(nx), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Predict the next token", T.PROGRESS), ("Trillions of tokens", T.NORMAL),
                          ("Self-supervised, no labels", T.SUCCESS), ("Result: a base model", T.FAILURE)],
                   "o2", "Why does predicting the next word force\na model to learn facts about the world?",
                   "Scaling laws: why bigger works", 48)
