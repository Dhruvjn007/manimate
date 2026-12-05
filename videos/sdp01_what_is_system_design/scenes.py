"""System Design Playlist #01: What is system design, and why do companies ask about it?
Vertical Reel (~2 min 15 s).

Audio:    python -m common.tts videos/sdp01_what_is_system_design
Preview:  python -m common.build videos/sdp01_what_is_system_design --jobs 6
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

from manim import *  # noqa: F403

from common import theme as T
from common.components import (Client, Server, Database, Cache, LoadBalancer, Step, UserCounter,
                               connect, send, label, heading, bubble, chip)
from common.narration import NarratedScene

T.apply(vertical=True)


# ---------- helpers ----------

def person(name, color=T.NORMAL, hat=False):
    """A simple round figure (cook, counter person) with a label underneath."""
    head = Circle(radius=0.32, stroke_color=color, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    parts = VGroup(head)
    if hat:
        parts.add(RoundedRectangle(width=0.5, height=0.28, corner_radius=0.08, stroke_color=T.FG, stroke_width=2,
                                   fill_color=T.FG, fill_opacity=0.9).next_to(head, UP, buff=-0.05))
    parts.scale(1.5)
    g = VGroup(parts, label(name, size=26, color=color).next_to(parts, DOWN, buff=0.12))
    g.body = parts
    return g


def crowd(n, cols, color=T.NORMAL, r=0.07, buff=0.12):
    return VGroup(*[Dot(radius=r, color=color) for _ in range(n)]).arrange_in_grid(cols=cols, buff=buff)


def architecture():
    """Users -> load balancer -> 3 servers -> cache + database, stacked top to bottom."""
    users = VGroup(*[Client(None) for _ in range(3)]).scale(0.6).arrange(RIGHT, buff=0.7).move_to(UP * 4.0)
    lb = LoadBalancer("Load balancer").scale(0.85).move_to(UP * 2.55)
    lb.label_side(RIGHT)
    servers = VGroup(*[Server(None) for _ in range(3)]).scale(0.7).arrange(RIGHT, buff=0.75).move_to(UP * 0.85)
    s_label = label("Servers", size=22).next_to(servers, RIGHT, buff=0.2)
    cache = Cache("Cache").move_to(LEFT * 1.5 + DOWN * 1.0)
    cache.label_side(LEFT)
    db = Database("Database").scale(0.75).move_to(RIGHT * 1.5 + DOWN * 1.0)
    db.label_side(RIGHT)
    ins = VGroup(*[connect(u, lb, end_shift=RIGHT * 0.25 * (i - 1)) for i, u in enumerate(users)])
    outs = VGroup(*[Arrow(lb.body.get_bottom(), s.body.get_top(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE,
                          max_tip_length_to_length_ratio=0.2) for s in servers])
    to_cache = Arrow(servers[1].body.get_bottom(), cache.body.get_top(), buff=0.12, color=T.MUTED,
                     stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.2)
    to_db = Arrow(servers[1].body.get_bottom(), db.body.get_top(), buff=0.12, color=T.MUTED,
                  stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.2)
    g = VGroup(users, ins, lb, outs, servers, s_label, to_cache, cache, to_db, db)
    g.users, g.lb, g.servers, g.s_label, g.cache, g.db = users, lb, servers, s_label, cache, db
    g.ins, g.outs, g.to_cache, g.to_db = ins, outs, to_cache, to_db
    return g


QUESTIONS = [("Scale", T.NORMAL), ("Speed", T.SUCCESS), ("Reliability", T.PROGRESS), ("Cost", T.FAILURE)]


def question_chips():
    chips = VGroup(*[chip(q, c, size=30) for q, c in QUESTIONS])
    chips.arrange_in_grid(rows=2, cols=2, buff=(0.5, 0.35))
    return chips


class Reel(NarratedScene):
    def clear(self, run_time=0.6, keep=()):
        gone = [m for m in self.mobjects if m not in keep]
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)


# ---------- 1. Hook ----------

class Hook(Reel):
    def construct(self):
        counter = UserCounter("10").move_to(UP * 4.5)
        phones = VGroup(*[Client(None) for _ in range(3)]).scale(0.7).arrange(RIGHT, buff=0.8).move_to(UP * 2.9)
        server = Server("Your server").scale(1.2).move_to(UP * 0.35)
        server.label_side(RIGHT)
        arrows = VGroup(*[connect(p, server, end_shift=RIGHT * 0.3 * (i - 1)) for i, p in enumerate(phones)])

        with self.voiceover("h1"):
            self.play(FadeIn(counter), FadeIn(phones, lag_ratio=0.2), run_time=0.9)
            self.play(FadeIn(server), *[GrowArrow(a) for a in arrows], run_time=0.8)
            self.play(LaggedStart(*[send(a, T.SUCCESS, run_time=1.0) for a in arrows], lag_ratio=0.25))
            self.play(Indicate(server.body, color=T.SUCCESS), run_time=0.6)

        mob = crowd(64, 16, T.FAILURE).move_to(UP * 2.9)
        with self.voiceover("h2"):
            self.play(counter.to("10 lakh"), run_time=0.6)
            self.until(0.3)  # "ten lakh people"
            self.play(FadeOut(phones), FadeIn(mob, lag_ratio=0.02), run_time=1.0)
            flood = LaggedStart(*[send(arrows[i % 3], T.FAILURE, run_time=0.6) for i in range(18)], lag_ratio=0.12)
            self.play(flood, server.set_status(T.PROGRESS), run_time=2.4)
            self.until(0.8)  # "gives up"
            self.play(server.set_status(T.FAILURE), Wiggle(server, scale_value=1.08), run_time=0.8)

        code = chip("Code: fine", T.SUCCESS, size=30)
        design = chip("Design: broken", T.FAILURE, size=30)
        verdict = VGroup(code, design).arrange(RIGHT, buff=0.35).move_to(DOWN * 1.35)
        with self.voiceover("h3"):
            self.play(FadeIn(code, shift=UP * 0.2), run_time=0.5)
            self.until(0.3)  # "the design wasn't"
            self.play(FadeIn(design, shift=UP * 0.2), run_time=0.5)
            self.until(0.6)  # "system design"
            self.play(Indicate(design, color=T.FAILURE), run_time=0.7)
        self.clear()


# ---------- 2. Dhaba analogy -> real architecture ----------

class Dhaba(Reel):
    def construct(self):
        h = heading("Think: a dhaba")
        cook = person("Cook", T.NORMAL, hat=True).move_to(UP * 1.2)
        few = VGroup(*[Dot(radius=0.11, color=T.NORMAL) for _ in range(10)]).arrange_in_grid(rows=2, buff=0.25)
        few.move_to(UP * 3.3)

        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(cook), run_time=0.9)
            self.play(FadeIn(few, lag_ratio=0.1), run_time=0.8)
            self.play(few.animate.set_color(T.SUCCESS), Indicate(cook.body, color=T.SUCCESS), run_time=0.6)
            self.until(0.6)  # "a wedding of a thousand"
            big = crowd(96, 16, T.PROGRESS, r=0.06, buff=0.1).move_to(UP * 3.2)
            self.play(FadeOut(few), FadeIn(big, lag_ratio=0.01), run_time=0.8)
            self.play(cook.body.animate.set_stroke(T.FAILURE), cook[1].animate.set_color(T.FAILURE),
                      Wiggle(cook.body), run_time=0.8)

        counter = person("Counter", T.PROGRESS).move_to(UP * 2.0)
        counter[1].next_to(counter.body, RIGHT, buff=0.2)
        cooks = VGroup(*[person("Cook", T.NORMAL, hat=True) for _ in range(3)]).arrange(RIGHT, buff=0.7)
        cooks.move_to(DOWN * 0.05)
        tray = VGroup(RoundedRectangle(width=2.8, height=0.6, corner_radius=0.12, stroke_color=T.SUCCESS,
                                       stroke_width=T.STROKE, fill_color=T.SUCCESS, fill_opacity=0.15),
                      label("Food kept ready", size=22, color=T.SUCCESS))
        tray[1].move_to(tray[0])
        tray.move_to(DOWN * 1.45)
        with self.voiceover("w2"):
            self.play(big.animate.scale(0.75).move_to(UP * 3.6), FadeOut(cook), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cooks], lag_ratio=0.3), run_time=1.2)
            self.until(0.35)  # "someone at the counter"
            self.play(FadeIn(counter), run_time=0.5)
            lines = VGroup(*[Line(counter.body.get_bottom(), c.body.get_top(), buff=0.1, color=T.MUTED,
                                  stroke_width=2) for c in cooks])
            self.play(Create(lines), big.animate.set_color(T.SUCCESS), run_time=0.8)
            self.until(0.7)  # "food kept ready"
            self.play(FadeIn(tray, shift=UP * 0.2), run_time=0.6)

        a = architecture()
        with self.voiceover("w3"):
            self.clear(run_time=0.5)
            self.play(FadeIn(a.users, lag_ratio=0.2), run_time=0.6)
            self.until(0.3)  # "load balancer"
            self.play(FadeIn(a.lb), *[GrowArrow(x) for x in a.ins], run_time=0.8)
            self.play(LaggedStart(*[send(x, T.NORMAL, run_time=0.8) for x in a.ins], lag_ratio=0.2))
            self.until(0.65)  # "many servers"
            self.play(FadeIn(a.servers, lag_ratio=0.2), FadeIn(a.s_label), *[GrowArrow(x) for x in a.outs],
                      run_time=0.8)
            self.play(LaggedStart(*[send(x, T.NORMAL, run_time=0.8) for x in a.outs], lag_ratio=0.3))

        with self.voiceover("w4"):
            self.play(FadeIn(a.cache), GrowArrow(a.to_cache), run_time=0.6)
            self.play(send(a.to_cache, T.SUCCESS, run_time=0.7))
            self.play(a.cache.flash(True), run_time=0.6)
            self.until(0.55)  # "the database"
            self.play(FadeIn(a.db), GrowArrow(a.to_db), run_time=0.6)
            self.play(send(a.to_db, T.NORMAL, run_time=0.8))

        frame = SurroundingRectangle(a, buff=0.15, corner_radius=0.2, color=T.PROGRESS, stroke_width=3)
        tag = chip("= System design", T.PROGRESS, size=30).next_to(frame, DOWN, buff=0.15)
        with self.voiceover("w5"):
            self.play(Create(frame), FadeIn(tag), run_time=0.9)
            self.until(0.5)  # "how they talk to each other"
            arrows = [*a.ins, *a.outs, a.to_cache, a.to_db]
            self.play(LaggedStart(*[x.animate.set_color(T.PROGRESS) for x in arrows], lag_ratio=0.1), run_time=1.0)
        self.clear()


# ---------- 3. Four questions ----------

class Questions(Reel):
    def construct(self):
        a = architecture()
        for m in (a.lb.name_label, a.s_label, a.cache.name_label, a.db.name_label):
            m.set_opacity(0)
        a.scale(0.72).move_to(UP * 2.7)
        chips = question_chips().move_to(DOWN * 1.0)

        with self.voiceover("q1"):
            self.play(FadeIn(a), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in chips], lag_ratio=0.2), run_time=1.0)

        dim = [c.animate.set_opacity(0.3) for c in chips[1:]]
        with self.voiceover("q2"):
            self.play(*dim, Indicate(chips[0], color=T.NORMAL), run_time=0.6)
            extra = VGroup(*[Client(None) for _ in range(3)]).scale(0.4).arrange(RIGHT, buff=0.35)
            extra.next_to(a.users, UP, buff=0.12)
            self.play(FadeIn(extra, lag_ratio=0.2), run_time=0.6)
            self.until(0.55)  # "Speed"
            self.play(chips[0].animate.set_opacity(0.3), chips[1].animate.set_opacity(1), run_time=0.4)
            self.play(Succession(send(a.ins[1], T.SUCCESS, run_time=0.5), send(a.outs[1], T.SUCCESS, run_time=0.5),
                                 send(a.to_cache, T.SUCCESS, run_time=0.5)), a.cache.flash(True))

        with self.voiceover("q3"):
            self.play(chips[1].animate.set_opacity(0.3), chips[2].animate.set_opacity(1), run_time=0.4)
            self.play(a.servers[0].set_status(T.FAILURE), a.outs[0].animate.set_color(T.FAILURE), run_time=0.5)
            self.play(LaggedStart(send(a.outs[1], T.SUCCESS, run_time=0.7), send(a.outs[2], T.SUCCESS, run_time=0.7),
                                  lag_ratio=0.3))
            self.until(0.6)  # "and cost"
            self.play(chips[2].animate.set_opacity(0.3), chips[3].animate.set_opacity(1), run_time=0.4)
            self.play(LaggedStart(*[Indicate(s.body, color=T.FAILURE) for s in a.servers], lag_ratio=0.2),
                      run_time=1.0)
            self.play(*[c.animate.set_opacity(1) for c in chips], run_time=0.4)
        self.clear()


# ---------- 4. Trade-offs ----------

class Tradeoffs(Reel):
    def construct(self):
        h = heading("Every choice: a trade-off")
        fulcrum = Triangle(stroke_color=T.MUTED, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
        fulcrum.scale(0.5).move_to(UP * 0.9)
        plank = Line(LEFT * 3.2, RIGHT * 3.2, stroke_color=T.FG, stroke_width=6).next_to(fulcrum, UP, buff=0)
        seesaw = VGroup(plank)

        chips = question_chips().scale(0.85).move_to(UP * 3.2)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(chips), run_time=0.9)
            self.until(0.35)  # "can't max out all four"
            self.play(*[c.animate.scale(1.12) for c in chips], run_time=0.5)
            self.play(*[c.animate.scale(1 / 1.12).set_opacity(0.4) for c in chips], run_time=0.5)
            self.until(0.65)  # "trade-off"
            self.play(FadeOut(chips), FadeIn(fulcrum), Create(plank), run_time=0.8)

        def pans(good, bad):
            g = chip(good, T.SUCCESS, size=28).next_to(plank.get_left(), UP, buff=0.1).shift(RIGHT * 0.9)
            b = chip(bad, T.FAILURE, size=28).next_to(plank.get_right(), UP, buff=0.1).shift(LEFT * 0.9)
            return g, b

        icon1 = Cache(None).scale(0.8).move_to(DOWN * 0.9)
        icon2 = VGroup(*[Server(None) for _ in range(3)]).scale(0.5).arrange(RIGHT, buff=0.3).move_to(DOWN * 0.9)
        with self.voiceover("t2"):
            g, b = pans("Fast", "A bit stale")
            self.play(FadeIn(icon1), run_time=0.4)
            self.play(FadeIn(g, shift=DOWN * 0.3), run_time=0.4)
            self.play(VGroup(plank, g).animate.rotate(-0.12, about_point=fulcrum.get_top()), run_time=0.5)
            self.until(0.25)  # "a little old"
            b.rotate(-0.12, about_point=fulcrum.get_top())
            self.play(FadeIn(b, shift=DOWN * 0.3), run_time=0.4)
            self.play(VGroup(plank, g, b).animate.rotate(0.12, about_point=fulcrum.get_top()), run_time=0.5)
            self.until(0.55)  # "more servers"
            g2, b2 = pans("Reliable", "Costs more")
            self.play(FadeOut(g), FadeOut(b), ReplacementTransform(icon1, icon2), run_time=0.6)
            self.play(FadeIn(g2, shift=DOWN * 0.3), run_time=0.4)
            self.until(0.8)  # "cost more money"
            self.play(FadeIn(b2, shift=DOWN * 0.3), Indicate(seesaw, color=T.PROGRESS), run_time=0.7)
        self.clear()


# ---------- 5. Why interviews ----------

class Interview(Reel):
    def construct(self):
        h = heading("Why interviews ask it")
        cos = VGroup(*[chip(n, T.NORMAL, size=28) for n in ("Flipkart", "Swiggy", "Google")])
        cos.arrange(RIGHT, buff=0.3).move_to(UP * 3.8)

        with self.voiceover("i1"):
            self.play(Write(h), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cos], lag_ratio=0.3), run_time=1.2)

        b = bubble("No single right answer", T.PROGRESS, size=28).move_to(UP * 2.75)
        with self.voiceover("i2"):
            self.play(FadeIn(b, scale=0.9), run_time=0.6)
            self.until(0.55)  # "how you think"
            self.play(Indicate(b, color=T.PROGRESS), run_time=0.7)

        steps = VGroup(*[Step(t, width=5.4, height=0.72, size=28) for t in
                         ("1. Ask questions", "2. Estimate the load", "3. Sketch the blocks", "4. Explain trade-offs")])
        steps.arrange(DOWN, buff=0.22).move_to(DOWN * 0.15)
        with self.voiceover("i3"):
            for i, frac in enumerate((0.0, 0.27, 0.5, 0.75)):
                self.until(frac)
                self.play(FadeIn(steps[i], shift=UP * 0.15), run_time=0.4)
                self.play(steps[i].set_state(T.SUCCESS), run_time=0.4)

        with self.voiceover("i4"):
            self.play(LaggedStart(*[Indicate(s, color=T.SUCCESS, scale_factor=1.05) for s in steps], lag_ratio=0.2),
                      run_time=1.4)
        self.clear()


# ---------- 6. When NOT + series ----------

class Outro(Reel):
    def construct(self):
        h = heading("Don't over-engineer")
        users = chip("100 users", T.NORMAL, size=30).move_to(UP * 3.7)
        rack = VGroup(*[Server(None) for _ in range(10)]).scale(0.42).arrange_in_grid(rows=2, cols=5, buff=0.25)
        rack.move_to(UP * 2.0)
        rack_label = label("10 servers", size=24, color=T.MUTED).next_to(rack, DOWN, buff=0.15)
        one = Server("Start simple").scale(1.1).move_to(UP * 1.6)
        one.label_side(RIGHT)
        grow = label("Grow when load grows", size=28, color=T.SUCCESS).move_to(DOWN * 0.5)

        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(users), run_time=0.8)
            self.until(0.2)  # "doesn't need ten servers"
            self.play(FadeIn(rack, lag_ratio=0.05), FadeIn(rack_label), run_time=0.8)
            self.until(0.45)
            cross = Cross(VGroup(rack, rack_label), stroke_color=T.FAILURE, stroke_width=6)
            self.play(Create(cross), run_time=0.6)
            self.until(0.62)  # "start simple"
            self.play(FadeOut(VGroup(rack, rack_label, cross)), run_time=0.4)
            self.play(FadeIn(one, shift=UP * 0.2), run_time=0.6)
            self.until(0.8)  # "grow when the load demands it"
            self.play(FadeIn(grow, shift=UP * 0.2), Indicate(one.body, color=T.SUCCESS), run_time=0.7)

        self.clear(run_time=0.5)
        h2 = heading("Coming up in this series")
        blocks = VGroup(*[chip(t, T.NORMAL, size=26) for t in ("DNS", "Caching", "Load balancers", "Sharding")])
        blocks.arrange_in_grid(rows=2, cols=2, buff=(0.3, 0.3)).move_to(UP * 3.1)
        designs = VGroup(*[chip(t, T.PROGRESS, size=30) for t in ("Design UPI", "Design WhatsApp", "Design Tatkal")])
        designs.arrange(DOWN, buff=0.25).move_to(UP * 0.85)
        follow = Text("Follow for Part 2", font=T.FONT, font_size=44, color=T.SUCCESS, weight="BOLD")
        follow.move_to(DOWN * 1.3)
        with self.voiceover("r2"):
            self.play(Write(h2), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in blocks], lag_ratio=0.2), run_time=1.0)
            self.until(0.35)  # "design real systems like UPI"
            self.play(LaggedStart(*[FadeIn(d, shift=UP * 0.2) for d in designs], lag_ratio=0.35), run_time=1.6)
            self.until(0.72)  # "follow"
            self.play(FadeIn(follow, scale=0.9), run_time=0.6)
            self.play(Indicate(follow, color=T.SUCCESS), run_time=0.8)
        self.wait(0.6)
