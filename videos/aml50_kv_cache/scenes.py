"""AI/ML Playlist #50: Context windows and the KV cache (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def tok_row(n, color=T.NORMAL, w=0.42, y=3.0, x0=-3.2):
    g = VGroup(*[RoundedRectangle(width=w, height=0.42, corner_radius=0.06, stroke_color=color, stroke_width=1.5,
                                  fill_color=color, fill_opacity=0.3) for _ in range(n)]).arrange(RIGHT, buff=0.06)
    g.move_to(UP * y).align_to(LEFT * -x0 * -1, LEFT)
    g.shift(RIGHT * (x0 - g.get_left()[0]))
    return g


class Hook(MLReel):
    def construct(self):
        badge = series_badge(50).move_to(UP * 4.9)
        book = VGroup(*[Rectangle(width=0.14, height=1.6, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.5 + 0.1 * (i % 4))
                        for i in range(30)]).arrange(RIGHT, buff=0.03).move_to(UP * 3.4)
        msg = tag("too long!", T.FAILURE, 30).move_to(UP * 1.9)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(book, lag_ratio=0.02), run_time=0.8)
            self.until(0.3)
            self.play(FadeIn(msg, scale=1.2), run_time=0.4)
            self.until(0.6)
            t = big_text("Context window", T.SUCCESS, 42).move_to(UP * 0.6)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Window(MLReel):
    def construct(self):
        h = heading("What's inside")
        parts = VGroup(tag("instructions", T.NORMAL, 22), tag("chat history", T.PROGRESS, 22), tag("documents", T.SUCCESS, 22),
                       tag("reply", T.FAILURE, 22)).arrange(RIGHT, buff=0.05)
        frame = SurroundingRectangle(parts, color=T.FG, buff=0.15, corner_radius=0.1)
        g = VGroup(frame, parts).move_to(UP * 3.6)
        if g.width > 7.1:
            g.scale_to_fit_width(7.1)
        sizes = VGroup()
        for name, n, col in (("early GPT", 2, T.MUTED), ("2023", 32, T.NORMAL), ("today", 200, T.SUCCESS), ("some", 1000, T.PROGRESS)):
            r = Rectangle(width=max(0.08, 5.0 * n / 1000), height=0.35, stroke_width=0, fill_color=col, fill_opacity=0.85)
            row = VGroup(label(name, size=20, color=col).set_width(min(1.2, 0.15 * len(name))), r,
                         label(f"{n}K" if n < 1000 else "1M+", size=20)).arrange(RIGHT, buff=0.15)
            sizes.add(row)
        sizes.arrange(DOWN, buff=0.18, aligned_edge=LEFT).move_to(UP * 1.6)
        with self.voiceover("w1"):
            self.play(Write(h), Create(frame), LaggedStart(*[FadeIn(p) for p in parts], lag_ratio=0.2), run_time=1.0)
            self.until(0.45)
            self.play(LaggedStart(*[FadeIn(r) for r in sizes], lag_ratio=0.25), run_time=1.2)
        grid_s = VGroup(*[Square(0.18, stroke_width=0.5, stroke_color=T.MUTED, fill_color=T.PROGRESS, fill_opacity=0.5)
                          for _ in range(16)]).arrange_in_grid(4, 4, buff=0.02)
        grid_b = VGroup(*[Square(0.18, stroke_width=0.5, stroke_color=T.MUTED, fill_color=T.FAILURE, fill_opacity=0.5)
                          for _ in range(64)]).arrange_in_grid(8, 8, buff=0.02)
        pair = VGroup(VGroup(grid_s, label("n tokens", size=20, color=T.MUTED)).arrange(DOWN, buff=0.1),
                      VGroup(grid_b, label("2n tokens → 4× work", size=20, color=T.FAILURE)).arrange(DOWN, buff=0.1))
        pair.arrange(RIGHT, buff=1.0, aligned_edge=DOWN).move_to(DOWN * 0.6)
        with self.voiceover("w2"):
            self.play(FadeOut(sizes), run_time=0.3)
            self.play(FadeIn(pair[0]), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(pair[1]), run_time=0.6)
        self.clear()


class Recompute(MLReel):
    def construct(self):
        h = heading("Without a cache")
        rows = VGroup()
        for i in range(4):
            r = VGroup(*[RoundedRectangle(width=0.5, height=0.4, corner_radius=0.06, stroke_color=T.FAILURE, stroke_width=1.5,
                                          fill_color=T.FAILURE, fill_opacity=0.3) for _ in range(i + 3)]).arrange(RIGHT, buff=0.06)
            rows.add(VGroup(label(f"token {i + 1}", size=20, color=T.MUTED), r).arrange(RIGHT, buff=0.3))
        rows.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(UP * 2.8)
        with self.voiceover("k1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            for r in rows:
                self.play(FadeIn(r, shift=DOWN * 0.1), run_time=0.45)
            w = tag("recompute K, V for everything, every time", T.FAILURE, 22).move_to(UP * 0.6)
            self.play(FadeIn(w), run_time=0.4)
        self.clear()


class Cache(MLReel):
    def construct(self):
        h = heading("The KV cache")
        cache = VGroup(*[VGroup(mono_tag("K", T.NORMAL, 18), mono_tag("V", T.SUCCESS, 18)).arrange(DOWN, buff=0.05)
                         for _ in range(5)]).arrange(RIGHT, buff=0.12).move_to(UP * 3.2 + LEFT * 0.8)
        frame = SurroundingRectangle(cache, color=T.PROGRESS, buff=0.15, corner_radius=0.1)
        cl = label("stored, never recomputed", size=22, color=T.PROGRESS).next_to(frame, UP, buff=0.1)
        with self.voiceover("k2"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(Create(frame), LaggedStart(*[FadeIn(c) for c in cache], lag_ratio=0.15), FadeIn(cl), run_time=1.0)
        new = VGroup(mono_tag("Q", T.PROGRESS, 18), mono_tag("K", T.NORMAL, 18), mono_tag("V", T.SUCCESS, 18)).arrange(DOWN, buff=0.05)
        new.move_to(UP * 1.2 + RIGHT * 2.6)
        nl = label("new token", size=20, color=T.FG).next_to(new, DOWN, buff=0.1)
        with self.voiceover("k3"):
            self.play(FadeIn(new), FadeIn(nl), run_time=0.5)
            kv = new[1:].copy()
            self.until(0.35)
            self.play(kv.animate.next_to(cache, RIGHT, buff=0.12), frame.animate.stretch_to_fit_width(frame.width + 0.6)
                      .shift(RIGHT * 0.3), run_time=0.7)
            look = Arrow(new[0].get_left(), cache.get_bottom() + DOWN * 0.2, buff=0.1, color=T.PROGRESS, stroke_width=3)
            self.play(GrowArrow(look), run_time=0.5)
            self.until(0.75)
            f = tag("much faster generation", T.SUCCESS, 26).move_to(DOWN * 0.3)
            self.play(FadeIn(f), run_time=0.4)
        self.clear()


class Memory(MLReel):
    def construct(self):
        h = heading("The price: memory")
        w = Rectangle(width=2.4, height=1.6, stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.7)
        kv = Rectangle(width=2.4, height=0.3, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.8)
        stack = VGroup(w, kv).arrange(UP, buff=0)
        stack.move_to(UP * 1.3)
        wl = label("model weights", size=22).move_to(w)
        kl = label("KV cache", size=22, color=T.PROGRESS).next_to(kv, RIGHT, buff=0.2)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(stack), FadeIn(wl), FadeIn(kl), run_time=0.6)
            self.until(0.15)
            self.play(kv.animate.stretch_to_fit_height(2.2).align_to(w, DOWN).shift(UP * 1.6),
                      kl.animate.shift(UP * 0.95), run_time=1.5)
            g = label("grows with tokens × layers × users", size=22, color=T.MUTED).move_to(UP * 0.0)
            self.play(FadeIn(g), run_time=0.3)
            self.until(0.75)
            gq = tag("fix: grouped-query attention", T.SUCCESS, 24).move_to(DOWN * 0.8)
            self.play(FadeIn(gq), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Context window = max tokens", T.NORMAL), ("Attention cost ~ length²", T.FAILURE),
                          ("KV cache: store K and V", T.PROGRESS), ("Speed for memory", T.SUCCESS)],
                   "o2", "Why does the first token of a long reply\ntake longer than the ones after it?",
                   "Instruction tuning and SFT", 51)
