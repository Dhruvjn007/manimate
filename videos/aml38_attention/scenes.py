"""AI/ML Playlist #38: Attention mechanism, the idea that changed everything (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

SRC = ["mujhe", "chai", "pasand", "hai"]
TGT = ["I", "like", "tea"]
W = [[0.85, 0.05, 0.05, 0.05], [0.05, 0.1, 0.75, 0.1], [0.05, 0.8, 0.1, 0.05]]


def src_states(y=3.6):
    cells = VGroup(*[RoundedRectangle(width=1.3, height=0.55, corner_radius=0.1, stroke_color=T.NORMAL, stroke_width=3,
                                      fill_color=T.PANEL, fill_opacity=1) for _ in SRC]).arrange(RIGHT, buff=0.2)
    cells.move_to(UP * y)
    words = VGroup(*[label(w, size=22, color=T.PROGRESS).move_to(c) for w, c in zip(SRC, cells)])
    return cells, words


class Hook(MLReel):
    def construct(self):
        badge = series_badge(38).move_to(UP * 4.9)
        src = VGroup(*[tag(w, T.PROGRESS, 26) for w in SRC]).arrange(RIGHT, buff=0.15).move_to(UP * 3.7)
        tgt = VGroup(*[tag(w, T.SUCCESS, 26) for w in TGT]).arrange(RIGHT, buff=0.3).move_to(UP * 1.9)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(src), run_time=0.5)
            for i, s in ((0, 0), (1, 2), (2, 1)):
                self.play(FadeIn(tgt[i]), run_time=0.3)
                look = Arrow(tgt[i].get_top(), src[s].get_bottom(), buff=0.08, color=T.PROGRESS, stroke_width=3)
                self.play(GrowArrow(look), Indicate(src[s], color=T.PROGRESS), run_time=0.5)
                self.play(FadeOut(look), run_time=0.2)
        with self.voiceover("h2"):
            t = big_text("Attention", T.SUCCESS, 52).move_to(UP * 0.3)
            self.until(0.4)
            self.play(Write(t), run_time=0.7)
        self.clear()


class Mechanism(MLReel):
    def construct(self):
        cells, words = src_states()
        el = label("all encoder states kept", size=22, color=T.NORMAL).next_to(cells, UP, buff=0.55)
        with self.voiceover("a1"):
            self.play(LaggedStart(*[FadeIn(VGroup(c, w)) for c, w in zip(cells, words)], lag_ratio=0.2), FadeIn(el),
                      run_time=1.0)
        dec = RoundedRectangle(width=1.6, height=0.6, corner_radius=0.1, stroke_color=T.SUCCESS, stroke_width=3,
                               fill_color=T.PANEL, fill_opacity=1).move_to(UP * 0.6)
        dl = label("writing: tea", size=22, color=T.SUCCESS).move_to(dec)
        lines = VGroup(*[Line(dec.get_top(), c.get_bottom(), color=T.MUTED, stroke_width=2) for c in cells])
        scores = VGroup(*[label(s, size=22, color=T.MUTED).next_to(c, UP, buff=0.1) for s, c in
                          zip(["0.3", "2.9", "1.1", "0.4"], cells)])
        with self.voiceover("a2"):
            self.play(FadeIn(dec), FadeIn(dl), run_time=0.4)
            self.until(0.4)
            self.play(Create(lines), run_time=0.6)
            self.play(FadeIn(scores), run_time=0.4)
            sl = label("scores", size=20, color=T.MUTED).next_to(scores, LEFT, buff=0.2)
            self.play(FadeIn(sl), run_time=0.2)
        wts = VGroup(*[label(f"{w:.2f}", size=24, color=T.SUCCESS if w > 0.5 else T.FG).next_to(c, UP, buff=0.1)
                       for w, c in zip(W[2], cells)])
        with self.voiceover("a3"):
            self.play(*[Transform(s, w) for s, w in zip(scores, wts)],
                      Transform(sl, label("weights", size=20, color=T.SUCCESS).next_to(wts, LEFT, buff=0.2)), run_time=0.7)
            self.play(*[l.animate.set_stroke(T.SUCCESS if w > 0.5 else T.MUTED, width=2 + 8 * w, opacity=0.3 + 0.7 * w)
                        for l, w in zip(lines, W[2])], run_time=0.6)
            self.until(0.7)
            self.play(Indicate(VGroup(cells[1], words[1]), color=T.SUCCESS), run_time=0.6)
        with self.voiceover("a4"):
            f = Text("context = Σ weight × state", font=T.FONT, font_size=32, color=T.FG).move_to(DOWN * 0.5)
            self.play(Write(f), run_time=0.9)
            self.until(0.55)
            t = tag("a fresh context for every word", T.SUCCESS, 26).move_to(DOWN * 1.4)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Map(MLReel):
    def construct(self):
        h = heading("Attention map")
        cs = 1.0
        g = VGroup()
        for r in range(3):
            for c in range(4):
                w = W[r][c]
                g.add(Square(cs, stroke_color=T.MUTED, stroke_width=1, fill_color=T.SUCCESS, fill_opacity=0.08 + 0.85 * w)
                      .move_to([c * cs, -r * cs, 0]))
        g.center().move_to(UP * 2.4 + RIGHT * 0.5)
        cols = VGroup(*[label(w, size=20, color=T.PROGRESS).next_to(g[c], UP, buff=0.12) for c, w in enumerate(SRC)])
        rows = VGroup(*[label(w, size=22, color=T.SUCCESS).next_to(g[r * 4], LEFT, buff=0.15) for r, w in enumerate(TGT)])
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(cols), FadeIn(rows), run_time=0.6)
            for r in range(3):
                self.play(LaggedStart(*[FadeIn(g[r * 4 + c]) for c in range(4)], lag_ratio=0.1), run_time=0.5)
            self.until(0.5)
            for r, c in ((0, 0), (1, 2), (2, 1)):
                self.play(Indicate(g[r * 4 + c], color=T.SUCCESS, scale_factor=1.1), run_time=0.35)
            o = tag("order changes, alignment still found", T.NORMAL, 24).move_to(UP * 0.3)
            self.play(FadeIn(o), run_time=0.4)
        self.clear()


class Wins(MLReel):
    def construct(self):
        h = heading("Why it mattered")
        w = VGroup(tag("long sentences: fine", T.SUCCESS, 26), tag("see what the model looks at", T.SUCCESS, 26))
        w.arrange(DOWN, buff=0.2).move_to(UP * 3.6)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(w[0]), run_time=0.6)
            self.until(0.45)
            self.play(FadeIn(w[1]), run_time=0.4)
        paper = VGroup(label("2017", size=26, color=T.MUTED),
                       Text("\"Attention Is All You Need\"", font=T.FONT, font_size=34, color=T.PROGRESS, slant=ITALIC))
        paper.arrange(DOWN, buff=0.15).move_to(UP * 1.7)
        with self.voiceover("w2"):
            self.play(FadeIn(paper), run_time=0.6)
            self.until(0.4)
            rnn = tag("RNN", T.MUTED, 26).move_to(UP * 0.4 + LEFT * 1.4)
            self.play(FadeIn(rnn), run_time=0.3)
            self.play(Create(Line(rnn.get_left(), rnn.get_right(), color=T.FAILURE, stroke_width=5)), run_time=0.3)
            tr = tag("Transformer →", T.SUCCESS, 30).move_to(UP * 0.4 + RIGHT * 1.3)
            self.until(0.75)
            self.play(FadeIn(tr, scale=0.9), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Keep every input state", T.NORMAL), ("Score + softmax → weights", T.PROGRESS),
                          ("Weighted sum = context", T.SUCCESS), ("Led to the Transformer", T.FAILURE)],
                   "o2", "Every output word looks at every\ninput word. What happens to the cost?",
                   "Part 5: Self-attention, Q, K, V", 39)
