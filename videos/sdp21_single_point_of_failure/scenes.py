"""System Design Playlist #21: Single point of failure (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, LoadBalancer, send, label, heading
from common.reel import Reel, varrow, big_text, tag

T.apply(vertical=True)


def stack():
    """Two LBs -> server farm -> one DB."""
    lbs = VGroup(LoadBalancer(None), LoadBalancer(None)).scale(0.95).arrange(RIGHT, buff=1.0).move_to(UP * 4.2)
    servers = VGroup(*[Server(None) for _ in range(10)]).scale(0.5).arrange_in_grid(rows=2, cols=5, buff=0.25)
    servers.move_to(UP * 2.4)
    db = Database(None).scale(1.0).move_to(UP * 0.35)
    a1 = varrow(lbs, servers, start=lbs.get_bottom(), end=servers.get_top())
    a2 = varrow(servers, db, start=servers.get_bottom(), end=db.body.get_top())
    g = VGroup(lbs, a1, servers, a2, db)
    g.lbs, g.servers, g.db, g.a1, g.a2 = lbs, servers, db, a1, a2
    return g


def kill(db):
    db.generate_target()
    db.target.body.set_stroke(T.FAILURE)
    return MoveToTarget(db)


class Hook(Reel):
    def construct(self):
        g = stack()
        with self.voiceover("h1"):
            self.play(FadeIn(g.servers, lag_ratio=0.05), run_time=0.7)
            self.play(FadeIn(g.lbs), GrowArrow(g.a1), run_time=0.5)
            self.until(0.4)  # "and one database"
            self.play(FadeIn(g.db), GrowArrow(g.a2), run_time=0.5)
            self.until(0.62)  # "that database dies"
            self.play(kill(g.db), Create(Cross(g.db.body, stroke_color=T.FAILURE, stroke_width=6)), run_time=0.6)
            self.play(*[s.set_status(T.FAILURE) for s in g.servers], g.a2.animate.set_color(T.FAILURE), run_time=0.7)
            down = big_text("Everything down", T.FAILURE, 36).move_to(DOWN * 1.2)
            self.play(FadeIn(down), run_time=0.4)
        with self.voiceover("h2"):
            self.play(FadeOut(down), run_time=0.3)
            spof = tag("Single point of failure", T.FAILURE, 30).move_to(DOWN * 1.35)
            ring = Circle(radius=0.95, color=T.FAILURE, stroke_width=5).move_to(g.db.body)
            self.play(Create(ring), FadeIn(spof), run_time=0.8)
        self.clear()


class Wedding(Reel):
    def construct(self):
        h = heading("Think: one generator")
        gen = VGroup(RoundedRectangle(width=1.8, height=1.1, corner_radius=0.15, stroke_color=T.PROGRESS,
                                      stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1),
                     label("Generator", size=24, color=T.PROGRESS))
        gen[1].move_to(gen[0])
        gen.move_to(UP * 3.5)
        things = VGroup(*[tag(t, T.SUCCESS, 26) for t in ("Lights", "Music", "Food warmers")]).arrange(DOWN, buff=0.3)
        things.move_to(UP * 1.1)
        wires = VGroup(*[Line(gen.get_bottom(), t.get_top(), color=T.MUTED, stroke_width=2) for t in things])
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(gen), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(t) for t in things], lag_ratio=0.2), Create(wires), run_time=1.0)
            self.until(0.4)  # "when it trips"
            self.play(gen[0].animate.set_stroke(T.FAILURE), gen[1].animate.set_color(T.FAILURE), Wiggle(gen), run_time=0.7)
            self.play(*[t.animate.set_opacity(0.25) for t in things], wires.animate.set_opacity(0.2), run_time=0.7)
        self.clear()


class Find(Reel):
    def construct(self):
        g = stack()
        self.add(g)
        q = tag("What if this one dies?", T.PROGRESS, 26).move_to(DOWN * 1.2)
        with self.voiceover("f1"):
            self.play(FadeIn(q), run_time=0.5)
            for part in (g.lbs, g.servers, g.db):
                box = SurroundingRectangle(part, color=T.PROGRESS, buff=0.12)
                self.play(Create(box), run_time=0.4)
                self.play(FadeOut(box), run_time=0.3)

        def verdict(part, text, color, side=RIGHT):
            t = tag(text, color, 22)
            t.next_to(part, side, buff=0.2)
            if t.get_right()[0] > 3.6:
                t.shift(LEFT * (t.get_right()[0] - 3.55))
            return t

        with self.voiceover("f2"):
            self.play(FadeOut(q), run_time=0.2)
            v1 = verdict(g.servers, "10: fine", T.SUCCESS)
            self.play(FadeIn(v1), run_time=0.4)
            self.until(0.3)
            v2 = verdict(g.lbs, "2: fine", T.SUCCESS)
            self.play(FadeIn(v2), run_time=0.4)
            self.until(0.6)
            v3 = verdict(g.db, "only 1!", T.FAILURE)
            self.play(FadeIn(v3), kill(g.db), Wiggle(g.db), run_time=0.8)
        self.clear()


class Fix(Reel):
    def construct(self):
        h = heading("Fix: redundancy")
        main = Database(None).scale(0.9).move_to(UP * 3.0 + LEFT * 1.6)
        main.name_label = label("Main", size=24).next_to(main.body, DOWN, buff=0.12)
        main.add(main.name_label)
        standby = Database(None, color=T.SUCCESS).scale(0.9).move_to(UP * 3.0 + RIGHT * 1.6)
        standby.name_label = label("Standby", size=24, color=T.SUCCESS).next_to(standby.body, DOWN, buff=0.12)
        standby.add(standby.name_label)
        sync = DashedLine(main.body.get_right(), standby.body.get_left(), buff=0.15, color=T.SUCCESS, stroke_width=3)
        with self.voiceover("x1"):
            self.play(Write(h), FadeIn(main), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(standby), Create(sync), run_time=0.7)
            self.until(0.6)  # "the moment the main one fails"
            self.play(kill(main), Create(Cross(main.body, stroke_color=T.FAILURE, stroke_width=5)), run_time=0.6)
            self.play(Indicate(standby.body, color=T.SUCCESS), run_time=0.6)
            takes = tag("Standby takes over", T.SUCCESS, 26).move_to(UP * 1.4)
            self.play(FadeIn(takes), run_time=0.4)

        zones = VGroup(*[VGroup(RoundedRectangle(width=2.0, height=1.6, corner_radius=0.15, stroke_color=T.MUTED,
                                                 stroke_width=2),
                                label(z, size=22, color=T.MUTED)) for z in ("Zone A", "Zone B", "Zone C")])
        for z in zones:
            z[1].next_to(z[0].get_top(), DOWN, buff=0.1)
            z.add(Server(None).scale(0.45).move_to(z[0]).shift(DOWN * 0.15))
        zones.arrange(RIGHT, buff=0.3).move_to(DOWN * 0.3)
        with self.voiceover("x2"):
            self.play(FadeOut(takes), run_time=0.3)
            self.until(0.45)  # "different zones"
            self.play(LaggedStart(*[FadeIn(z, shift=UP * 0.2) for z in zones], lag_ratio=0.3), run_time=1.0)
            self.play(zones[0][0].animate.set_stroke(T.FAILURE), zones[0][2].set_status(T.FAILURE), run_time=0.5)
            self.play(Indicate(zones[1][2].body, color=T.SUCCESS), Indicate(zones[2][2].body, color=T.SUCCESS),
                      run_time=0.6)
        self.clear()


class Hidden(Reel):
    def construct(self):
        h = heading("Hidden SPOFs")
        items = VGroup(*[tag(t, T.FAILURE, 28) for t in ("One DNS provider", "One payment gateway",
                                                          "One engineer who knows it all")])
        items.arrange(DOWN, buff=0.3).move_to(UP * 3.0)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.2, 0.4, 0.65)):
                self.until(frac)
                self.play(FadeIn(items[i], shift=UP * 0.2), run_time=0.5)
        must = VGroup(tag("Login, payments: back up", T.SUCCESS, 26), tag("Report page: can wait", T.MUTED, 26))
        must.arrange(DOWN, buff=0.25).move_to(UP * 0.0)
        with self.voiceover("c1"):
            self.play(FadeIn(must[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(must[1], shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("SPOF: one part takes all down", T.FAILURE), ("Fix: redundancy", T.SUCCESS),
                          ("Spread copies apart", T.NORMAL)],
                   "Fault tolerance and circuit breakers", 22)
