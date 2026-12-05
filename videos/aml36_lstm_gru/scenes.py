"""AI/ML Playlist #36: LSTM and GRU gates animated (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

BELT_Y = 3.6


def gate(name, color, x, y=2.2):
    c = Circle(radius=0.42, stroke_color=color, stroke_width=4, fill_color=T.PANEL, fill_opacity=1).move_to(RIGHT * x + UP * y)
    return VGroup(c, label("σ", size=30, color=color).move_to(c), label(name, size=20, color=color).next_to(c, DOWN, buff=0.12))


def op(sym, x, y=BELT_Y, color=T.FG):
    c = Circle(radius=0.22, stroke_color=color, stroke_width=3, fill_color=T.BG, fill_opacity=1).move_to(RIGHT * x + UP * y)
    return VGroup(c, label(sym, size=24, color=color).move_to(c))


class Hook(MLReel):
    def construct(self):
        badge = series_badge(36).move_to(UP * 4.9)
        words = VGroup(*[label(w, size=26, color=T.FG) for w in "The movie that my cousin from Pune recommended was".split()])
        words.arrange(RIGHT, buff=0.12)
        if words.width > 7.0:
            words.scale_to_fit_width(7.0)
        words.move_to(UP * 3.6)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(words, lag_ratio=0.1), run_time=1.0)
            self.until(0.5)
            self.play(*[w.animate.set_opacity(0.15 + 0.1 * i) for i, w in enumerate(words[:6])], run_time=0.8)
            b = tag("early words: a blur", T.FAILURE, 26).move_to(UP * 2.4)
            self.play(FadeIn(b), run_time=0.3)
        with self.voiceover("h2"):
            t = VGroup(big_text("LSTM", T.SUCCESS, 56), label("long short-term memory · 1997", size=24, color=T.MUTED))
            t.arrange(DOWN, buff=0.15).move_to(UP * 0.8)
            self.play(Write(t[0]), FadeIn(t[1]), run_time=0.8)
        self.clear()


class Belt(MLReel):
    def construct(self):
        h = heading("The cell state")
        belt = Line(LEFT * 3.5 + UP * BELT_Y, RIGHT * 3.5 + UP * BELT_Y, color=T.PROGRESS, stroke_width=8)
        bl = label("cell state cₜ", size=24, color=T.PROGRESS).next_to(belt, UP, buff=0.12).align_to(belt, LEFT)
        items = VGroup(*[RoundedRectangle(width=0.5, height=0.3, corner_radius=0.06, stroke_width=0, fill_color=c,
                                          fill_opacity=0.9) for c in (T.NORMAL, T.SUCCESS, T.FAILURE)])
        items.arrange(RIGHT, buff=0.2).move_to(LEFT * 2.6 + UP * BELT_Y)
        with self.voiceover("c1"):
            self.play(Write(h), Create(belt), FadeIn(bl), run_time=0.7)
            self.play(FadeIn(items), run_time=0.3)
            self.play(items.animate.shift(RIGHT * 4.6), run_time=2.2, rate_func=linear)
        valve = VGroup(Circle(radius=0.5, stroke_color=T.NORMAL, stroke_width=4),
                       label("σ", size=32, color=T.NORMAL)).move_to(UP * 1.8)
        scale = VGroup(label("0 = block", size=24, color=T.FAILURE), label("1 = pass", size=24, color=T.SUCCESS))
        scale.arrange(RIGHT, buff=1.4).move_to(UP * 0.6)
        with self.voiceover("c2"):
            self.play(FadeIn(valve), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(scale), run_time=0.4)
            self.until(0.6)
            v = Text("gate ∈ [0, 1]", font=T.FONT, font_size=30, color=T.NORMAL).move_to(DOWN * 0.3)
            self.play(Write(v), run_time=0.6)
        self.clear()


class Gates(MLReel):
    def construct(self):
        belt = Line(LEFT * 3.5 + UP * BELT_Y, RIGHT * 3.5 + UP * BELT_Y, color=T.PROGRESS, stroke_width=8)
        bl = label("cell state", size=22, color=T.PROGRESS).next_to(belt, UP, buff=0.1).align_to(belt, LEFT)
        fx, ix, ox = -2.2, -0.2, 2.0
        fg, ig, og = gate("forget", T.FAILURE, fx), gate("input", T.SUCCESS, ix), gate("output", T.NORMAL, ox)
        mul = op("×", fx)
        add = op("+", ix)
        fl = Line(fg[0].get_top(), mul.get_bottom(), color=T.FAILURE, stroke_width=3)
        il = Line(ig[0].get_top(), add.get_bottom(), color=T.SUCCESS, stroke_width=3)
        ol = Line(belt.get_right() + LEFT * 0.6, og[0].get_top() + RIGHT * 0.0, color=T.NORMAL, stroke_width=3)
        hout = tag("hₜ", T.NORMAL, 24).next_to(og, DOWN, buff=0.25)
        inp = tag("xₜ, hₜ₋₁", T.MUTED, 22).move_to(DOWN * 0.3 + LEFT * 0.2)
        feeds = VGroup(*[Line(inp.get_top(), g[0].get_bottom(), color=T.MUTED, stroke_width=2) for g in (fg, ig, og)])
        self.add(belt, bl)
        with self.voiceover("g1"):
            self.play(FadeIn(inp), Create(feeds), FadeIn(fg), run_time=0.7)
            self.play(Create(fl), FadeIn(mul), run_time=0.4)
            item = RoundedRectangle(width=0.5, height=0.3, corner_radius=0.06, stroke_width=0, fill_color=T.MUTED,
                                    fill_opacity=0.9).move_to(LEFT * 3.2 + UP * BELT_Y)
            self.add(item)
            self.until(0.5)
            self.play(item.animate.move_to(mul), run_time=0.6)
            self.play(FadeOut(item, scale=0.3), run_time=0.4)
            ex = label("new subject → drop the old one", size=22, color=T.FAILURE).move_to(DOWN * 1.2)
            self.play(FadeIn(ex), run_time=0.3)
        with self.voiceover("g2"):
            self.play(FadeOut(ex), FadeIn(ig), Create(il), FadeIn(add), run_time=0.6)
            new = RoundedRectangle(width=0.5, height=0.3, corner_radius=0.06, stroke_width=0, fill_color=T.SUCCESS,
                                   fill_opacity=0.9).move_to(ig[0])
            self.play(new.animate.move_to(add), run_time=0.6)
            self.play(new.animate.shift(RIGHT * 1.5), run_time=0.5)
        with self.voiceover("g3"):
            self.play(FadeIn(og), Create(ol), run_time=0.6)
            self.play(FadeIn(hout, shift=DOWN * 0.1), run_time=0.4)
        with self.voiceover("g4"):
            f = Text("cₜ = f · cₜ₋₁ + i · new", font=T.FONT, font_size=32, color=T.PROGRESS).move_to(DOWN * 1.1)
            self.play(Write(f), run_time=0.9)
            self.until(0.5)
            self.play(ShowPassingFlash(belt.copy().set_stroke(T.FG, width=10), time_width=0.5), run_time=1.0)
            g = tag("gradients survive many steps", T.SUCCESS, 24).move_to(DOWN * 1.8)
            self.play(FadeIn(g), run_time=0.3)
        self.clear()


class GRU(MLReel):
    def construct(self):
        h = heading("GRU (2014)")
        lstm = VGroup(tag("LSTM", T.PROGRESS, 28), label("3 gates + cell state", size=24)).arrange(DOWN, buff=0.15)
        gru = VGroup(tag("GRU", T.SUCCESS, 28), label("2 gates: update, reset", size=24)).arrange(DOWN, buff=0.15)
        VGroup(lstm, gru).arrange(RIGHT, buff=0.9).move_to(UP * 3.3)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(lstm), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(gru), run_time=0.5)
            self.until(0.7)
            p = VGroup(tag("fewer weights", T.SUCCESS, 24), tag("often just as good", T.SUCCESS, 24)).arrange(RIGHT, buff=0.2)
            p.move_to(UP * 1.6)
            self.play(FadeIn(p), run_time=0.4)
        self.clear()


class Used(MLReel):
    def construct(self):
        h = heading("Where gates ruled")
        u = VGroup(*[tag(t, T.NORMAL, 26) for t in ("Google Translate (2016)", "speech recognition", "phone keyboards")])
        u.arrange(DOWN, buff=0.22).move_to(UP * 3.3)
        with self.voiceover("u1"):
            self.play(Write(h), LaggedStart(*[FadeIn(x, shift=UP * 0.1) for x in u], lag_ratio=0.3), run_time=1.2)
            self.until(0.6)
            t = tag("today: mostly transformers", T.PROGRESS, 26).move_to(UP * 1.2)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Cell state = memory belt", T.PROGRESS), ("Forget, input, output gates", T.NORMAL),
                          ("Add, don't overwrite", T.SUCCESS), ("GRU: lighter, 2 gates", T.FAILURE)],
                   "o2", "Why does adding to the cell state,\ninstead of overwriting, help gradients?",
                   "Seq2Seq and encoder–decoder", 37)
