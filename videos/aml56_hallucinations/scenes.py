"""AI/ML Playlist #56: Hallucinations: why they happen and how to reduce them (vertical Reel)."""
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
        badge = series_badge(56).move_to(UP * 4.9)
        cases = VGroup(*[mono_tag(c, T.NORMAL, 20) for c in ("Sharma v. Union Bank (2014) 3 SCC 412",
                                                            "Mehta v. Reliance Corp (2017) 9 SCC 88",
                                                            "Iyer v. State of Kerala (2011) 5 SCC 230")]).arrange(DOWN, buff=0.15)
        cases.move_to(UP * 3.5)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.1) for c in cases], lag_ratio=0.3), run_time=1.2)
            self.until(0.45)
            stamp = tag("ALL INVENTED", T.FAILURE, 34).move_to(UP * 3.5).rotate(0.15)
            self.play(FadeIn(stamp, scale=1.4), *[c.animate.set_opacity(0.4) for c in cases], run_time=0.5)
        with self.voiceover("h2"):
            t = VGroup(big_text("Hallucination", T.FAILURE, 44), label("fluent · confident · wrong", size=26, color=T.MUTED))
            t.arrange(DOWN, buff=0.15).move_to(UP * 1.4)
            self.play(Write(t[0]), FadeIn(t[1]), run_time=0.8)
        self.clear()


class Why(MLReel):
    def construct(self):
        h = heading("Why it happens")
        g = VGroup(tag("goal: plausible", T.PROGRESS, 28), tag("not: true", T.FAILURE, 28)).arrange(RIGHT, buff=0.4).move_to(UP * 3.9)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(g), run_time=0.5)
            real = mono_tag("(2014) 3 SCC 412", T.SUCCESS, 22)
            fake = mono_tag("(2014) 3 SCC 412", T.FAILURE, 22)
            VGroup(real, fake).arrange(RIGHT, buff=0.5).move_to(UP * 3.0)
            self.until(0.65)
            self.play(FadeIn(real), FadeIn(fake), run_time=0.4)
            lb = VGroup(label("real", size=20, color=T.SUCCESS).next_to(real, DOWN, buff=0.08),
                        label("fake", size=20, color=T.FAILURE).next_to(fake, DOWN, buff=0.08))
            self.play(FadeIn(lb), run_time=0.3)
        with self.voiceover("w2"):
            blur = VGroup(tag("common facts: sharp", T.SUCCESS, 24), tag("rare facts: blurry", T.PROGRESS, 24)).arrange(DOWN, buff=0.15)
            blur.move_to(UP * 1.6)
            self.play(FadeIn(blur), run_time=0.5)
            self.until(0.55)
            idk = tag("training rewards answering, not \"I don't know\"", T.FAILURE, 20).move_to(UP * 0.6)
            self.play(FadeIn(idk), run_time=0.4)
        with self.voiceover("w3"):
            more = VGroup(tag("sampling randomness", T.MUTED, 22), tag("knowledge cutoff", T.MUTED, 22)).arrange(RIGHT, buff=0.2)
            more.move_to(DOWN * 0.3)
            self.play(FadeIn(more), run_time=0.5)
        self.clear()


class Types(MLReel):
    def construct(self):
        h = heading("Watch out for")
        ts = VGroup(*[tag(t, T.FAILURE, 26) for t in ("made-up facts", "fake citations + links", "wrong arithmetic",
                                                     "misreading your document")]).arrange(DOWN, buff=0.22).move_to(UP * 2.9)
        with self.voiceover("t1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.05, 0.25, 0.5, 0.7)):
                self.until(f)
                self.play(FadeIn(ts[i], shift=UP * 0.1), run_time=0.35)
        self.clear()


class Fixes(MLReel):
    def construct(self):
        h = heading("How to reduce them")
        items = [("RAG: answer from given docs, cite", T.SUCCESS), ("low temperature for facts", T.NORMAL),
                 ("allow \"I don't know\"", T.NORMAL), ("tools: calculator, search, code", T.NORMAL),
                 ("sample several, check agreement", T.PROGRESS), ("high stakes → human verifies", T.FAILURE)]
        rows = VGroup(*[tag(t, c, 24) for t, c in items]).arrange(DOWN, buff=0.18).move_to(UP * 2.4)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.15)
            self.play(FadeIn(rows[0], shift=UP * 0.1), run_time=0.5)
        with self.voiceover("f2"):
            for i, f in zip((1, 2, 3), (0.05, 0.3, 0.55)):
                self.until(f)
                self.play(FadeIn(rows[i], shift=UP * 0.1), run_time=0.35)
        with self.voiceover("f3"):
            self.play(FadeIn(rows[4], shift=UP * 0.1), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(rows[5], shift=UP * 0.1), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Plausible ≠ true", T.FAILURE), ("Ground with RAG", T.SUCCESS),
                          ("Allow abstaining + tools", T.NORMAL), ("Verify high stakes", T.PROGRESS)],
                   "o2", "Why is a hallucination more dangerous when\nit's written fluently and confidently?",
                   "Part 7: Autoencoders and VAEs", 57)
