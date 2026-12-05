"""AI/ML Playlist #42: Full Transformer architecture walkthrough (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

EX, DX = -1.75, 1.75
W = 3.0


def blk(text, color, y, x, h=0.5, size=20):
    r = RoundedRectangle(width=W, height=h, corner_radius=0.08, stroke_color=color, stroke_width=2.5, fill_color=color,
                         fill_opacity=0.18).move_to(RIGHT * x + UP * y)
    t = Text(text, font=T.FONT, font_size=size, color=T.FG)
    if t.width > W - 0.2:
        t.scale_to_fit_width(W - 0.2)
    return VGroup(r, t.move_to(r))


def tower(x, specs, frame_color):
    blocks = VGroup(*[blk(t, c, y, x) for t, c, y in specs])
    frame = SurroundingRectangle(blocks, color=frame_color, buff=0.15, corner_radius=0.15, stroke_width=2)
    nx = label("× 6", size=26, color=frame_color).next_to(frame, LEFT if x < 0 else RIGHT, buff=0.08)
    return blocks, frame, nx


ENC = [("Multi-head attention", T.NORMAL, 1.0), ("Add & Norm", T.MUTED, 1.65), ("Feed forward", T.PROGRESS, 2.3),
       ("Add & Norm", T.MUTED, 2.95)]
DEC = [("Masked attention", T.FAILURE, 0.4), ("Add & Norm", T.MUTED, 1.0), ("Cross-attention", T.SUCCESS, 1.6),
       ("Add & Norm", T.MUTED, 2.2), ("Feed forward", T.PROGRESS, 2.8), ("Add & Norm", T.MUTED, 3.4)]


class Hook(MLReel):
    def construct(self):
        badge = series_badge(42).move_to(UP * 4.9)
        eb, ef, en = tower(EX, ENC, T.NORMAL)
        db, df, dn = tower(DX, DEC, T.SUCCESS)
        g = VGroup(eb, ef, db, df).scale(0.8).move_to(UP * 2.4)
        uses = VGroup(*[tag(t, T.PROGRESS, 22) for t in ("ChatGPT", "Translate", "almost every AI model")]).arrange(RIGHT, buff=0.15)
        uses.move_to(DOWN * 0.6)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(g, lag_ratio=0.05), run_time=1.2)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(u) for u in uses], lag_ratio=0.3), run_time=0.9)
        self.clear()


class Inputs(MLReel):
    def construct(self):
        h = heading("Inputs")
        toks = VGroup(*[tag(t, T.FG, 26) for t in ("I", "like", "tea")]).arrange(RIGHT, buff=0.4).move_to(UP * 0.6)
        embs = VGroup(*[VGroup(*[Square(0.24, stroke_color=T.NORMAL, stroke_width=1.5, fill_color=T.NORMAL,
                                        fill_opacity=0.3 + 0.15 * ((i + j) % 4)) for j in range(4)]).arrange(DOWN, buff=0.02)
                        for i in range(3)])
        for e, t in zip(embs, toks):
            e.move_to(t.get_center() + UP * 1.7)
        plus = VGroup(*[label("+ pos", size=20, color=T.PROGRESS).next_to(e, RIGHT, buff=0.08) for e in embs])
        arr = VGroup(*[Arrow(t.get_top(), e.get_bottom(), buff=0.08, color=T.MUTED, stroke_width=2) for t, e in zip(toks, embs)])
        with self.voiceover("i1"):
            self.play(Write(h), FadeIn(toks), run_time=0.6)
            self.until(0.3)
            self.play(LaggedStart(*[GrowArrow(a) for a in arr], lag_ratio=0.2), FadeIn(embs), run_time=0.8)
            self.until(0.65)
            self.play(FadeIn(plus), run_time=0.4)
            up = Arrow(UP * 3.1, UP * 4.2, color=T.MUTED, stroke_width=3)
            self.play(GrowArrow(up), run_time=0.3)
        self.clear()


class Encoder(MLReel):
    def construct(self):
        eb, ef, en = tower(0, ENC, T.NORMAL)
        g = VGroup(eb, ef, en).move_to(UP * 2.6)
        tl = tag("Encoder", T.NORMAL, 28).next_to(ef, UP, buff=0.2)
        inp = Arrow(ef.get_bottom() + DOWN * 0.7, ef.get_bottom(), buff=0.0, color=T.MUTED, stroke_width=3)
        with self.voiceover("e1"):
            self.play(FadeIn(tl), Create(ef), GrowArrow(inp), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(eb[0]), run_time=0.5)
        skip = CurvedArrow(eb[0].get_left() + LEFT * 0.1 + DOWN * 0.3, eb[1].get_left() + LEFT * 0.1, angle=-PI / 2,
                           color=T.SUCCESS, stroke_width=3)
        with self.voiceover("e2"):
            self.play(FadeIn(eb[1]), run_time=0.4)
            self.play(Create(skip), run_time=0.6)
            sl = label("skip + layer norm", size=20, color=T.SUCCESS).move_to(DOWN * 0.4)
            self.play(FadeIn(sl), run_time=0.3)
        with self.voiceover("e3"):
            self.play(FadeIn(eb[2]), run_time=0.4)
            fl = label("MLP on each word", size=20, color=T.PROGRESS).move_to(DOWN * 1.0)
            self.play(FadeIn(fl), run_time=0.3)
            self.until(0.5)
            self.play(FadeIn(eb[3]), run_time=0.4)
            self.play(FadeIn(en, scale=1.3), run_time=0.4)
        self.clear()


class Decoder(MLReel):
    def construct(self):
        db, df, dn = tower(0, DEC, T.SUCCESS)
        g = VGroup(db, df, dn).move_to(UP * 2.3)
        tl = tag("Decoder", T.SUCCESS, 28).next_to(df, UP, buff=0.15)
        with self.voiceover("d1"):
            self.play(FadeIn(tl), Create(df), run_time=0.6)
        mask = VGroup(*[Square(0.22, stroke_color=T.MUTED, stroke_width=1, fill_color=T.FAILURE if c <= r else T.BG,
                               fill_opacity=0.6 if c <= r else 1) for r in range(4) for c in range(4)])
        mask.arrange_in_grid(4, 4, buff=0.02).next_to(df, LEFT, buff=0.25).align_to(db[0], DOWN)
        with self.voiceover("d2"):
            self.play(FadeIn(db[0]), run_time=0.4)
            self.play(FadeIn(mask), run_time=0.5)
            ml = label("no peeking\nahead", size=18, color=T.FAILURE).next_to(mask, UP, buff=0.1)
            self.play(FadeIn(ml), FadeIn(db[1]), run_time=0.4)
        enc = tag("encoder", T.NORMAL, 20).next_to(df, LEFT, buff=0.3).align_to(db[2], UP).shift(UP * 0.3)
        kv = Arrow(enc.get_right(), db[2].get_left(), buff=0.05, color=T.NORMAL, stroke_width=3)
        with self.voiceover("d3"):
            self.play(FadeIn(db[2]), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(enc), GrowArrow(kv), run_time=0.6)
            kvl = label("K, V", size=20, color=T.NORMAL).next_to(kv, DOWN, buff=0.05)
            ql = label("Q from decoder", size=20, color=T.SUCCESS).move_to(DOWN * 0.7)
            self.play(FadeIn(kvl), FadeIn(ql), run_time=0.4)
        with self.voiceover("d4"):
            self.play(FadeIn(db[3]), FadeIn(db[4]), FadeIn(db[5]), run_time=0.6)
            self.play(FadeIn(dn, scale=1.3), run_time=0.4)
        self.clear()


class Head(MLReel):
    def construct(self):
        h = heading("The output head")
        lin = blk("Linear", T.NORMAL, 3.5, 0)
        sm = blk("Softmax", T.PROGRESS, 2.8, 0)
        probs = VGroup()
        for w, p in (("chai", 0.71), ("tea", 0.12), ("coffee", 0.05), ("...", 0.02)):
            r = VGroup(label(w, size=22).set_width(min(1.0, 0.22 * len(w))),
                       Rectangle(width=3.5 * p + 0.05, height=0.3, stroke_width=0, fill_color=T.SUCCESS if p > 0.5 else T.MUTED,
                                 fill_opacity=0.85))
            r[1].move_to(LEFT * 0.8, aligned_edge=LEFT)
            r[0].next_to(r[1], LEFT, buff=0.2)
            probs.add(r)
        probs.arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to(UP * 1.2)
        with self.voiceover("o1"):
            self.play(Write(h), FadeIn(lin), run_time=0.5)
            self.play(FadeIn(sm), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(r) for r in probs], lag_ratio=0.15), run_time=0.8)
            self.until(0.6)
            loop = CurvedArrow(probs[0].get_right() + RIGHT * 0.3, lin.get_right() + RIGHT * 0.2, angle=PI / 2, color=T.SUCCESS)
            ll = label("feed back, repeat", size=22, color=T.SUCCESS).move_to(DOWN * 0.3)
            self.play(Create(loop), FadeIn(ll), run_time=0.7)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("r1", [("Embeddings + positions", T.NORMAL), ("Attention + feed-forward", T.PROGRESS),
                          ("Skip + layer norm everywhere", T.MUTED), ("Masked + cross-attention", T.SUCCESS)],
                   "r2", "Why must the decoder's self-attention\nbe masked while training?",
                   "BERT vs GPT vs T5", 43)
