"""AI/ML Playlist #45: Tokenization: BPE, WordPiece (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

COLS = [T.NORMAL, T.SUCCESS, T.PROGRESS, T.FAILURE, "#B07CFF"]


def pieces(parts, size=28, buff=0.06):
    return VGroup(*[mono_tag(p, COLS[i % len(COLS)], size) for i, p in enumerate(parts)]).arrange(RIGHT, buff=buff)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(45).move_to(UP * 4.9)
        part = big_text("Part 6: Large Language Models", T.PROGRESS, 34).move_to(UP * 4.1)
        word = Text("unbelievable", font="DejaVu Sans Mono", font_size=44, color=T.FG).move_to(UP * 2.9)
        toks = pieces(["un", "believ", "able"], 36).move_to(UP * 2.9)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Write(part), run_time=0.8)
            self.play(FadeIn(word), run_time=0.4)
            self.until(0.5)
            self.play(ReplacementTransform(word, toks), run_time=0.8)
        s = pieces(["str", "aw", "berry"], 32).move_to(UP * 1.3)
        with self.voiceover("h2"):
            self.play(FadeIn(s), run_time=0.5)
            q = label("how many r's?", size=28, color=T.FAILURE).next_to(s, DOWN, buff=0.3)
            self.play(FadeIn(q), run_time=0.4)
        self.clear()


class Why(MLReel):
    def construct(self):
        h = heading("Why sub-words?")
        rows = VGroup(
            VGroup(tag("words", T.FAILURE, 24), label("huge vocab, unknown new words", size=22)).arrange(RIGHT, buff=0.25),
            VGroup(tag("characters", T.FAILURE, 24), label("sequences far too long", size=22)).arrange(RIGHT, buff=0.25),
            VGroup(tag("sub-words", T.SUCCESS, 24), label("the sweet spot", size=22, color=T.SUCCESS)).arrange(RIGHT, buff=0.25))
        rows.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(UP * 3.1)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            for i, f in enumerate((0.05, 0.45, 0.75)):
                self.until(f)
                self.play(FadeIn(rows[i], shift=UP * 0.1), run_time=0.4)
        self.clear()


class BPE(MLReel):
    def construct(self):
        h = heading("Byte Pair Encoding")
        words = ["low", "lower", "lowest"]
        stages = [
            [list("low"), list("lower"), list("lowest")],
            [["lo", "w"], ["lo", "w", "e", "r"], ["lo", "w", "e", "s", "t"]],
            [["low"], ["low", "e", "r"], ["low", "e", "s", "t"]],
            [["low"], ["low", "er"], ["low", "e", "s", "t"]],
        ]

        def build(st):
            g = VGroup(*[pieces(p, 26, 0.05) for p in st]).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
            return g.move_to(UP * 2.7)
        cur = build(stages[0])
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(cur), run_time=0.8)
        merges = VGroup()
        with self.voiceover("b2"):
            m = tag("most common pair: l + o → lo", T.PROGRESS, 24).move_to(UP * 0.8)
            self.until(0.3)
            self.play(FadeIn(m), run_time=0.4)
            self.until(0.6)
            nxt = build(stages[1])
            self.play(Transform(cur, nxt), run_time=0.6)
            merges.add(m)
        with self.voiceover("b3"):
            for i, (st, txt) in enumerate(((stages[2], "lo + w → low"), (stages[3], "e + r → er"))):
                m2 = tag(txt, T.PROGRESS, 24).move_to(UP * 0.8 + DOWN * 0.55 * (i + 1))
                self.play(FadeIn(m2), Transform(cur, build(st)), run_time=0.7)
            self.until(0.65)
            v = tag("repeat until 50K–100K tokens", T.SUCCESS, 24).move_to(DOWN * 1.2)
            self.play(FadeIn(v), run_time=0.4)
        self.clear()


class WordPiece(MLReel):
    def construct(self):
        h = heading("WordPiece (BERT)")
        p = pieces(["play", "##ing"], 34).move_to(UP * 3.3)
        with self.voiceover("p1"):
            self.play(Write(h), run_time=0.4)
            l = tag("merge by likelihood gain", T.NORMAL, 24).move_to(UP * 2.0)
            self.play(FadeIn(l), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(p), run_time=0.5)
            hh = label("## = continues a word", size=24, color=T.MUTED).next_to(p, DOWN, buff=0.2)
            self.play(FadeIn(hh), run_time=0.3)
        self.clear()


class Lang(MLReel):
    def construct(self):
        h = heading("Not all languages are equal")
        en = VGroup(label("English sentence", size=24, color=T.MUTED), VGroup(*[Rectangle(width=0.35, height=0.35, stroke_width=0,
                    fill_color=T.SUCCESS, fill_opacity=0.8) for _ in range(6)]).arrange(RIGHT, buff=0.05)).arrange(DOWN, buff=0.12)
        hi = VGroup(label("same sentence in Hindi", size=24, color=T.MUTED), VGroup(*[Rectangle(width=0.35, height=0.35, stroke_width=0,
                    fill_color=T.FAILURE, fill_opacity=0.8) for _ in range(17)]).arrange(RIGHT, buff=0.05)).arrange(DOWN, buff=0.12)
        VGroup(en, hi).arrange(DOWN, buff=0.4).move_to(UP * 3.0)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(en), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(hi[0]), LaggedStart(*[FadeIn(r) for r in hi[1]], lag_ratio=0.05), run_time=1.0)
            self.until(0.7)
            c = VGroup(tag("higher cost", T.FAILURE, 24), tag("less fits in context", T.FAILURE, 24)).arrange(RIGHT, buff=0.2)
            c.move_to(UP * 0.9)
            self.play(FadeIn(c), run_time=0.4)
        self.clear()


CODE = """import tiktoken

enc = tiktoken.get_encoding("cl100k_base")
ids = enc.encode("Tokenization is unbelievable!")
print(ids)                               # token IDs
print([enc.decode([i]) for i in ids])    # the pieces
print(len(ids), "tokens")                # what APIs bill"""


class Code(MLReel):
    def construct(self):
        h = heading("With tiktoken")
        code = CodeBlock(CODE, size=20, title="tokens.py").move_to(UP * 3.0)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            for i, f in zip((2, 3, 5, 6), (0.15, 0.3, 0.5, 0.75)):
                self.until(f)
                self.play(code.focus(i, T.PROGRESS if i < 6 else T.SUCCESS), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("LLMs read tokens", T.NORMAL), ("BPE merges frequent pairs", T.PROGRESS),
                          ("WordPiece: BERT's cousin", T.SUCCESS), ("Tokens = cost + context", T.FAILURE)],
                   "o2", "Why would a token-based model struggle\nto reverse the letters of a word?",
                   "Embeddings: words as vectors", 46)
