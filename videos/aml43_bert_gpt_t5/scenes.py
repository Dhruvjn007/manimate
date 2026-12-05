"""AI/ML Playlist #43: Encoder-only (BERT) vs decoder-only (GPT) vs encoder-decoder (T5) (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Table, big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def tower(name, color, h=2.0, w=1.6):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.15, stroke_color=color, stroke_width=3, fill_color=color,
                         fill_opacity=0.18)
    return VGroup(r, label(name, size=22, color=color).move_to(r))


def words_row(ws, y, color=T.FG, size=26):
    return VGroup(*[label(w, size=size, color=color) for w in ws]).arrange(RIGHT, buff=0.45).move_to(UP * y)


def vis_arcs(row, both=True, color=T.NORMAL):
    arcs = VGroup()
    n = len(row)
    tgt = n - 2
    for i in range(n):
        if i == tgt or (not both and i > tgt):
            continue
        arcs.add(CurvedArrow(row[i].get_top() + UP * 0.05, row[tgt].get_top() + UP * 0.05,
                             angle=-PI / 3 if i < tgt else PI / 3, color=color, stroke_width=2, tip_length=0.12))
    return arcs


class Hook(MLReel):
    def construct(self):
        badge = series_badge(43).move_to(UP * 4.9)
        enc, dec = tower("encoder", T.NORMAL), tower("decoder", T.SUCCESS)
        both = VGroup(enc, dec).arrange(RIGHT, buff=0.6).move_to(UP * 3.0)
        kids = VGroup(tag("BERT", T.NORMAL, 28), tag("GPT", T.SUCCESS, 28), tag("T5", T.PROGRESS, 28)).arrange(RIGHT, buff=0.6)
        kids.move_to(UP * 0.6)
        lines = VGroup(Line(enc.get_bottom(), kids[0].get_top(), color=T.NORMAL, stroke_width=2),
                       Line(dec.get_bottom(), kids[1].get_top(), color=T.SUCCESS, stroke_width=2),
                       Line(enc.get_bottom(), kids[2].get_top(), color=T.PROGRESS, stroke_width=2),
                       Line(dec.get_bottom(), kids[2].get_top(), color=T.PROGRESS, stroke_width=2))
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(both), run_time=0.7)
            self.until(0.45)
            self.play(Create(lines), LaggedStart(*[FadeIn(k) for k in kids], lag_ratio=0.3), run_time=1.2)
        self.clear()


class BERT(MLReel):
    def construct(self):
        t = VGroup(tag("Encoder-only", T.NORMAL, 26), big_text("BERT", T.NORMAL, 50)).arrange(DOWN, buff=0.15).move_to(UP * 4.1)
        row = words_row(["the", "cat", "sat", "on", "the", "mat"], 2.2)
        arcs = vis_arcs(row, True)
        with self.voiceover("b1"):
            self.play(FadeIn(t), FadeIn(row), run_time=0.6)
            self.until(0.4)
            self.play(Create(arcs), run_time=0.9)
            bd = label("sees both directions", size=24, color=T.NORMAL).next_to(row, DOWN, buff=0.25)
            self.play(FadeIn(bd), run_time=0.3)
        with self.voiceover("b2"):
            m = tag("[MASK]", T.PROGRESS, 22).move_to(row[5]).shift(RIGHT * 0.25)
            self.play(FadeOut(arcs), Transform(row[5], m), run_time=0.5)
            g = label("guess: mat", size=26, color=T.SUCCESS).move_to(UP * 0.8)
            self.play(FadeIn(g), run_time=0.4)
            self.until(0.5)
            uses = VGroup(*[tag(u, T.NORMAL, 22) for u in ("search ranking", "classifying", "finding answers")])
            uses.arrange(RIGHT, buff=0.15).move_to(DOWN * 0.2)
            self.play(FadeIn(uses), run_time=0.5)
            self.until(0.85)
            nw = tag("doesn't write", T.FAILURE, 24).move_to(DOWN * 1.1)
            self.play(FadeIn(nw), run_time=0.3)
        self.clear()


class GPT(MLReel):
    def construct(self):
        t = VGroup(tag("Decoder-only", T.SUCCESS, 26), big_text("GPT · LLaMA · Claude", T.SUCCESS, 40)).arrange(DOWN, buff=0.15)
        t.move_to(UP * 4.1)
        row = words_row(["the", "cat", "sat", "on", "the", "?"], 2.2)
        arcs = vis_arcs(row, False, T.SUCCESS)
        with self.voiceover("g1"):
            self.play(FadeIn(t), FadeIn(row), run_time=0.6)
            self.until(0.4)
            self.play(Create(arcs), run_time=0.9)
            pd = label("sees only the past", size=24, color=T.SUCCESS).next_to(row, DOWN, buff=0.25)
            self.play(FadeIn(pd), run_time=0.3)
        with self.voiceover("g2"):
            nt = tag("predict the next word", T.PROGRESS, 28).move_to(UP * 0.8)
            self.play(FadeIn(nt), run_time=0.4)
            self.play(Transform(row[5], label("mat", size=26, color=T.PROGRESS).move_to(row[5])), run_time=0.4)
            self.until(0.45)
            uses = VGroup(*[tag(u, T.SUCCESS, 22) for u in ("write", "chat", "code", "reason")]).arrange(RIGHT, buff=0.15)
            uses.move_to(DOWN * 0.2)
            self.play(FadeIn(uses), run_time=0.5)
            self.until(0.75)
            most = tag("almost every modern chatbot", T.NORMAL, 24).move_to(DOWN * 1.1)
            self.play(FadeIn(most), run_time=0.3)
        self.clear()


class T5(MLReel):
    def construct(self):
        t = VGroup(tag("Encoder–decoder", T.PROGRESS, 26), big_text("T5", T.PROGRESS, 50)).arrange(DOWN, buff=0.15).move_to(UP * 4.1)
        enc, dec = tower("encoder", T.NORMAL, 1.4, 1.8), tower("decoder", T.SUCCESS, 1.4, 1.8)
        pair = VGroup(enc, dec).arrange(RIGHT, buff=0.9).move_to(UP * 2.1)
        ca = Arrow(enc.get_right(), dec.get_left(), buff=0.08, color=T.PROGRESS, stroke_width=3)
        cal = label("cross-attention", size=20, color=T.PROGRESS).next_to(ca, UP, buff=0.05)
        with self.voiceover("t1"):
            self.play(FadeIn(t), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(enc), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(dec), GrowArrow(ca), FadeIn(cal), run_time=0.6)
        ex = VGroup(*[tag(s, T.PROGRESS, 22) for s in ("translate English to German: ...", "summarize: ...",
                                                       "sst2 sentence: is this positive?")]).arrange(DOWN, buff=0.15)
        ex.move_to(DOWN * 0.1)
        with self.voiceover("t2"):
            self.play(LaggedStart(*[FadeIn(e, shift=UP * 0.1) for e in ex], lag_ratio=0.3), run_time=1.2)
        self.clear()


class Compare(MLReel):
    def construct(self):
        h = heading("One line each")
        tb = Table(["family", "does best"], [["BERT", "understands"], ["GPT", "generates"], ["T5", "transforms"]],
                   col_w=[2.6, 3.4], row_h=0.9, size=32).move_to(UP * 2.8)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(tb.rows[0]), run_time=0.5)
            for i, f in enumerate((0.1, 0.4, 0.7)):
                self.until(f)
                self.play(FadeIn(tb.rows[i + 1], shift=UP * 0.1), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("BERT: both ways, understands", T.NORMAL), ("GPT: past only, generates", T.SUCCESS),
                          ("T5: input → output text", T.PROGRESS)],
                   "o2", "Ranking search results for a query:\nwhich family would you pick, and why?",
                   "Build a mini Transformer in PyTorch", 44)
