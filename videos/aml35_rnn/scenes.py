"""AI/ML Playlist #35: RNNs: memory in networks (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

WORDS = ["I", "grew up", "in", "Kerala", "...", "fluent"]


def cell_box(name="RNN", color=T.NORMAL, w=1.1, h=0.8):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=3, fill_color=T.PANEL,
                         fill_opacity=1)
    return VGroup(r, label(name, size=22, color=color).move_to(r))


class Hook(MLReel):
    def construct(self):
        badge = series_badge(35).move_to(UP * 4.9)
        part = big_text("Part 4: Sequence models", T.PROGRESS, 36).move_to(UP * 4.1)
        sent = VGroup(*[label(w, size=30) for w in ["I grew up in", "Kerala,", "so I speak fluent", "Malayalam"]])
        sent.arrange(RIGHT, buff=0.15)
        if sent.width > 7.0:
            sent.scale_to_fit_width(7.0)
        sent.move_to(UP * 2.8)
        blank = Line(sent[3].get_corner(DL), sent[3].get_corner(DR), color=T.FG, stroke_width=3).shift(DOWN * 0.05)
        sent[3].set_color(T.SUCCESS)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Write(part), run_time=0.8)
            self.play(FadeIn(sent[:3]), Create(blank), run_time=0.6)
            self.until(0.8)
            self.play(FadeIn(sent[3]), FadeOut(blank), run_time=0.5)
        with self.voiceover("h2"):
            arc = CurvedArrow(sent[3].get_bottom() + DOWN * 0.1, sent[1].get_bottom() + DOWN * 0.1, angle=-PI / 3,
                              color=T.PROGRESS)
            self.play(Create(arc), sent[1].animate.set_color(T.PROGRESS), run_time=0.7)
            self.until(0.75)
            t = big_text("Recurrent Neural Networks", T.SUCCESS, 34).move_to(UP * 0.6)
            self.play(Write(t), run_time=0.7)
        self.clear()


class Cell(MLReel):
    def construct(self):
        h = heading("One RNN step")
        c = cell_box(w=1.6, h=1.1).move_to(UP * 2.8)
        x = tag("word xₜ", T.PROGRESS, 26).move_to(UP * 0.9)
        hin = tag("memory hₜ₋₁", T.MUTED, 24).move_to(UP * 2.8 + LEFT * 2.6)
        hout = tag("hₜ", T.SUCCESS, 26).move_to(UP * 2.8 + RIGHT * 2.6)
        a1 = Arrow(x.get_top(), c.get_bottom(), buff=0.08, color=T.PROGRESS, stroke_width=3)
        a2 = Arrow(hin.get_right(), c.get_left(), buff=0.08, color=T.MUTED, stroke_width=3)
        a3 = Arrow(c.get_right(), hout.get_left(), buff=0.08, color=T.SUCCESS, stroke_width=3)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(c), run_time=0.5)
            self.until(0.25)
            self.play(FadeIn(x), GrowArrow(a1), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(hin), GrowArrow(a2), run_time=0.5)
        f = Text("hₜ = tanh(Wₓ xₜ + Wₕ hₜ₋₁ + b)", font=T.FONT, font_size=32, color=T.FG).move_to(DOWN * 0.3)
        with self.voiceover("r2"):
            self.play(GrowArrow(a3), FadeIn(hout), run_time=0.5)
            self.until(0.4)
            self.play(Write(f), run_time=1.0)
        self.clear()


class Unroll(MLReel):
    def construct(self):
        h = heading("Unrolled over time")
        n = 5
        cells = VGroup(*[cell_box("RNN", T.NORMAL, 0.95, 0.7) for _ in range(n)]).arrange(RIGHT, buff=0.38).move_to(UP * 3.0)
        words = VGroup(*[label(w, size=20, color=T.PROGRESS).next_to(c, DOWN, buff=0.55) for w, c in
                         zip(["I", "grew up", "in", "Kerala", "fluent"], cells)])
        ups = VGroup(*[Arrow(w.get_top(), c.get_bottom(), buff=0.05, color=T.PROGRESS, stroke_width=2,
                             max_tip_length_to_length_ratio=0.25) for w, c in zip(words, cells)])
        hs = VGroup(*[Arrow(cells[i].get_right(), cells[i + 1].get_left(), buff=0.03, color=T.SUCCESS, stroke_width=3,
                            max_tip_length_to_length_ratio=0.3) for i in range(n - 1)])
        with self.voiceover("u1"):
            self.play(Write(h), run_time=0.4)
            for i in range(n):
                anims = [FadeIn(cells[i]), FadeIn(words[i]), GrowArrow(ups[i])]
                if i:
                    anims.append(GrowArrow(hs[i - 1]))
                self.play(*anims, run_time=0.35)
            same = tag("same weights at every step", T.NORMAL, 24).move_to(UP * 0.6)
            self.play(FadeIn(same), run_time=0.4)
        with self.voiceover("u2"):
            outs = VGroup(*[label(w, size=18, color=T.SUCCESS).next_to(c, UP, buff=0.2) for w, c in
                            zip(["grew", "up", "Kerala", "so", "Malayalam"], cells)])
            self.play(LaggedStart(*[FadeIn(o, shift=UP * 0.1) for o in outs], lag_ratio=0.2), run_time=1.0)
            ol = label("output every step", size=22, color=T.MUTED).move_to(DOWN * 0.3)
            self.play(FadeIn(ol), run_time=0.3)
            self.until(0.6)
            end = tag("or once at the end: 'positive review'", T.PROGRESS, 22).move_to(DOWN * 1.1)
            self.play(FadeIn(end), run_time=0.4)
        self.clear()


class Trouble(MLReel):
    def construct(self):
        h = heading("Two weak spots")
        n = 6
        cells = VGroup(*[cell_box("", T.NORMAL, 0.75, 0.6) for _ in range(n)]).arrange(RIGHT, buff=0.3).move_to(UP * 3.3)
        names = VGroup(*[label(w, size=18, color=T.PROGRESS).next_to(c, DOWN, buff=0.12) for w, c in
                         zip(["Kerala", "so", "I", "speak", "fluent", "Malayalam"], cells)])
        hs = VGroup(*[Arrow(cells[i].get_right(), cells[i + 1].get_left(), buff=0.02, color=T.SUCCESS, stroke_width=3,
                            max_tip_length_to_length_ratio=0.35) for i in range(n - 1)])
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(cells), FadeIn(names), FadeIn(hs), run_time=0.7)
            bptt = tag("backprop through time", T.NORMAL, 24).move_to(UP * 1.9)
            self.play(FadeIn(bptt), run_time=0.4)
        bars = VGroup(*[Rectangle(width=0.4, height=max(0.04, 1.4 * 0.5 ** (n - 1 - i)), stroke_width=0,
                                  fill_color=T.FAILURE, fill_opacity=0.85) for i in range(n)])
        for b, c in zip(bars, cells):
            b.move_to([c.get_x(), 0.0 + b.height / 2, 0])
        with self.voiceover("t2"):
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in reversed(bars)], lag_ratio=0.15), run_time=1.2)
            gl = label("gradient reaching each step", size=20, color=T.MUTED).move_to(DOWN * 0.3)
            self.play(FadeIn(gl), run_time=0.3)
            self.until(0.6)
            f = tag("1. forgets far-back words", T.FAILURE, 26).move_to(DOWN * 1.0)
            self.play(FadeIn(f), Indicate(names[0], color=T.FAILURE), run_time=0.6)
        with self.voiceover("t3"):
            s = tag("2. one step at a time: slow", T.PROGRESS, 26).move_to(DOWN * 1.7)
            self.play(FadeIn(s), run_time=0.4)
            for a in hs:
                self.play(ShowPassingFlash(a.copy().set_stroke(T.FG, width=6), time_width=1.0), run_time=0.25)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Reads one step at a time", T.NORMAL), ("Hidden state = memory", T.SUCCESS),
                          ("Same weights every step", T.PROGRESS), ("Forgets far back, slow", T.FAILURE)],
                   "o2", "Besides text, where would an RNN's\nstep-by-step memory help?",
                   "LSTM and GRU gates, animated", 36)
