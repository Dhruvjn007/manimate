"""AI/ML Playlist #39: Self-attention step by step: Q, K, V (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

SENT = ["the", "animal", "didn't", "cross", "the", "road", "because", "it", "was", "tired"]
SHORT = ["animal", "road", "it", "tired"]
WTS = [0.70, 0.08, 0.12, 0.10]


def vec(color, n=4, cell=0.22, opac=(0.8, 0.3, 0.6, 0.45)):
    return VGroup(*[Square(cell, stroke_color=color, stroke_width=1.5, fill_color=color, fill_opacity=o)
                    for o in opac[:n]]).arrange(DOWN, buff=0.02)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(39).move_to(UP * 4.9)
        part = big_text("Part 5: Transformers", T.PROGRESS, 38).move_to(UP * 4.1)
        words = VGroup(*[label(w, size=28) for w in SENT])
        line1 = VGroup(*words[:5]).arrange(RIGHT, buff=0.15)
        line2 = VGroup(*words[5:]).arrange(RIGHT, buff=0.15)
        sent = VGroup(line1, line2).arrange(DOWN, buff=0.25).move_to(UP * 2.6)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Write(part), run_time=0.8)
            self.play(FadeIn(sent, lag_ratio=0.05), run_time=0.9)
            self.until(0.8)
            self.play(words[7].animate.set_color(T.PROGRESS), Indicate(words[7], color=T.PROGRESS), run_time=0.6)
        with self.voiceover("h2"):
            arc = CurvedArrow(words[7].get_bottom() + DOWN * 0.05, words[1].get_bottom() + DOWN * 0.05,
                              angle=-PI / 2.5, color=T.SUCCESS)
            self.play(Create(arc), words[1].animate.set_color(T.SUCCESS), run_time=0.8)
            self.until(0.5)
            t = big_text("Self-attention", T.SUCCESS, 44).move_to(DOWN * 0.3)
            self.play(Write(t), run_time=0.6)
        self.clear()


class QKV(MLReel):
    def construct(self):
        h = heading("Query, Key, Value")
        x = VGroup(vec(T.MUTED), label("embedding\nof 'it'", size=20, color=T.MUTED)).arrange(DOWN, buff=0.12)
        x.move_to(UP * 2.8 + LEFT * 2.6)
        outs = VGroup()
        for name, col, mname in (("Q", T.PROGRESS, "W_Q"), ("K", T.NORMAL, "W_K"), ("V", T.SUCCESS, "W_V")):
            m = tag(mname, col, 20)
            v = vec(col, opac=(0.5, 0.9, 0.2, 0.7))
            outs.add(VGroup(m, v, label(name, size=28, color=col)).arrange(RIGHT, buff=0.3))
        outs.arrange(DOWN, buff=0.35).move_to(UP * 2.8 + RIGHT * 1.0)
        arrs = VGroup(*[Arrow(x[0].get_right(), o[0].get_left(), buff=0.1, color=T.MUTED, stroke_width=2) for o in outs])
        with self.voiceover("q1"):
            self.play(Write(h), FadeIn(x), run_time=0.6)
            self.until(0.4)
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(o)) for a, o in zip(arrs, outs)], lag_ratio=0.3),
                      run_time=1.2)
        yt = VGroup(VGroup(tag("Query", T.PROGRESS, 24), label("what you type", size=22)).arrange(RIGHT, buff=0.2),
                    VGroup(tag("Key", T.NORMAL, 24), label("video titles", size=22)).arrange(RIGHT, buff=0.2),
                    VGroup(tag("Value", T.SUCCESS, 24), label("the videos you get", size=22)).arrange(RIGHT, buff=0.2))
        yt.arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to(DOWN * 0.4)
        with self.voiceover("q2"):
            for i, f in enumerate((0.15, 0.45, 0.7)):
                self.until(f)
                self.play(FadeIn(yt[i], shift=UP * 0.1), run_time=0.4)
        self.clear()


class Scores(MLReel):
    def construct(self):
        q = VGroup(vec(T.PROGRESS), label("Q of 'it'", size=20, color=T.PROGRESS)).arrange(DOWN, buff=0.1)
        q.move_to(UP * 3.0 + LEFT * 2.8)
        keys = VGroup(*[VGroup(vec(T.NORMAL, opac=(0.3 + 0.1 * i, 0.7, 0.4, 0.6)), label(w, size=20, color=T.NORMAL))
                        .arrange(DOWN, buff=0.1) for i, w in enumerate(SHORT)]).arrange(RIGHT, buff=0.45)
        keys.move_to(UP * 3.0 + RIGHT * 0.9)
        with self.voiceover("s1"):
            self.play(FadeIn(q), FadeIn(keys), run_time=0.6)
            self.until(0.35)
            dots = VGroup(*[label(s, size=22, color=T.FG).next_to(k, DOWN, buff=0.15) for s, k in
                            zip(["4.1", "0.6", "1.3", "1.0"], keys)])
            lines = VGroup(*[Line(q.get_right(), k.get_left() + LEFT * 0.05, color=T.MUTED, stroke_width=1.5) for k in keys])
            self.play(Create(lines), run_time=0.5)
            self.play(FadeIn(dots), run_time=0.4)
            dl = label("Q · K", size=22, color=T.MUTED).next_to(dots, LEFT, buff=0.3)
            self.play(FadeIn(dl), run_time=0.2)
        bars = VGroup()
        for w, k in zip(WTS, keys):
            r = Rectangle(width=0.5, height=2.2 * w, stroke_width=0, fill_color=T.SUCCESS if w > 0.5 else T.MUTED,
                          fill_opacity=0.85)
            r.move_to([k.get_x(), -0.3 + r.height / 2, 0])
            bars.add(VGroup(r, label(f"{w:.2f}", size=20).next_to(r, UP, buff=0.05)))
        with self.voiceover("s2"):
            f = Text("÷ √d → softmax", font=T.FONT, font_size=24, color=T.PROGRESS).move_to(UP * 1.4 + LEFT * 2.6)
            self.play(Write(f), run_time=0.7)
            self.until(0.4)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), FadeOut(lines), run_time=0.9)
            self.play(Indicate(keys[0], color=T.SUCCESS), run_time=0.5)
        with self.voiceover("s3"):
            out = Text("new 'it' = 0.70·V(animal) + 0.08·V(road) + ...", font=T.FONT, font_size=24, color=T.SUCCESS)
            if out.width > 7.0:
                out.scale_to_fit_width(7.0)
            out.move_to(DOWN * 1.0)
            self.play(Write(out), run_time=1.0)
            self.until(0.6)
            c = tag("'it' now carries the meaning of 'animal'", T.SUCCESS, 22).move_to(DOWN * 1.65)
            self.play(FadeIn(c), run_time=0.4)
        self.clear()


class Matrix(MLReel):
    def construct(self):
        h = heading("All words at once")
        f = Text("Attention(Q, K, V) = softmax( QKᵀ / √d ) V", font=T.FONT, font_size=30, color=T.FG)
        if f.width > 7.1:
            f.scale_to_fit_width(7.1)
        f.move_to(UP * 3.7)
        grid = VGroup(*[Square(0.4, stroke_color=T.MUTED, stroke_width=1, fill_color=T.SUCCESS,
                               fill_opacity=0.1 + 0.8 * ((r * 7 + c * 3) % 10) / 10) for r in range(6) for c in range(6)])
        grid.arrange_in_grid(6, 6, buff=0.02).move_to(UP * 1.6)
        gl = label("every word × every word", size=22, color=T.MUTED).next_to(grid, DOWN, buff=0.15)
        with self.voiceover("m1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(Write(f), run_time=1.2)
            self.play(FadeIn(grid, lag_ratio=0.02), FadeIn(gl), run_time=0.8)
            self.until(0.7)
            p = VGroup(tag("parallel", T.SUCCESS, 24), tag("GPU-friendly", T.SUCCESS, 24), tag("no RNN", T.PROGRESS, 24))
            p.arrange(RIGHT, buff=0.2).move_to(DOWN * 0.8)
            self.play(FadeIn(p), run_time=0.4)
        self.clear()


CODE = """def self_attention(X, Wq, Wk, Wv):
    Q, K, V = X @ Wq, X @ Wk, X @ Wv
    scores = Q @ K.T / np.sqrt(K.shape[-1])
    weights = softmax(scores, axis=-1)
    return weights @ V"""


class Code(MLReel):
    def construct(self):
        h = heading("In NumPy")
        code = CodeBlock(CODE, size=22, title="attention.py").move_to(UP * 3.0)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            for i, f in zip((1, 2, 3, 4), (0.25, 0.45, 0.65, 0.8)):
                self.until(f)
                self.play(code.focus(i, T.SUCCESS if i == 4 else T.PROGRESS), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Query asks", T.PROGRESS), ("Key answers", T.NORMAL), ("Value carries content", T.SUCCESS),
                          ("softmax(QKᵀ/√d)V", T.FAILURE)],
                   "o2", "Why divide the scores by √d\nbefore the softmax?",
                   "Multi-head attention", 40)
