"""System Design Playlist #18: Microservices vs monolith (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Step, send, label, heading
from common.reel import Reel, big_text, tag

T.apply(vertical=True)

MODULES = ["Orders", "Payments", "Delivery", "Menus"]


def monolith():
    mods = VGroup(*[Step(m, width=3.6, height=0.62, size=26) for m in MODULES]).arrange(DOWN, buff=0.12)
    frame = RoundedRectangle(width=4.4, height=mods.height + 0.5, corner_radius=0.2, stroke_color=T.FG,
                             stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=0.4)
    g = VGroup(frame, mods)
    mods.move_to(frame)
    g.frame, g.mods = frame, mods
    return g


class Monolith(Reel):
    def construct(self):
        h = heading("A monolith")
        m = monolith().move_to(UP * 2.8)
        db = Database(None).scale(0.6).next_to(m, DOWN, buff=0.35)
        link = Line(m.get_bottom(), db.body.get_top(), color=T.MUTED, stroke_width=T.STROKE)
        with self.voiceover("h1"):
            self.play(Write(h), FadeIn(m.frame), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(x) for x in m.mods], lag_ratio=0.2), run_time=0.9)
            self.until(0.5)
            self.play(FadeIn(db), Create(link), run_time=0.6)
        with self.voiceover("m1"):
            pros = VGroup(*[tag(t, T.SUCCESS, 24) for t in ("Easy to build", "Easy to test", "One deploy")])
            pros.arrange(RIGHT, buff=0.15).move_to(DOWN * 0.8)
            if pros.width > T.STAGE_W:
                pros.scale_to_fit_width(T.STAGE_W)
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in pros], lag_ratio=0.3), run_time=1.0)
        with self.voiceover("m2"):
            self.play(FadeOut(pros), run_time=0.3)
            self.until(0.45)  # "every tiny change"
            self.play(m.mods[2].set_state(T.PROGRESS), run_time=0.4)
            redeploy = tag("Redeploy EVERYTHING", T.FAILURE, 26).move_to(DOWN * 0.8)
            self.play(FadeIn(redeploy), Indicate(m, color=T.PROGRESS, scale_factor=1.03), run_time=0.8)
            self.play(m.mods[2].set_state(T.NORMAL), run_time=0.3)
        with self.voiceover("m3"):
            self.play(FadeOut(redeploy), m.mods[1].set_state(T.FAILURE), run_time=0.5)
            self.play(*[x.set_state(T.FAILURE) for x in m.mods], m.frame.animate.set_stroke(T.FAILURE), run_time=0.7)
            crash = tag("Whole app down", T.FAILURE, 26).move_to(DOWN * 0.8)
            self.play(FadeIn(crash), run_time=0.4)
            self.until(0.6)  # "copy all of it"
            self.play(*[x.set_state(T.NORMAL) for x in m.mods], m.frame.animate.set_stroke(T.FG), FadeOut(crash),
                      FadeOut(db), FadeOut(link), run_time=0.5)
            copies = VGroup(m.copy(), m.copy()).scale(0.45).arrange(RIGHT, buff=0.3).move_to(DOWN * 0.6)
            self.play(m.animate.scale(0.45).move_to(UP * 2.4), run_time=0.5)
            self.play(FadeIn(copies, shift=UP * 0.2), run_time=0.6)
        self.clear()


def service(name, color=T.NORMAL):
    s = Step(name, width=2.6, height=0.7, size=26, color=color)
    d = Database(None, color=color).scale(0.35).next_to(s, DOWN, buff=0.15)
    g = VGroup(s, d)
    g.step, g.db = s, d
    return g


class Micro(Reel):
    def construct(self):
        h = heading("Microservices")
        m = monolith().move_to(UP * 2.4)
        svcs = VGroup(*[service(n) for n in MODULES]).arrange_in_grid(rows=2, cols=2, buff=(0.5, 0.55))
        svcs.move_to(UP * 2.0)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(m), run_time=0.6)
            self.until(0.3)
            self.play(*[ReplacementTransform(m.mods[i], svcs[i].step) for i in range(4)], FadeOut(m.frame), run_time=1.2)

        with self.voiceover("s2"):
            self.play(LaggedStart(*[FadeIn(s.db, shift=UP * 0.1) for s in svcs], lag_ratio=0.2), run_time=0.9)
            teams = VGroup(*[label(f"Team {c}", size=20, color=T.MUTED).next_to(s.db, RIGHT, buff=0.15)
                             for c, s in zip("ABCD", svcs)])
            self.play(FadeIn(teams), run_time=0.5)
            self.until(0.6)  # "deploys whenever it wants"
            self.play(Indicate(svcs[3].step, color=T.SUCCESS), run_time=0.6)

        with self.voiceover("s3"):
            extra = VGroup(*[svcs[2].step.copy() for _ in range(2)])
            svcs[2].step.set_z_index(5)
            for k, e in enumerate(extra):
                e.move_to(svcs[2].step).shift(UP * 0.14 * (k + 1) + RIGHT * 0.14 * (k + 1)).set_z_index(4 - k)
                e.set_opacity(0.6)
            self.play(svcs[2].step.set_state(T.PROGRESS), run_time=0.4)
            self.play(FadeIn(extra), run_time=0.6)
            scale_l = tag("Scale only Delivery", T.PROGRESS, 24).move_to(DOWN * 0.8)
            self.play(FadeIn(scale_l), run_time=0.4)
            self.until(0.6)  # "payments crashed"
            self.play(svcs[1].step.set_state(T.FAILURE), FadeOut(scale_l), run_time=0.5)
            ok = tag("Others keep working", T.SUCCESS, 24).move_to(DOWN * 0.8)
            self.play(*[svcs[i].step.set_state(T.SUCCESS) for i in (0, 3)], FadeIn(ok), run_time=0.6)
        self.clear()


class Costs(Reel):
    def construct(self):
        h = heading("The costs")
        svcs = VGroup(*[Step(n, width=1.6, height=0.6, size=22) for n in ("API", "Orders", "Payments", "Delivery", "Notify")])
        pos = [UP * 3.9, UP * 2.6 + LEFT * 1.8, UP * 2.6 + RIGHT * 1.8, UP * 1.2 + LEFT * 1.8, UP * 1.2 + RIGHT * 1.8]
        for s, p in zip(svcs, pos):
            s.move_to(p)
        edges = [(0, 1), (1, 2), (1, 3), (3, 4)]
        def edge(a, b):
            A, B = svcs[a], svcs[b]
            if abs(A.get_y() - B.get_y()) < 0.1:
                s_, e_ = A.get_right(), B.get_left()
            else:
                s_, e_ = A.get_bottom(), B.get_top()
            return Arrow(s_, e_, buff=0.1, color=T.MUTED, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.2)
        arrows = VGroup(*[edge(a, b) for a, b in edges])
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(svcs), *[GrowArrow(a) for a in arrows], run_time=0.9)
            self.until(0.35)  # "over the network"
            self.play(send(arrows[0], T.NORMAL, run_time=0.5))
            self.play(send(arrows[1], T.NORMAL, run_time=0.5, lost_at=0.6))
            slow = tag("Network: slower, can fail", T.FAILURE, 24).move_to(UP * 0.0)
            self.play(FadeIn(slow), run_time=0.4)
        with self.voiceover("c2"):
            trace = VGroup(*[arrows[i].copy().set_color(T.PROGRESS).set_stroke(width=5) for i in (0, 2, 3)])
            self.play(LaggedStart(*[Create(t) for t in trace], lag_ratio=0.4), run_time=1.2)
            hard = tag("Debugging across services: hard", T.PROGRESS, 24).move_to(DOWN * 0.8)
            self.play(FadeIn(hard), run_time=0.4)
            self.until(0.6)
            tools = tag("Needs serious tooling", T.MUTED, 24).move_to(DOWN * 1.55)
            self.play(FadeIn(tools), run_time=0.4)
        self.clear()


class Rule(Reel):
    def construct(self):
        h = heading("The rule")
        a = tag("1. Start with a monolith", T.SUCCESS, 30).move_to(UP * 3.0)
        b = tag("2. Split when team or traffic demands", T.PROGRESS, 26).move_to(UP * 1.8)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.5)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.6)
            self.until(0.4)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Monolith: simple, hard to grow", T.NORMAL), ("Microservices: flexible, complex", T.PROGRESS)],
                   "Rate limiting: how Tatkal stops bots", 19)
