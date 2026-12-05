"""System Design Playlist #34 (finale): Design a ChatGPT-like system (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, Cache, LLM, Step, send, label, heading, bubble
from common.reel import Reel, Meter, varrow, big_text, tag

T.apply(vertical=True)


def gpu(name="GPU", color=T.SUCCESS, w=1.3):
    b = RoundedRectangle(width=w, height=0.75, corner_radius=0.08, stroke_color=color, stroke_width=T.STROKE,
                         fill_color=T.PANEL, fill_opacity=1)
    pins = VGroup(*[Line(UP * 0.0, DOWN * 0.12, stroke_color=color, stroke_width=2) for _ in range(5)])
    pins.arrange(RIGHT, buff=0.16).next_to(b, DOWN, buff=0)
    g = VGroup(b, pins, label(name, size=22, color=color).move_to(b))
    g.body = b
    return g


class Hook(Reel):
    def construct(self):
        q = bubble("Explain black holes simply", T.NORMAL, size=26).move_to(UP * 4.0)
        words = "A black hole is a place where gravity is so strong".split()
        ans = VGroup(*[label(w, size=28, color=T.SUCCESS) for w in words])
        ans.arrange_in_grid(rows=2, buff=(0.15, 0.2)).move_to(UP * 2.4)
        with self.voiceover("h1"):
            self.play(FadeIn(q), run_time=0.5)
            self.until(0.15)
            for w in ans:
                self.play(FadeIn(w), run_time=0.12)
            self.until(0.55)
            cost = tag("One of the costliest systems ever built", T.PROGRESS, 24).move_to(UP * 0.6)
            self.play(FadeIn(cost), run_time=0.5)
            self.until(0.85)
            d = big_text("Let's design it", T.SUCCESS, 36).move_to(DOWN * 0.5)
            self.play(Write(d), run_time=0.5)
        self.clear()


class Reqs(Reel):
    def construct(self):
        h = heading("Requirements")
        reqs = VGroup(*[tag(t, c, 26) for t, c in (("Crores of users", T.NORMAL), ("Stream word by word", T.SUCCESS),
                                                  ("Remember the conversation", T.NORMAL),
                                                  ("Never waste a GPU", T.FAILURE))])
        reqs.arrange(DOWN, buff=0.25).move_to(UP * 2.6)
        with self.voiceover("q1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.1, 0.3, 0.5, 0.75)):
                self.until(frac)
                self.play(FadeIn(reqs[i], shift=UP * 0.2), run_time=0.4)
        self.clear()


class Front(Reel):
    def construct(self):
        user = Client("You").scale(0.8).move_to(UP * 4.3)
        user.label_side(RIGHT)
        gw = Step("API gateway", width=3.0, height=0.8, size=26, color=T.PROGRESS).move_to(UP * 3.0)
        checks = VGroup(*[tag(t, T.PROGRESS, 20) for t in ("login", "plan", "rate limit")]).arrange(RIGHT, buff=0.15)
        checks.next_to(gw, DOWN, buff=0.15)
        router = Step("Router", width=2.2, height=0.75, size=26).move_to(UP * 1.3)
        clusters = VGroup(*[VGroup(*[gpu(None if False else "GPU", T.SUCCESS if k != 0 else T.FAILURE, 0.9)
                                     for _ in range(2)]).arrange(RIGHT, buff=0.1) for k in range(3)])
        clusters.arrange(RIGHT, buff=0.35).move_to(DOWN * 0.4)
        busy = label("busy", size=20, color=T.FAILURE).next_to(clusters[0], DOWN, buff=0.15)
        free = label("free", size=20, color=T.SUCCESS).next_to(clusters[1], DOWN, buff=0.15)
        a1 = varrow(user, gw)
        a2 = varrow(gw, router, start=checks.get_bottom(), end=router.get_top())
        a3 = varrow(router, clusters[1], start=router.get_bottom(), end=clusters[1].get_top())
        with self.voiceover("f1"):
            self.play(FadeIn(user), FadeIn(gw), GrowArrow(a1), run_time=0.6)
            self.play(send(a1, T.NORMAL, run_time=0.5))
            self.play(LaggedStart(*[FadeIn(c) for c in checks], lag_ratio=0.3), run_time=0.7)
            self.until(0.55)  # "a router"
            self.play(GrowArrow(a2), FadeIn(router), FadeIn(clusters), FadeIn(busy), FadeIn(free), run_time=0.7)
            self.play(GrowArrow(a3), run_time=0.3)
            self.play(send(a3, T.SUCCESS, run_time=0.6))
        self.clear()


class Model(Reel):
    def construct(self):
        h = heading("Inside the GPU cluster")
        gpus = VGroup(*[gpu(f"GPU {i + 1}") for i in range(4)]).arrange(RIGHT, buff=0.25).move_to(UP * 3.6)
        brain = LLM(None).scale(1.0).move_to(UP * 3.6)
        split = label("model weights split across GPUs", size=22, color=T.SUCCESS).next_to(gpus, DOWN, buff=0.25)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(brain), run_time=0.6)
            self.until(0.3)  # "too big for one GPU"
            self.play(ReplacementTransform(brain, gpus), run_time=0.9)
            self.play(FadeIn(split), run_time=0.4)
            links = VGroup(*[Line(gpus[i].body.get_right(), gpus[i + 1].body.get_left(), color=T.SUCCESS,
                                  stroke_width=3) for i in range(3)])
            self.play(Create(links), run_time=0.5)

        toks = "The cat sat on the".split()
        row = VGroup(*[tag(t, T.NORMAL, 24) for t in toks]).arrange(RIGHT, buff=0.12).move_to(UP * 1.5)
        with self.voiceover("t1"):
            self.play(FadeIn(row[0]), run_time=0.3)
            for k in range(1, len(row)):
                arcs = VGroup(*[CurvedArrow(row[j].get_top(), row[k].get_top(), angle=-0.8, color=T.MUTED,
                                            stroke_width=1.5, tip_length=0.12) for j in range(k)])
                self.play(FadeIn(row[k], shift=RIGHT * 0.1), FadeIn(arcs), run_time=0.45)
                self.play(FadeOut(arcs), run_time=0.15)
        kv = Cache("KV cache").scale(1.1).move_to(DOWN * 0.3 + LEFT * 1.4)
        kv.label_side(RIGHT)
        with self.voiceover("k1"):
            self.play(FadeIn(kv), run_time=0.5)
            self.until(0.35)
            self.play(row.animate.set_opacity(0.5), *[t.animate.scale(0.9) for t in row], run_time=0.4)
            self.play(LaggedStart(*[t.animate.move_to(kv.body.get_center()).scale(0.3).set_opacity(0) for t in row[:-1]],
                                  lag_ratio=0.1), kv.flash(True), run_time=1.0)
            mem = label("memory of the chat, on the GPU", size=22, color=T.SUCCESS).move_to(DOWN * 1.3)
            self.play(FadeIn(mem), run_time=0.4)
        self.clear()


class Batch(Reel):
    def construct(self):
        h = heading("Continuous batching")
        g = gpu("GPU", T.SUCCESS, 2.0).move_to(UP * 3.7)
        slots = VGroup(*[Rectangle(width=6.0, height=0.42, stroke_color=T.MUTED, stroke_width=1.5) for _ in range(4)])
        slots.arrange(DOWN, buff=0.12).move_to(UP * 1.9)
        names = ["A", "B", "C", "D"]
        lens = [5, 2, 4, 3]
        bars = VGroup()
        for i, (n, L) in enumerate(zip(names, lens)):
            bars.add(VGroup(*[Square(0.34, stroke_width=0, fill_color=[T.NORMAL, T.PROGRESS, T.SUCCESS, T.FAILURE][i],
                                     fill_opacity=0.7) for _ in range(L)]).arrange(RIGHT, buff=0.04))
            bars[-1].align_to(slots[i], LEFT).shift(RIGHT * 0.1).set_y(slots[i].get_y())
            bars[-1].add(label(n, size=20).next_to(bars[-1][0], LEFT, buff=0.15))
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(g), FadeIn(slots), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(b) for b in bars], lag_ratio=0.2), run_time=0.8)
            self.until(0.4)  # "new requests join and finished ones leave"
            self.play(bars[1].animate.set_opacity(0.15), run_time=0.4)
            e = VGroup(*[Square(0.34, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.7) for _ in range(4)])
            e.arrange(RIGHT, buff=0.04).align_to(slots[1], LEFT).shift(RIGHT * 2.2).set_y(slots[1].get_y())
            e_l = label("E joins", size=20, color=T.PROGRESS).next_to(e, RIGHT, buff=0.1)
            self.play(FadeIn(e, shift=LEFT * 0.3), FadeIn(e_l), run_time=0.6)
            busy = Meter("GPU busy", width=2.6, frac=0.95, color=T.SUCCESS).move_to(DOWN * 0.3 + RIGHT * 0.4)
            self.play(FadeIn(busy), run_time=0.4)
        self.clear()


class Stream(Reel):
    def construct(self):
        g = gpu("GPU", T.SUCCESS, 1.8).move_to(UP * 4.0 + LEFT * 1.8)
        phone = Client("Your screen").scale(0.9).move_to(UP * 4.0 + RIGHT * 1.9)
        phone.label_side(DOWN, buff=0.1)
        a = Arrow(g.body.get_right(), phone.body.get_left(), buff=0.12, color=T.SUCCESS, stroke_width=T.STROKE)
        sse = label("server-sent events", size=22, color=T.SUCCESS).next_to(a, DOWN, buff=0.15)
        words = VGroup(*[label(w, size=28, color=T.SUCCESS) for w in "gravity is so strong that".split()])
        words.arrange(RIGHT, buff=0.15).move_to(UP * 2.5)
        with self.voiceover("s1"):
            self.play(FadeIn(g), FadeIn(phone), GrowArrow(a), FadeIn(sse), run_time=0.6)
            for w in words:
                self.play(send(a, T.SUCCESS, run_time=0.35), run_time=0.35)
                self.play(FadeIn(w), run_time=0.15)
        extras = VGroup(tag("Chat history → database", T.NORMAL, 24), tag("Repeated prompts → cache", T.PROGRESS, 24),
                        tag("Safety filters in and out", T.FAILURE, 24)).arrange(DOWN, buff=0.2).move_to(UP * 0.4)
        with self.voiceover("c1"):
            for i, frac in enumerate((0.0, 0.35, 0.65)):
                self.until(frac)
                self.play(FadeIn(extras[i], shift=UP * 0.2), run_time=0.4)
        self.clear()


class Outro(Reel):
    def construct(self):
        h = heading("Quick recap")
        items = VGroup(*[tag(t, c, 26) for t, c in (("Gateway + rate limits", T.PROGRESS), ("Route to GPU clusters", T.NORMAL),
                                                   ("Model split across GPUs", T.SUCCESS), ("KV cache + batching", T.SUCCESS),
                                                   ("Stream tokens", T.MUTED))])
        items.arrange(DOWN, buff=0.2).move_to(UP * 2.6)
        done = big_text("Series complete: 34 / 34", T.PROGRESS, 34).move_to(DOWN * 0.3)
        follow = Text("Follow for more", font=T.FONT, font_size=44, color=T.SUCCESS, weight="BOLD").move_to(DOWN * 1.35)
        with self.voiceover("o1"):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(i, shift=UP * 0.2) for i in items], lag_ratio=0.25), run_time=1.6)
            self.until(0.62)  # "end of the series"
            self.play(FadeIn(done, scale=0.9), run_time=0.6)
            self.until(0.85)
            self.play(FadeIn(follow, scale=0.9), run_time=0.5)
            self.play(Indicate(follow, color=T.SUCCESS), run_time=0.7)
        self.wait(0.8)
