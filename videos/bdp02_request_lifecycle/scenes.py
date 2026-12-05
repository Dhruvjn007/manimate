"""Backend Dev Playlist #02: Client-server and the request lifecycle (vertical Reel).
DRAFT: written but not yet rendered or visually checked."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import (Client, Server, Database, Step, Queue, LoadBalancer, send, label, heading,
                               bubble, text_panel)
from common.reel import Reel, Meter, fan, varrow, big_text, tag

T.apply(vertical=True)

CHECKS = ["Parse JSON", "Auth: who are you?", "Validate", "Business logic", "DB write"]
YS = [3.4, 2.4, 1.4, 0.4, -0.6]


def phone(scale=1.0):
    body = RoundedRectangle(width=1.5, height=2.7, corner_radius=0.22, stroke_color=T.NORMAL,
                            stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    notch = RoundedRectangle(width=0.45, height=0.1, corner_radius=0.05, stroke_width=0,
                             fill_color=T.MUTED, fill_opacity=1).next_to(body.get_top(), DOWN, buff=0.15)
    g = VGroup(body, notch).scale(scale)
    g.body = body
    return g


def checklist(x=-1.0, width=3.4):
    return VGroup(*[Step(c, width=width, height=0.75, size=24).move_to([x, y, 0]) for c, y in zip(CHECKS, YS)])


class Hook(Reel):
    def construct(self):
        p = phone(1.4).move_to(UP * 2.6)
        btn = tag("Place order", T.FAILURE, 20).move_to(p.body.get_bottom() + UP * 0.5)
        spin = Arc(radius=0.35, angle=1.5 * PI, color=T.PROGRESS, stroke_width=6).move_to(p.body)
        done = tag("Order placed", T.SUCCESS, 20).move_to(p.body)
        with self.voiceover("h1"):
            self.play(FadeIn(p), FadeIn(btn), run_time=0.5)
            self.until(0.2)
            self.play(Indicate(btn, scale_factor=0.85), run_time=0.5)
            self.play(FadeIn(spin), run_time=0.2)
            self.play(Rotate(spin, -4 * PI), run_time=2.0, rate_func=linear)
            self.until(0.85)
            self.play(ReplacementTransform(spin, done), run_time=0.5)
        q = big_text("What happened in 2 s?", T.PROGRESS, 40).move_to(DOWN * 0.8)
        with self.voiceover("h2"):
            self.play(Write(q), run_time=0.8)
        self.clear()


class Roles(Reel):
    def construct(self):
        h = heading("Who does what")
        c = Client("Client").move_to(UP * 3.1 + LEFT * 1.8)
        s = Server("Server").scale(0.8).move_to(UP * 3.0 + RIGHT * 1.8)
        cl = VGroup(tag("asks", T.NORMAL), tag("shows result", T.NORMAL)).arrange(DOWN, buff=0.2)
        cl.next_to(c, DOWN, buff=0.4)
        sl = VGroup(tag("owns the data", T.SUCCESS), tag("decides", T.SUCCESS)).arrange(DOWN, buff=0.2)
        sl.next_to(s, DOWN, buff=0.4)
        with self.voiceover("r1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(c), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in cl], lag_ratio=0.4), run_time=1.0)
        warn = tag("Never trust the client", T.FAILURE, 30).move_to(DOWN * 1.2)
        with self.voiceover("r2"):
            self.play(FadeIn(s), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in sl], lag_ratio=0.4), run_time=1.0)
            self.until(0.6)
            self.play(FadeIn(warn, scale=0.9), run_time=0.5)
            self.play(Indicate(warn, color=T.FAILURE), run_time=0.7)
        self.clear()


class Request(Reel):
    def construct(self):
        h = heading("The request")
        head = text_panel([("POST /orders HTTP/1.1", T.NORMAL), ("Authorization: Bearer eyJ...", T.FG),
                           ("Content-Type: application/json", T.MUTED)], T.NORMAL, mono=True, size=22)
        body = text_panel([('{"restaurant": "Meghana\'s",', T.PROGRESS), (' "items": ["biryani", "coke"]}', T.PROGRESS)],
                          T.PROGRESS, mono=True, size=22)
        VGroup(head, body).arrange(DOWN, buff=0.25).move_to(UP * 2.0)
        for g in (head, body):
            if g.width > T.STAGE_W:
                g.scale_to_fit_width(T.STAGE_W)
        with self.voiceover("q1"):
            self.play(Write(h), FadeIn(head[0]), run_time=0.6)
            self.until(0.2)
            self.play(FadeIn(head[1][0]), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(head[1][1:]), run_time=0.6)
        with self.voiceover("q2"):
            self.play(FadeIn(body, shift=UP * 0.2), run_time=0.7)
            self.until(0.7)
            parcel = VGroup(head, body)
            self.play(parcel.animate.scale(0.15).move_to(UP * 5.5).set_opacity(0), run_time=0.9)
        self.clear()


class Arrival(Reel):
    def construct(self):
        f = fan(1, 3, server_names=["busy", "free", "busy"])
        with self.voiceover("v1"):
            self.play(FadeIn(f.users), FadeIn(f.ins), FadeIn(f.mid), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(f.outs), FadeIn(f.servers), f.servers[0].set_status(T.PROGRESS),
                      f.servers[2].set_status(T.PROGRESS), run_time=0.7)
            self.until(0.55)
            self.play(send(f.ins[0], T.NORMAL, 0.8), run_time=0.8)
            self.play(send(f.outs[1], T.NORMAL, 0.8), Indicate(f.servers[1].body, color=T.SUCCESS), run_time=0.8)
        self.clear()
        box = RoundedRectangle(width=5.0, height=4.0, corner_radius=0.2, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                               fill_color=T.PANEL, fill_opacity=0.4).move_to(UP * 1.9)
        name = label("Server #2", size=26, color=T.MUTED).next_to(box, UP, buff=0.1).align_to(box, LEFT)
        web = Step("Web server", width=3.2, height=0.85, size=26).move_to(UP * 2.9)
        app = Step("App: orders handler", width=3.2, height=0.85, size=26).move_to(UP * 0.9)
        a = varrow(web, app)
        with self.voiceover("v2"):
            self.play(FadeIn(box), FadeIn(name), run_time=0.5)
            self.until(0.2)
            self.play(FadeIn(web), web.set_state(T.PROGRESS), run_time=0.6)
            self.until(0.55)
            self.play(GrowArrow(a), FadeIn(app), run_time=0.6)
            self.play(send(a, T.NORMAL, 0.7), app.set_state(T.PROGRESS), run_time=0.7)
        self.clear()


class Handler(Reel):
    def construct(self):
        h = heading("The handler's checklist")
        steps = checklist()
        db = Database(None).scale(0.6).move_to([2.6, YS[4], 0])
        bill = tag("Rs 420 + tax - coupon", T.PROGRESS, 20).next_to(steps[3], RIGHT, buff=0.15)
        with self.voiceover("k1"):
            self.play(Write(h), LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.1), run_time=1.0)
            self.until(0.5)
            self.play(steps[0].set_state(T.SUCCESS), run_time=0.5)
            self.until(0.75)
            self.play(steps[1].set_state(T.SUCCESS), run_time=0.5)
        with self.voiceover("k2"):
            self.play(steps[2].set_state(T.SUCCESS), run_time=0.5)
            self.until(0.5)
            self.play(steps[3].set_state(T.SUCCESS), run_time=0.5)
            self.play(FadeIn(bill), run_time=0.4)
        ok = label("confirmed", size=24, color=T.SUCCESS).next_to(db, DOWN, buff=0.1)
        arr = Arrow(steps[4].get_right(), db.body.get_left(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE,
                    max_tip_length_to_length_ratio=0.3)
        with self.voiceover("k3"):
            self.play(FadeIn(db), GrowArrow(arr), steps[4].set_state(T.PROGRESS), run_time=0.6)
            self.play(send(arr, T.NORMAL, 0.6), run_time=0.6)
            self.until(0.6)
            self.play(steps[4].set_state(T.SUCCESS), Indicate(db.body, color=T.SUCCESS), FadeIn(ok), run_time=0.7)
        self.clear()


class Response(Reel):
    def construct(self):
        h = heading("The response")
        c = Client("Phone").move_to(UP * 3.4)
        c.label_side(LEFT)
        s = Server("Server").scale(0.8).move_to(UP * 1.0)
        s.label_side(LEFT)
        a = varrow(s, c)
        res = text_panel([("HTTP/1.1 201 Created", T.SUCCESS), ('{"order_id": 9812,', T.FG),
                          (' "eta": "32 min"}', T.FG)], T.SUCCESS, mono=True, size=24).move_to(DOWN * 1.0)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(c), FadeIn(s), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(res, shift=UP * 0.2), run_time=0.7)
        placed = tag("Order placed", T.SUCCESS, 26).next_to(c.body, RIGHT, buff=0.35)
        with self.voiceover("s2"):
            self.play(GrowArrow(a), run_time=0.4)
            self.play(send(a, T.SUCCESS, 1.0), run_time=1.0)
            self.play(FadeIn(placed, scale=0.9), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("When it fails")
        steps = checklist(x=-1.6, width=3.0)
        e401 = tag("401 Unauthorized", T.FAILURE, 24).next_to(steps[1], RIGHT, buff=0.25)
        with self.voiceover("f1"):
            self.play(Write(h), LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.1), run_time=1.0)
            self.play(steps[0].set_state(T.SUCCESS), run_time=0.4)
            self.until(0.35)
            self.play(steps[1].set_state(T.FAILURE), FadeIn(e401, shift=LEFT * 0.2), run_time=0.6)
            self.until(0.75)
            self.play(steps[2:].animate.set_opacity(0.25), run_time=0.5)
        meter = Meter("wait", width=3.6).move_to(DOWN * 1.4 + RIGHT * 0.5)
        tout = tag("timeout", T.FAILURE, 24).next_to(steps[4], RIGHT, buff=0.25)
        with self.voiceover("f2"):
            self.play(FadeOut(e401), steps[2:].animate.set_opacity(1), run_time=0.4)
            self.play(*[s.set_state(T.SUCCESS) for s in steps[:4]], steps[4].set_state(T.PROGRESS), run_time=0.6)
            self.play(FadeIn(meter), run_time=0.3)
            self.play(meter.set(1.0), run_time=2.5, rate_func=linear)
            self.play(steps[4].set_state(T.FAILURE), FadeIn(tout), run_time=0.5)
        self.clear()


class Cost(Reel):
    def construct(self):
        h = heading("Where the 2 s go")
        parts = [("net", 0.3, T.MUTED), ("app", 0.4, T.NORMAL), ("database", 1.1, T.FAILURE), ("net", 0.2, T.MUTED)]
        bar = VGroup()
        for n, s, col in parts:
            r = Rectangle(width=6.8 * s / 2.0, height=0.8, stroke_color=col, stroke_width=2, fill_color=col,
                          fill_opacity=0.35)
            t = label(n, size=22)
            if t.width > r.width - 0.1:
                t.scale_to_fit_width(r.width - 0.1)
            bar.add(VGroup(r, t.move_to(r)))
        bar.arrange(RIGHT, buff=0).move_to(UP * 3.2)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bar], lag_ratio=0.3), run_time=1.4)
            self.until(0.45)
            self.play(Indicate(bar[2], color=T.FAILURE), run_time=0.8)
        q = Queue(4, "Background jobs").move_to(UP * 0.4)
        jobs = VGroup(tag("receipt email", T.PROGRESS, 24), tag("invoice PDF", T.PROGRESS, 24))
        jobs.arrange(RIGHT, buff=0.4).move_to(UP * 1.8)
        reply = tag("reply right away", T.SUCCESS, 28).move_to(DOWN * 1.2)
        with self.voiceover("c2"):
            self.until(0.15)
            self.play(LaggedStart(*[FadeIn(j, shift=DOWN * 0.2) for j in jobs], lag_ratio=0.4), run_time=0.9)
            self.until(0.55)
            self.play(FadeIn(q), run_time=0.4)
            self.play(jobs[0].animate.scale(0.3).move_to(q.cells[0]).set_opacity(0),
                      jobs[1].animate.scale(0.3).move_to(q.cells[1]).set_opacity(0), q.push(), q.push(), run_time=0.8)
            self.play(FadeIn(reply, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Client asks", T.NORMAL), ("Server decides", T.SUCCESS),
                          ("Same path every time", T.PROGRESS), ("1 request, 1 response", T.NORMAL)],
                   "HTTP deep dive", 3)
