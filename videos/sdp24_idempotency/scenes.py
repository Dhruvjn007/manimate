"""System Design Playlist #24: Idempotency (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Reel, Lifelines, Table, big_text, tag

T.apply(vertical=True)


def show(scene, m, run_time=0.45):
    scene.play(GrowArrow(m.arrow), *[FadeIn(x) for x in m[1:]], run_time=run_time)


def lost(m):
    """Animation: the reply never arrives (fades to red, crossed)."""
    mid = m.arrow.get_center()
    x = VGroup(Line(mid + UL * 0.2, mid + DR * 0.2), Line(mid + UR * 0.2, mid + DL * 0.2)).set_stroke(T.FAILURE, 5)
    return x


class Hook(Reel):
    def construct(self):
        L = Lifelines(["App", "Payments"], xs=[-2.0, 2.0], top=4.3, bottom=-0.4, colors=[T.NORMAL, T.SUCCESS])
        with self.voiceover("h1"):
            self.play(FadeIn(L), run_time=0.5)
            m1 = L.msg(0, 1, 3.5, "Pay ₹450", T.NORMAL)
            show(self, m1)
            c1 = tag("charged", T.PROGRESS, 20).next_to([L.x(1), 3.1, 0], RIGHT, buff=0.1)
            self.play(FadeIn(c1), run_time=0.3)
            r1 = L.msg(1, 0, 2.6, "OK", T.SUCCESS)
            self.play(GrowArrow(r1.arrow), run_time=0.4)
            x = lost(r1)
            self.play(Create(x), r1.arrow.animate.set_opacity(0.3), run_time=0.5)
            self.until(0.7)  # "you tap Pay again"
            m2 = L.msg(0, 1, 1.6, "Pay ₹450", T.NORMAL)
            show(self, m2)
        with self.voiceover("h2"):
            c2 = tag("charged AGAIN", T.FAILURE, 20).next_to([L.x(1), 1.2, 0], RIGHT, buff=0.1)
            if c2.get_right()[0] > 3.6:
                c2.shift(LEFT * (c2.get_right()[0] - 3.55))
            self.play(FadeIn(c2), run_time=0.4)
            twice = big_text("₹900 gone", T.FAILURE, 40).move_to(DOWN * 1.1)
            self.play(FadeIn(twice, scale=0.9), run_time=0.6)
        self.clear()


class Lift(Reel):
    def construct(self):
        h = big_text("Idempotent", T.SUCCESS, 44).move_to(UP * 4.0)
        d = label("twice = once", size=32, color=T.FG).next_to(h, DOWN, buff=0.2)
        with self.voiceover("d1"):
            self.play(Write(h), run_time=0.8)
            self.until(0.5)
            self.play(FadeIn(d), run_time=0.5)
        btn = Circle(radius=0.6, stroke_color=T.PROGRESS, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
        arrow = Triangle(fill_color=T.PROGRESS, fill_opacity=1, stroke_width=0).scale(0.25).move_to(btn)
        button = VGroup(btn, arrow).move_to(UP * 1.4 + LEFT * 1.6)
        lift = RoundedRectangle(width=1.4, height=2.0, corner_radius=0.1, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                                fill_color=T.PANEL, fill_opacity=1).move_to(UP * 1.4 + RIGHT * 1.6)
        lift_l = label("Lift", size=24).next_to(lift, DOWN, buff=0.1)
        count = tag("presses: 1", T.PROGRESS, 24).move_to(DOWN * 0.6)
        with self.voiceover("a1"):
            self.play(FadeIn(button), FadeIn(lift), FadeIn(lift_l), run_time=0.5)
            self.play(btn.animate.set_fill(T.PROGRESS, opacity=0.5), FadeIn(count), run_time=0.3)
            comes = tag("comes once", T.SUCCESS, 24).move_to(DOWN * 1.4)
            self.play(Indicate(lift, color=T.SUCCESS), FadeIn(comes), run_time=0.6)
            self.until(0.45)
            for n in range(2, 12, 2):
                self.play(Indicate(button, scale_factor=0.9),
                          Transform(count, tag(f"presses: {n}", T.PROGRESS, 24).move_to(count)), run_time=0.25)
            self.play(Indicate(comes, color=T.SUCCESS), run_time=0.6)
        self.clear()


class Key(Reel):
    def construct(self):
        L = Lifelines(["App", "Payments"], xs=[-2.0, 2.0], top=4.3, bottom=-0.6, colors=[T.NORMAL, T.SUCCESS])
        key = tag("key: a91f", T.PROGRESS, 26).next_to(L.heads[0], DOWN, buff=0.25)
        with self.voiceover("k1"):
            self.play(FadeIn(L), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(key, scale=0.9), run_time=0.5)
            self.play(Indicate(key, color=T.PROGRESS), run_time=0.6)

        store = Table(["key", "result"], [["a91f", "paid ₹450"]], col_w=[1.3, 1.9], size=22).move_to(DOWN * 1.2 + RIGHT * 1.3)
        with self.voiceover("k2"):
            m1 = L.msg(0, 1, 3.0, "Pay + a91f", T.NORMAL)
            show(self, m1)
            self.until(0.4)  # "charges you"
            c1 = tag("charged once", T.SUCCESS, 20).next_to([L.x(1), 2.6, 0], RIGHT, buff=0.1)
            if c1.get_right()[0] > 3.6:
                c1.shift(LEFT * (c1.get_right()[0] - 3.55))
            self.play(FadeIn(c1), run_time=0.4)
            self.until(0.6)  # "saves the key"
            self.play(FadeIn(store.rows[0]), run_time=0.4)
            self.play(FadeIn(store.rows[1], shift=UP * 0.1), run_time=0.5)
            r1 = L.msg(1, 0, 2.1, "OK", T.SUCCESS)
            self.play(GrowArrow(r1.arrow), run_time=0.3)
            self.play(Create(lost(r1)), r1.arrow.animate.set_opacity(0.3), run_time=0.4)

        with self.voiceover("k3"):
            m2 = L.msg(0, 1, 1.2, "Pay + a91f", T.NORMAL)
            show(self, m2)
            self.play(store.highlight(1, T.PROGRESS), run_time=0.5)
            self.until(0.45)  # "doesn't charge again"
            r2 = L.msg(1, 0, 0.4, "already paid", T.SUCCESS)
            show(self, r2)
            self.play(Indicate(c1, color=T.SUCCESS), run_time=0.6)
        self.clear()


class Where(Reel):
    def construct(self):
        h = heading("Retries are everywhere")
        srcs = VGroup(*[tag(t, T.PROGRESS, 26) for t in ("Flaky networks", "Timeouts", "Queues: delivered twice")])
        srcs.arrange(DOWN, buff=0.25).move_to(UP * 3.0)
        safe = tag("Idempotency = all safe", T.SUCCESS, 28).move_to(UP * 1.0)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in srcs], lag_ratio=0.3), run_time=1.2)
            self.until(0.7)
            self.play(FadeIn(safe, scale=0.9), run_time=0.5)
        nat = tag("Set address: naturally safe", T.SUCCESS, 24).move_to(DOWN * 0.2)
        need = tag("Add money, place order: need a key", T.PROGRESS, 24).move_to(DOWN * 1.0)
        with self.voiceover("n1"):
            self.play(FadeIn(nat), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(need), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Repeat = harmless", T.SUCCESS), ("Unique key per action", T.PROGRESS),
                          ("Replay the saved result", T.NORMAL)],
                   "Part 5: design a URL shortener", 25)
