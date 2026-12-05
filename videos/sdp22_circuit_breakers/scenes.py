"""System Design Playlist #22: Fault tolerance and circuit breakers (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Queue, Step, send, label, heading
from common.reel import Reel, Meter, varrow, big_text, tag

T.apply(vertical=True)


def svc(name, color=T.NORMAL):
    return Step(name, width=2.6, height=0.8, size=28, color=color)


class Hook(Reel):
    def construct(self):
        orders = svc("Orders").move_to(UP * 3.8 + LEFT * 1.4)
        pay = svc("Payments").move_to(UP * 1.0 + LEFT * 1.4)
        a = varrow(orders, pay, start=orders.get_bottom(), end=pay.get_top())
        with self.voiceover("h1"):
            self.play(FadeIn(orders), FadeIn(pay), GrowArrow(a), run_time=0.7)
            self.play(send(a, T.NORMAL, run_time=0.6))
            self.until(0.45)  # "payments gets slow"
            self.play(pay.set_state(T.PROGRESS), run_time=0.4)
            slow = tag("30 s per call", T.PROGRESS, 24).next_to(pay, DOWN, buff=0.2)
            self.play(FadeIn(slow), send(a, T.PROGRESS, run_time=2.2, lost_at=None))
        q = Queue(6, None).scale(1.1).next_to(orders, RIGHT, buff=0.2)
        q_l = label("waiting", size=20, color=T.MUTED).next_to(q, DOWN, buff=0.08)
        with self.voiceover("h2"):
            self.play(FadeIn(q), FadeIn(q_l), run_time=0.4)
            self.play(Succession(*[q.push(T.PROGRESS) for _ in range(6)]), run_time=2.0)
            self.until(0.4)  # "soon orders goes down too"
            self.play(orders.set_state(T.FAILURE), pay.set_state(T.FAILURE), run_time=0.6)
            self.until(0.7)
            cas = tag("Cascading failure", T.FAILURE, 30).move_to(DOWN * 0.8)
            self.play(FadeIn(cas, scale=0.9), run_time=0.5)
        self.clear()


class Tools(Reel):
    def construct(self):
        h = big_text("Bend, don't break", T.SUCCESS, 40).move_to(UP * 3.8)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.9)

        t1 = tag("1. Timeouts", T.NORMAL, 30).move_to(UP * 2.6)
        timer = Meter("waiting", width=3.0, frac=0.0, color=T.PROGRESS).move_to(UP * 1.6 + RIGHT * 0.4)
        cut = DashedLine(UP * 0.4, DOWN * 0.4, color=T.FAILURE, stroke_width=4)
        with self.voiceover("t1"):
            self.play(FadeIn(t1), FadeIn(timer), run_time=0.5)
            cut.move_to(timer.frame.get_left() + RIGHT * timer.w * 0.35)
            cut_l = label("2 s: give up", size=22, color=T.FAILURE).next_to(cut, DOWN, buff=0.08)
            self.play(Create(cut), FadeIn(cut_l), run_time=0.4)
            self.play(timer.set(0.35), run_time=1.2, rate_func=linear)
            self.play(Indicate(cut_l, color=T.FAILURE), run_time=0.6)

        t2 = tag("2. Retries, gently", T.NORMAL, 30).move_to(UP * 0.0)
        axis = Line(LEFT * 3.0, RIGHT * 3.0, color=T.MUTED, stroke_width=2).move_to(DOWN * 1.0)
        with self.voiceover("t2"):
            self.play(FadeIn(t2), Create(axis), run_time=0.5)
            xs = [-2.8, -2.2, -1.0, 1.4]
            gaps = ["", "1 s", "2 s", "4 s"]
            prev = None
            for x, gtxt in zip(xs, gaps):
                d = Dot([x, -1.0, 0], radius=0.13, color=T.PROGRESS)
                anims = [FadeIn(d, scale=0.5)]
                if prev is not None:
                    gl = label(gtxt, size=20, color=T.MUTED).move_to([(prev + x) / 2, -0.7, 0])
                    anims.append(FadeIn(gl))
                self.play(*anims, run_time=0.4)
                prev = x
            self.until(0.6)  # "retry gently"
            note = label("longer wait each time", size=22, color=T.PROGRESS).move_to(DOWN * 1.5)
            self.play(FadeIn(note), run_time=0.4)
        self.clear()


class Breaker(Reel):
    def construct(self):
        h = heading("3. Circuit breaker")
        pos = {"closed": UP * 3.2 + LEFT * 2.3, "open": UP * 3.2 + RIGHT * 2.3, "half": UP * 0.9}
        cols = {"closed": T.SUCCESS, "open": T.FAILURE, "half": T.PROGRESS}
        names = {"closed": "CLOSED", "open": "OPEN", "half": "HALF-OPEN"}
        states = {}
        for k in pos:
            c = Circle(radius=0.72, stroke_color=cols[k], stroke_width=T.STROKE, fill_color=cols[k], fill_opacity=0.12)
            t = label(names[k], size=22 if k == "half" else 26, color=cols[k])
            states[k] = VGroup(c, t.move_to(c)).move_to(pos[k])
        e1 = Arrow(states["closed"].get_right(), states["open"].get_left(), buff=0.1, color=T.FAILURE,
                   stroke_width=T.STROKE)
        e1_l = label("too many failures", size=20, color=T.FAILURE).next_to(e1, UP, buff=0.05)
        e2 = Arrow(states["open"].get_bottom(), states["half"].get_right(), buff=0.1, color=T.PROGRESS,
                   stroke_width=T.STROKE, path_arc=-0.5)
        e2_l = label("after a while", size=20, color=T.PROGRESS).next_to(e2, RIGHT, buff=0.05)
        e3 = Arrow(states["half"].get_left(), states["closed"].get_bottom(), buff=0.1, color=T.SUCCESS,
                   stroke_width=T.STROKE, path_arc=-0.5)
        e3_l = label("tests pass", size=20, color=T.SUCCESS).next_to(e3, LEFT, buff=0.05)
        ring = Circle(radius=0.86, color=T.FG, stroke_width=5)

        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.5)
            fuse = VGroup(RoundedRectangle(width=1.6, height=1.0, corner_radius=0.1, stroke_color=T.FG, stroke_width=2),
                          label("fuse box", size=22, color=T.MUTED))
            fuse[1].next_to(fuse[0], DOWN, buff=0.1)
            lever = Line(ORIGIN, UP * 0.4, color=T.SUCCESS, stroke_width=8).move_to(fuse[0])
            fuse.add(lever)
            fuse.move_to(UP * 2.2)
            self.play(FadeIn(fuse), run_time=0.5)
            self.until(0.55)  # "it trips"
            self.play(Rotate(lever, -PI / 2, about_point=lever.get_bottom()), lever.animate.set_color(T.FAILURE),
                      run_time=0.6)
            self.play(FadeOut(fuse), run_time=0.4)

        with self.voiceover("c2"):
            self.play(FadeIn(states["closed"]), run_time=0.5)
            ring.move_to(states["closed"])
            self.play(Create(ring), run_time=0.4)
            flow = Arrow(UP * 4.5 + LEFT * 2.3, states["closed"].get_top(), buff=0.05, color=T.SUCCESS,
                         stroke_width=T.STROKE)
            self.play(GrowArrow(flow), run_time=0.3)
            for _ in range(2):
                self.play(send(flow, T.SUCCESS, run_time=0.5))

        with self.voiceover("c3"):
            self.play(FadeOut(flow), FadeIn(states["open"]), GrowArrow(e1), FadeIn(e1_l), run_time=0.6)
            self.play(ring.animate.move_to(states["open"]), run_time=0.5)
            self.until(0.4)  # "requests fail instantly"
            fast = tag("fail fast: no call made", T.FAILURE, 24).move_to(DOWN * 0.9)
            self.play(FadeIn(fast), Indicate(states["open"], color=T.FAILURE), run_time=0.7)
            self.until(0.75)
            rec = tag("payments gets time to recover", T.SUCCESS, 22).next_to(fast, DOWN, buff=0.15)
            self.play(FadeIn(rec), run_time=0.4)

        with self.voiceover("c4"):
            self.play(FadeOut(fast), FadeOut(rec), FadeIn(states["half"]), Create(e2), FadeIn(e2_l), run_time=0.7)
            self.play(ring.animate.move_to(states["half"]), run_time=0.5)
            self.until(0.5)  # "if they succeed"
            self.play(Create(e3), FadeIn(e3_l), run_time=0.6)
            self.play(ring.animate.move_to(states["closed"]), run_time=0.5)
        self.clear()


class Graceful(Reel):
    def construct(self):
        h = heading("Fail gracefully")
        screen = RoundedRectangle(width=3.6, height=4.2, corner_radius=0.3, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                                  fill_color=T.PANEL, fill_opacity=1).move_to(UP * 2.0)
        bad = VGroup(label("Recommended for you", size=24), tag("Error 500", T.FAILURE, 26)).arrange(DOWN, buff=0.3)
        bad.move_to(screen)
        good = VGroup(label("Popular right now", size=24, color=T.SUCCESS),
                      *[RoundedRectangle(width=2.8, height=0.4, corner_radius=0.06, stroke_width=0, fill_color=T.SUCCESS,
                                         fill_opacity=0.35) for _ in range(3)]).arrange(DOWN, buff=0.2).move_to(screen)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(screen), FadeIn(bad), run_time=0.7)
            self.until(0.45)  # "show popular items instead"
            self.play(ReplacementTransform(bad, good), run_time=0.8)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Timeouts", T.NORMAL), ("Gentle retries", T.PROGRESS), ("Circuit breakers", T.FAILURE),
                          ("Graceful fallbacks", T.SUCCESS)],
                   "Monitoring and logging", 23)
