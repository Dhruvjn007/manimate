"""AI/ML Playlist #40: Multi-head attention (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

WORDS = ["Priya", "gave", "Rahul", "her", "laptop", "she"]


def heat(pattern, color, cell=0.3):
    n = len(WORDS)
    g = VGroup()
    for r in range(n):
        for c in range(n):
            g.add(Square(cell, stroke_color=T.MUTED, stroke_width=0.6, fill_color=color,
                         fill_opacity=0.08 + 0.85 * pattern(r, c)).move_to([c * cell, -r * cell, 0]))
    return g.center()


def coref(r, c):
    return 1.0 if (r in (3, 5) and c == 0) else (0.3 if r == c else 0.0)


def grammar(r, c):
    return 1.0 if (r == 1 and c in (0, 2, 4)) else (0.4 if r == c else 0.05)


def local(r, c):
    return 1.0 if abs(r - c) == 1 else (0.3 if r == c else 0.0)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(40).move_to(UP * 4.9)
        s = label("Priya gave Rahul her old laptop", size=30)
        s2 = label("because she bought a new one", size=30)
        sent = VGroup(s, s2).arrange(DOWN, buff=0.2).move_to(UP * 3.6)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(sent, lag_ratio=0.05), run_time=1.0)
        rels = VGroup(tag("who gave?", T.NORMAL, 24), tag("to whom?", T.PROGRESS, 24), tag("she = ?", T.SUCCESS, 24),
                      tag("old vs new", T.FAILURE, 24)).arrange_in_grid(2, 2, buff=0.2).move_to(UP * 1.8)
        with self.voiceover("h2"):
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in rels], lag_ratio=0.25), run_time=1.2)
            self.until(0.65)
            t = big_text("Multi-head attention", T.SUCCESS, 40).move_to(UP * 0.2)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Heads(MLReel):
    def construct(self):
        h = heading("Several heads in parallel")
        maps = VGroup()
        for name, pat, col in (("head 1", coref, T.SUCCESS), ("head 2", grammar, T.NORMAL), ("head 3", local, T.PROGRESS)):
            g = heat(pat, col, 0.3)
            maps.add(VGroup(tag(name, col, 22), g).arrange(DOWN, buff=0.15))
        maps.arrange(RIGHT, buff=0.35).move_to(UP * 2.9)
        with self.voiceover("m1"):
            self.play(Write(h), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.2) for m in maps], lag_ratio=0.3), run_time=1.2)
            own = label("each head: its own Q, K, V", size=24, color=T.MUTED).move_to(UP * 0.9)
            self.until(0.55)
            self.play(FadeIn(own), run_time=0.4)
        with self.voiceover("m2"):
            descs = VGroup(label("pronoun → name", size=20, color=T.SUCCESS), label("verb → subject", size=20, color=T.NORMAL),
                           label("neighbours", size=20, color=T.PROGRESS))
            for d, m in zip(descs, maps):
                d.next_to(m, DOWN, buff=0.15)
            self.play(FadeOut(own), run_time=0.2)
            for i, f in enumerate((0.05, 0.4, 0.75)):
                self.until(f)
                self.play(FadeIn(descs[i]), Circumscribe(maps[i][1], color=descs[i].get_color()), run_time=0.6)
        self.clear()


class Combine(MLReel):
    def construct(self):
        h = heading("Combine the heads")
        cols = [T.SUCCESS, T.NORMAL, T.PROGRESS, T.FAILURE]
        parts = VGroup(*[VGroup(*[Square(0.24, stroke_color=c, stroke_width=1.5, fill_color=c, fill_opacity=0.6)
                                  for _ in range(4)]).arrange(DOWN, buff=0.02) for c in cols]).arrange(RIGHT, buff=0.5)
        parts.move_to(UP * 3.3)
        pl = VGroup(*[label(f"h{i + 1}", size=20, color=c).next_to(p, UP, buff=0.1) for i, (p, c) in enumerate(zip(parts, cols))])
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(parts), FadeIn(pl), run_time=0.6)
            self.until(0.3)
            self.play(parts.animate.arrange(RIGHT, buff=0.0).move_to(UP * 3.3), FadeOut(pl), run_time=0.7)
            cl = label("concatenate", size=22, color=T.MUTED).next_to(parts, UP, buff=0.12)
            self.play(FadeIn(cl), run_time=0.3)
            wo = tag("× W_O", T.PROGRESS, 26).next_to(parts, RIGHT, buff=0.4)
            out = VGroup(*[Square(0.24, stroke_color=T.FG, stroke_width=1.5, fill_color=T.FG, fill_opacity=0.5)
                           for _ in range(4)]).arrange(DOWN, buff=0.02).next_to(wo, RIGHT, buff=0.4)
            self.until(0.6)
            self.play(FadeIn(wo), FadeIn(out), run_time=0.5)
        with self.voiceover("c2"):
            m = Text("512 = 8 heads × 64", font=T.FONT, font_size=36, color=T.FG).move_to(UP * 1.6)
            self.play(Write(m), run_time=0.8)
            self.until(0.6)
            c = tag("same cost as one big head", T.SUCCESS, 26).move_to(UP * 0.6)
            self.play(FadeIn(c), run_time=0.4)
        self.clear()


class Scale(MLReel):
    def construct(self):
        h = heading("How many heads?")
        a = VGroup(label("Original Transformer", size=26, color=T.MUTED), big_text("8 heads", T.NORMAL, 40)).arrange(DOWN, buff=0.1)
        b = VGroup(label("GPT-3", size=26, color=T.MUTED), big_text("96 heads × 96 layers", T.SUCCESS, 36)).arrange(DOWN, buff=0.1)
        a.move_to(UP * 3.5)
        b.move_to(UP * 1.8)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(a), run_time=0.6)
            self.until(0.4)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Many heads in parallel", T.NORMAL), ("Each spots a relationship", T.SUCCESS),
                          ("Concat + W_O mixes them", T.PROGRESS)],
                   "o2", "If every head learned the same\npattern, what would the model lose?",
                   "Positional encoding: sinusoidal, then RoPE", 41)
