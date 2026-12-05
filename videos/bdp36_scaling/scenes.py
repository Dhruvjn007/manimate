"""Backend Dev Playlist #36: Horizontal vs vertical scaling (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Database, LoadBalancer, Request, label, heading
from common.reel import Reel, Meter, big_text, tag, mono_tag, varrow

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        clock = mono_tag("10:00 Tatkal opens", T.PROGRESS, 28).move_to(UP * 4.0)
        srv = Server("one server").move_to(UP * 2.3)
        cpu = Meter("CPU", width=3.4).move_to(UP * 0.6 + RIGHT * 0.4)
        tout = tag("requests timing out", T.FAILURE, 26).move_to(DOWN * 0.4)
        with self.voiceover("h1"):
            self.play(FadeIn(clock), FadeIn(srv), FadeIn(cpu), run_time=0.6)
            self.until(0.3)
            self.play(cpu.set(1.0), srv.set_status(T.FAILURE), run_time=1.2)
            self.until(0.7)
            self.play(FadeIn(tout, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Vertical(Reel):
    def construct(self):
        h = heading("Scale up (vertical)")
        srv = Server(None).scale(0.6).move_to(UP * 2.4 + LEFT * 1.8)
        cores = tag("4 cores", T.NORMAL, 26).move_to(UP * 2.4 + RIGHT * 1.6)
        with self.voiceover("v1"):
            self.play(Write(h), FadeIn(srv), FadeIn(cores), run_time=0.6)
            self.until(0.5)
            self.play(srv.animate.scale(1.5), Transform(cores, tag("16 cores", T.NORMAL, 26).move_to(cores)), run_time=0.7)
            self.play(srv.animate.scale(1.35), Transform(cores, tag("64 cores", T.NORMAL, 26).move_to(cores)), run_time=0.7)
        ax = Axes(x_range=[0, 4, 1], y_range=[0, 4, 1], x_length=4.2, y_length=2.0, tips=False,
                  axis_config={"color": T.MUTED, "stroke_width": 2}).move_to(DOWN * 0.3)
        xl = label("power", size=20, color=T.MUTED).next_to(ax, DOWN, buff=0.1)
        yl = label("price", size=20, color=T.MUTED).next_to(ax, LEFT, buff=0.1)
        curve = ax.plot(lambda x: 0.22 * x ** 2, x_range=[0, 3.8], color=T.FAILURE, stroke_width=4)
        ceil = DashedLine(ax.c2p(3.8, 0), ax.c2p(3.8, 4), color=T.PROGRESS, stroke_width=3)
        cl = label("no bigger box", size=20, color=T.PROGRESS).next_to(ceil, UP, buff=0.05)
        with self.voiceover("v2"):
            self.until(0.2)
            self.play(Create(ax), FadeIn(xl), FadeIn(yl), run_time=0.5)
            self.play(Create(curve), run_time=1.0)
            self.until(0.7)
            self.play(Create(ceil), FadeIn(cl), run_time=0.6)
        self.clear()


class VLimits(Reel):
    def construct(self):
        h = heading("Still one box")
        srv = Server("big server").scale(1.3).move_to(UP * 2.6)
        spof = tag("it dies: everything dies", T.FAILURE, 26).move_to(UP * 0.7)
        rs = tag("resize = restart = downtime", T.PROGRESS, 26).move_to(DOWN * 0.2)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(srv), run_time=0.5)
            self.until(0.25)
            self.play(srv.set_status(T.FAILURE), FadeIn(spof), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(rs, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Horizontal(Reel):
    def construct(self):
        h = heading("Scale out (horizontal)")
        lb = LoadBalancer("Load balancer").move_to(UP * 3.6)
        lb.label_side(RIGHT)
        rows = [VGroup(*[Server(None).scale(0.5) for _ in range(n)]).arrange(RIGHT, buff=0.3) for n in (2, 6)]
        for r in rows:
            r.move_to(UP * 1.9)
        lines = [VGroup(*[Line(lb.body.get_bottom(), s.body.get_top(), color=T.MUTED, stroke_width=2) for s in r]) for r in rows]
        with self.voiceover("z1"):
            self.play(Write(h), FadeIn(lb), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(rows[0]), Create(lines[0]), run_time=0.6)
            self.until(0.7)
            self.play(ReplacementTransform(rows[0], rows[1]), ReplacementTransform(lines[0], lines[1]), run_time=0.7)
        lin = tag("cost grows in a straight line", T.SUCCESS, 24).move_to(UP * 0.5)
        lose = tag("lose one: a bit less capacity", T.SUCCESS, 24).move_to(DOWN * 0.3)
        with self.voiceover("z2"):
            self.play(FadeIn(lin, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(rows[1][2].set_status(T.FAILURE), FadeIn(lose, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Needs(Reel):
    def construct(self):
        h = heading("What scaling out needs")
        srvs = VGroup(*[Server(None).scale(0.5) for _ in range(4)]).arrange(RIGHT, buff=0.4).move_to(UP * 3.5)
        st = tag("stateless app servers", T.SUCCESS, 26).move_to(UP * 2.2)
        shared = VGroup(tag("sessions: Redis", T.NORMAL, 22), tag("files: object store", T.NORMAL, 22)).arrange(RIGHT, buff=0.3)
        shared.move_to(UP * 1.4)
        with self.voiceover("n1"):
            self.play(Write(h), FadeIn(srvs), run_time=0.5)
            self.until(0.25)
            self.play(FadeIn(st), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(shared, shift=UP * 0.2), run_time=0.5)
        db = Database("one database").scale(0.7).move_to(DOWN * 0.3)
        lines = VGroup(*[Line(s.body.get_bottom(), db.body.get_top(), color=T.MUTED, stroke_width=2) for s in srvs]).set_z_index(-1)
        bn = tag("next bottleneck", T.FAILURE, 26).next_to(db, DOWN, buff=0.2)
        with self.voiceover("n2"):
            self.play(FadeOut(st), FadeOut(shared), run_time=0.4)
            self.play(FadeIn(db), Create(lines), run_time=0.6)
            self.until(0.4)
            self.play(FadeIn(bn), Indicate(db.body, color=T.FAILURE), run_time=0.7)
        self.clear()


class Auto(Reel):
    def construct(self):
        h = heading("Autoscaling")
        cpu = Meter("avg CPU", width=3.2).move_to(UP * 3.6 + RIGHT * 0.4)
        srvs = VGroup(*[Server(None).scale(0.45) for _ in range(6)]).arrange(RIGHT, buff=0.3).move_to(UP * 2.1)
        for s in srvs[2:]:
            s.set_opacity(0)
        rule = mono_tag("CPU > 70%: add instances", T.SUCCESS, 24).move_to(UP * 0.7)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(cpu), FadeIn(srvs[:2]), run_time=0.5)
            self.play(cpu.set(0.85), run_time=0.7)
            self.play(FadeIn(rule), run_time=0.4)
            self.play(*[s.animate.set_opacity(1) for s in srvs[2:]], cpu.set(0.5), run_time=0.9)
            self.until(0.65)
            night = mono_tag("3 AM: remove them", T.PROGRESS, 24).move_to(DOWN * 0.2)
            self.play(FadeIn(night), *[s.animate.set_opacity(0.15) for s in srvs[2:]], cpu.set(0.3), run_time=0.8)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("A sane path")
        steps = VGroup(tag("1. scale up first", T.NORMAL, 28), tag("2. scale out the app tier", T.SUCCESS, 28),
                       tag("3. database last", T.PROGRESS, 28)).arrange(DOWN, buff=0.4).move_to(UP * 2.3)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            for st, f in zip(steps, (0.05, 0.4, 0.75)):
                self.until(f)
                self.play(FadeIn(st, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Vertical: bigger box, has a ceiling", T.NORMAL), ("Horizontal: more boxes, stateless", T.SUCCESS),
                          ("Autoscaling follows traffic", T.PROGRESS)], "Replication and sharding", 37)
