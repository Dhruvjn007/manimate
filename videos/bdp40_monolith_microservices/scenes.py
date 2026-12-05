"""Backend Dev Playlist #40: Monolith vs microservices (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Step, send, label, heading
from common.reel import Reel, crowd, big_text, tag

T.apply(vertical=True)
MODS = ["users", "menu", "orders", "payments"]


def tags_list(items, y=2.6, buff=0.35, size=26):
    return VGroup(*[tag(t, c, size) for t, c in items]).arrange(DOWN, buff=buff).move_to(UP * y)


class Hook(Reel):
    def construct(self):
        box = RoundedRectangle(width=4.0, height=2.2, corner_radius=0.2, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                               fill_color=T.PANEL, fill_opacity=1).move_to(UP * 2.4)
        bl = label("one codebase", size=26).move_to(box)
        devs = crowd(30, 15, T.PROGRESS, r=0.07, buff=0.16).next_to(box, UP, buff=0.3)
        slow = tag("typo fix: 2 h deploy", T.PROGRESS, 26).move_to(UP * 0.6)
        with self.voiceover("h1"):
            self.play(FadeIn(box), FadeIn(bl), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(d) for d in devs], lag_ratio=0.02), run_time=1.0)
            self.until(0.6)
            self.play(FadeIn(slow, shift=UP * 0.2), run_time=0.5)
        down = tag("payments leak: whole app down", T.FAILURE, 26).move_to(DOWN * 0.4)
        with self.voiceover("h2"):
            self.play(box.animate.set_stroke(T.FAILURE), run_time=0.5)
            self.play(FadeIn(down, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Monolith(Reel):
    def construct(self):
        h = heading("A monolith")
        box = RoundedRectangle(width=5.6, height=3.0, corner_radius=0.2, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                               fill_color=T.PANEL, fill_opacity=0.5).move_to(UP * 2.4)
        bl = label("one app, one deploy", size=22, color=T.MUTED).next_to(box, UP, buff=0.08)
        mods = VGroup(*[Step(m, width=2.1, height=0.7, size=24) for m in MODS]).arrange_in_grid(rows=2, cols=2, buff=(0.6, 0.5))
        mods.move_to(box)
        db = Database("one database").scale(0.6).move_to(UP * 0.1)
        db.label_side(RIGHT)
        a = Arrow(box.get_bottom(), db.body.get_top(), buff=0.08, color=T.MUTED, stroke_width=T.STROKE)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(box), FadeIn(bl), run_time=0.5)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(m) for m in mods], lag_ratio=0.2), run_time=1.0)
            self.until(0.75)
            self.play(FadeIn(db), GrowArrow(a), run_time=0.5)
        calls = VGroup(Line(mods[0].get_right(), mods[1].get_left(), color=T.SUCCESS, stroke_width=3),
                       Line(mods[2].get_right(), mods[3].get_left(), color=T.SUCCESS, stroke_width=3),
                       Line(mods[1].get_bottom(), mods[3].get_top(), color=T.SUCCESS, stroke_width=3))
        fc = tag("function calls: fast", T.SUCCESS, 24).move_to(DOWN * 1.3)
        with self.voiceover("m2"):
            self.play(Create(calls), run_time=0.6)
            self.play(FadeIn(fc, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Pros(Reel):
    def construct(self):
        h = heading("Monoliths are great early")
        items = tags_list([("one thing to deploy", T.SUCCESS), ("easy to debug", T.SUCCESS),
                           ("no network between modules", T.SUCCESS), ("one transaction for all", T.SUCCESS)], y=2.3)
        with self.voiceover("p1"):
            self.play(Write(h), run_time=0.4)
            for it, f in zip(items, (0.15, 0.35, 0.5, 0.7)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.45)
        self.clear()


class Micro(Reel):
    def construct(self):
        h = heading("Microservices")
        svcs = VGroup()
        for m in MODS:
            s = Step(m, width=2.0, height=0.7, size=24, color=T.SUCCESS)
            d = Database(None).scale(0.4).next_to(s, DOWN, buff=0.15)
            svcs.add(VGroup(s, d))
        svcs.arrange_in_grid(rows=2, cols=2, buff=(1.2, 0.7)).move_to(UP * 2.1)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(s) for s in svcs], lag_ratio=0.25), run_time=1.4)
        links = VGroup(DashedLine(svcs[0][0].get_right(), svcs[1][0].get_left(), color=T.MUTED),
                       DashedLine(svcs[2][0].get_right(), svcs[3][0].get_left(), color=T.MUTED),
                       DashedLine(svcs[1][1].get_bottom(), svcs[3][0].get_top(), color=T.MUTED))
        via = tag("over the network: HTTP, gRPC, queues", T.NORMAL, 22).move_to(DOWN * 0.6)
        teams = VGroup(*[label(f"team {c}", size=20, color=T.PROGRESS).next_to(s[0], UP, buff=0.08)
                         for c, s in zip("ABCD", svcs)])
        with self.voiceover("s2"):
            self.play(Create(links), run_time=0.6)
            self.play(*[send(l, T.NORMAL, 0.6) for l in links[:2]], FadeIn(via), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(teams), run_time=0.5)
        self.clear()


class MicroPros(Reel):
    def construct(self):
        h = heading("The wins")
        items = tags_list([("each team deploys alone", T.SUCCESS), ("scale only the busy one", T.SUCCESS),
                           ("payments crash: menu still up", T.SUCCESS)], y=2.6)
        with self.voiceover("q1"):
            self.play(Write(h), run_time=0.4)
            for it, f in zip(items, (0.05, 0.35, 0.65)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.45)
        self.clear()


class Cost(Reel):
    def construct(self):
        h = heading("The bill")
        a = tags_list([("network calls: slow or fail", T.FAILURE), ("timeouts, retries, breakers", T.PROGRESS)], y=3.2)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(a[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(a[1], shift=UP * 0.2), run_time=0.5)
        b = tags_list([("no joins across services", T.FAILURE), ("no single transaction", T.FAILURE),
                       ("tracing, monitoring, versioning", T.PROGRESS)], y=0.8)
        with self.voiceover("c2"):
            for it, f in zip(b, (0.05, 0.25, 0.55)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.45)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("What most teams should do")
        a = tag("1. modular monolith", T.SUCCESS, 28).move_to(UP * 3.2)
        b = tag("2. extract services when forced", T.NORMAL, 26).move_to(UP * 2.2)
        c = tag("trap: distributed monolith", T.FAILURE, 26).move_to(UP * 0.9)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Monolith: simple, fast to build", T.NORMAL), ("Microservices: independence", T.SUCCESS),
                          ("Start modular, split later", T.PROGRESS)], "API gateway and service discovery", 41)
