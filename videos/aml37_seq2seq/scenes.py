"""AI/ML Playlist #37: Seq2Seq and encoder-decoder (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, plot_axes, series_badge

T.apply(vertical=True)

SRC = ["mujhe", "chai", "pasand", "hai"]
TGT = ["I", "like", "tea", "<end>"]
ENC_Y, DEC_Y = 3.3, 0.6


def cell(color, w=0.9, h=0.6):
    return RoundedRectangle(width=w, height=h, corner_radius=0.1, stroke_color=color, stroke_width=3, fill_color=T.PANEL,
                            fill_opacity=1)


def enc_row():
    cells = VGroup(*[cell(T.NORMAL) for _ in SRC]).arrange(RIGHT, buff=0.35).move_to(UP * ENC_Y + LEFT * 0.9)
    words = VGroup(*[label(w, size=20, color=T.PROGRESS).next_to(c, DOWN, buff=0.35) for w, c in zip(SRC, cells)])
    ups = VGroup(*[Arrow(w.get_top(), c.get_bottom(), buff=0.04, color=T.PROGRESS, stroke_width=2,
                         max_tip_length_to_length_ratio=0.3) for w, c in zip(words, cells)])
    hs = VGroup(*[Arrow(cells[i].get_right(), cells[i + 1].get_left(), buff=0.02, color=T.NORMAL, stroke_width=3,
                        max_tip_length_to_length_ratio=0.3) for i in range(len(SRC) - 1)])
    return cells, words, ups, hs


def ctx_vec():
    v = VGroup(*[Square(0.26, stroke_color=T.SUCCESS, stroke_width=2, fill_color=T.SUCCESS, fill_opacity=o)
                 for o in (0.8, 0.3, 0.6, 0.2, 0.9)]).arrange(DOWN, buff=0.02)
    return v


class Hook(MLReel):
    def construct(self):
        badge = series_badge(37).move_to(UP * 4.9)
        src = VGroup(*[tag(w, T.PROGRESS, 28) for w in SRC]).arrange(RIGHT, buff=0.15).move_to(UP * 3.7)
        tgt = VGroup(*[tag(w, T.SUCCESS, 28) for w in TGT[:3]]).arrange(RIGHT, buff=0.15).move_to(UP * 2.3)
        ar = Arrow(src.get_bottom(), tgt.get_top(), buff=0.1, color=T.MUTED)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(src), run_time=0.6)
            self.until(0.3)
            self.play(GrowArrow(ar), FadeIn(tgt), run_time=0.6)
            self.until(0.6)
            n = VGroup(label("4 words in", size=24, color=T.PROGRESS), label("3 words out", size=24, color=T.SUCCESS))
            n.arrange(RIGHT, buff=1.0).move_to(UP * 1.4)
            self.play(FadeIn(n), run_time=0.4)
        with self.voiceover("h2"):
            t = big_text("Seq2Seq", T.SUCCESS, 50).move_to(UP * 0.1)
            self.until(0.6)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Encoder(MLReel):
    def construct(self):
        cells, words, ups, hs = enc_row()
        el = tag("encoder", T.NORMAL, 24).next_to(cells, UP, buff=0.3)
        with self.voiceover("e1"):
            self.play(FadeIn(el), run_time=0.3)
            for i in range(len(SRC)):
                anims = [FadeIn(cells[i]), FadeIn(words[i]), GrowArrow(ups[i])]
                if i:
                    anims.append(GrowArrow(hs[i - 1]))
                self.play(*anims, run_time=0.45)
        ctx = ctx_vec().next_to(cells[-1], RIGHT, buff=0.6)
        ca = Arrow(cells[-1].get_right(), ctx.get_left(), buff=0.05, color=T.SUCCESS, stroke_width=3)
        cl = label("context\nvector", size=20, color=T.SUCCESS).next_to(ctx, DOWN, buff=0.12)
        with self.voiceover("e2"):
            self.play(GrowArrow(ca), FadeIn(ctx), FadeIn(cl), run_time=0.7)
            self.play(Indicate(ctx, color=T.SUCCESS), run_time=0.6)
        self.wait(0.2)


class Decoder(MLReel):
    def construct(self):
        cells, words, ups, hs = enc_row()
        ctx = ctx_vec().next_to(cells[-1], RIGHT, buff=0.6)
        ca = Arrow(cells[-1].get_right(), ctx.get_left(), buff=0.05, color=T.SUCCESS, stroke_width=3)
        self.add(cells, words, ups, hs, ctx, ca)
        dcells = VGroup(*[cell(T.SUCCESS) for _ in TGT]).arrange(RIGHT, buff=0.35).move_to(UP * DEC_Y + LEFT * 0.4)
        down = Arrow(ctx.get_bottom(), dcells[0].get_top() + RIGHT * 0.1, buff=0.1, color=T.SUCCESS, stroke_width=3)
        dl = tag("decoder", T.SUCCESS, 24).next_to(dcells, DOWN, buff=1.0)
        outs = VGroup(*[label(w, size=22, color=T.SUCCESS).next_to(c, DOWN, buff=0.3) for w, c in zip(TGT, dcells)])
        dh = VGroup(*[Arrow(dcells[i].get_right(), dcells[i + 1].get_left(), buff=0.02, color=T.SUCCESS, stroke_width=3,
                            max_tip_length_to_length_ratio=0.3) for i in range(len(TGT) - 1)])
        with self.voiceover("d1"):
            self.play(Create(down), FadeIn(dcells[0]), FadeIn(dl), run_time=0.8)
        with self.voiceover("d2"):
            for i in range(len(TGT)):
                self.play(FadeIn(outs[i], shift=DOWN * 0.1), run_time=0.35)
                if i < len(TGT) - 1:
                    fb = CurvedArrow(outs[i].get_right() + RIGHT * 0.05, dcells[i + 1].get_bottom() + LEFT * 0.2,
                                     angle=PI / 3, color=T.MUTED, stroke_width=2)
                    self.play(Create(fb), GrowArrow(dh[i]), FadeIn(dcells[i + 1]), run_time=0.45)
            self.play(Indicate(outs[-1], color=T.FAILURE), run_time=0.5)
        self.clear()


class Training(MLReel):
    def construct(self):
        h = heading("Teacher forcing")
        rows = VGroup()
        for name, ins, col in (("its own guesses", ["<start>", "I", "love", "chai"], T.FAILURE),
                               ("correct words", ["<start>", "I", "like", "tea"], T.SUCCESS)):
            r = VGroup(label(name, size=24, color=col), VGroup(*[tag(w, col, 22) for w in ins]).arrange(RIGHT, buff=0.1))
            rows.add(r.arrange(DOWN, buff=0.15))
        rows.arrange(DOWN, buff=0.5).move_to(UP * 2.9)
        x = Cross(rows[0][1], stroke_color=T.FAILURE, stroke_width=4) if False else None
        with self.voiceover("t1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(rows[1]), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(rows[0]), run_time=0.5)
            sn = label("mistakes snowball", size=22, color=T.FAILURE).next_to(rows[0], DOWN, buff=0.12)
            self.play(FadeIn(sn), run_time=0.3)
        del x
        self.clear()


class Bottleneck(MLReel):
    def construct(self):
        h = heading("The bottleneck")
        many = VGroup(*[Rectangle(width=0.18, height=0.5, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.8)
                        for _ in range(24)]).arrange(RIGHT, buff=0.05).move_to(UP * 3.8)
        ml = label("50-word sentence", size=22, color=T.PROGRESS).next_to(many, UP, buff=0.1)
        funnel = Polygon(LEFT * 2.6 + UP * 3.4, RIGHT * 2.6 + UP * 3.4, RIGHT * 0.2 + UP * 2.3, LEFT * 0.2 + UP * 2.3,
                         stroke_color=T.MUTED, stroke_width=2, fill_color=T.MUTED, fill_opacity=0.15)
        ctx = ctx_vec().scale(0.8).move_to(UP * 1.8)
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(many), FadeIn(ml), run_time=0.6)
            self.play(FadeIn(funnel), run_time=0.4)
            self.until(0.4)
            self.play(ReplacementTransform(many.copy(), ctx), run_time=1.0)
            fx = label("one fixed-size vector", size=22, color=T.SUCCESS).next_to(ctx, RIGHT, buff=0.3)
            self.play(FadeIn(fx), run_time=0.3)
        ax = plot_axes(x_range=(0, 60, 20), y_range=(0, 10, 5), width=5.0, height=2.2, x_label="sentence length",
                       y_label="quality").move_to(DOWN * 0.3)
        c = ax.plot(lambda x: 8 if x < 18 else max(1.0, 8 - 0.18 * (x - 18)), x_range=[2, 58], color=T.FAILURE, stroke_width=4)
        with self.voiceover("b2"):
            self.play(Create(ax), Create(c), run_time=1.0)
            self.until(0.6)
            fx2 = tag("fix: attention →", T.SUCCESS, 24).move_to(DOWN * 1.75 + RIGHT * 1.6)
            self.play(FadeIn(fx2), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Encoder reads the input", T.NORMAL), ("Context vector = meaning", T.SUCCESS),
                          ("Decoder writes word by word", T.PROGRESS), ("One vector = bottleneck", T.FAILURE)],
                   "o2", "In a summariser, what goes into the\nencoder and out of the decoder?",
                   "Attention, the idea that changed everything", 38)
