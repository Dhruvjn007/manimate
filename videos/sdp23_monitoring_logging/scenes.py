"""System Design Playlist #23: Monitoring and logging (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, send, label, heading, bubble, text_panel
from common.reel import Reel, Meter, varrow, big_text, tag

T.apply(vertical=True)


def chart(name, values, color, w=3.2, h=1.5, threshold=None):
    """A small panel with a sparkline. values in 0..1."""
    frame = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=T.MUTED, stroke_width=1.5,
                             fill_color=T.PANEL, fill_opacity=1)
    title = label(name, size=22, color=color).next_to(frame.get_corner(UL), DR, buff=0.1)
    x0, x1 = frame.get_left()[0] + 0.2, frame.get_right()[0] - 0.2
    y0, y1 = frame.get_bottom()[1] + 0.15, frame.get_top()[1] - 0.45
    pts = [np.array([x0 + (x1 - x0) * i / (len(values) - 1), y0 + (y1 - y0) * v, 0]) for i, v in enumerate(values)]
    line = VMobject(stroke_color=color, stroke_width=3).set_points_as_corners(pts)
    g = VGroup(frame, title, line)
    g.frame, g.line = frame, line
    if threshold is not None:
        ty = y0 + (y1 - y0) * threshold
        g.th = DashedLine([x0, ty, 0], [x1, ty, 0], color=T.FAILURE, stroke_width=2, dash_length=0.08)
        g.add(g.th)
    return g


class Hook(Reel):
    def construct(self):
        clock = tag("Saturday · 9:40 PM", T.MUTED, 28).move_to(UP * 4.3)
        pay = Server("Payments").scale(1.0).move_to(UP * 2.6)
        pay.label_side(RIGHT)
        fail = Meter("Failing", width=2.8, frac=0.0, color=T.FAILURE).move_to(UP * 0.9 + RIGHT * 0.3)
        with self.voiceover("h1"):
            self.play(FadeIn(clock), FadeIn(pay), FadeIn(fail), run_time=0.6)
            self.play(fail.set(0.1), pay.set_status(T.PROGRESS), run_time=1.2)
            self.until(0.6)
            q = big_text("Who notices?", T.PROGRESS, 36).move_to(DOWN * 0.3)
            self.play(Write(q), run_time=0.7)
        tweets = VGroup(bubble("@app payment failed AGAIN", T.FAILURE, 22), bubble("money cut, order not placed!", T.FAILURE, 22))
        tweets.arrange(DOWN, buff=0.2).move_to(DOWN * 0.6)
        with self.voiceover("h2"):
            self.play(FadeOut(q), LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in tweets], lag_ratio=0.4), run_time=1.2)
        self.clear()


class Metrics(Reel):
    def construct(self):
        h = heading("Metrics dashboard")
        vals = {
            "Traffic": ([0.3, 0.4, 0.35, 0.5, 0.55, 0.5, 0.6, 0.65], T.NORMAL),
            "Errors": ([0.05, 0.05, 0.06, 0.05, 0.07, 0.06, 0.05, 0.06], T.FAILURE),
            "Latency": ([0.3, 0.32, 0.3, 0.35, 0.33, 0.31, 0.34, 0.33], T.PROGRESS),
            "Saturation": ([0.4, 0.45, 0.5, 0.48, 0.55, 0.6, 0.58, 0.62], T.SUCCESS),
        }
        charts = VGroup(*[chart(n, v, c) for n, (v, c) in vals.items()]).arrange_in_grid(rows=2, cols=2, buff=0.25)
        charts.move_to(UP * 2.6)
        with self.voiceover("m1"):
            self.play(Write(h), run_time=0.5)
            self.play(FadeIn(charts[0].frame), FadeIn(charts[0][1]), Create(charts[0].line), run_time=1.0)
        with self.voiceover("m2"):
            for i, frac in enumerate((0.05, 0.35, 0.55, 0.75)):
                self.until(frac)
                c = charts[i]
                if i == 0:
                    self.play(Indicate(c[1]), run_time=0.4)
                else:
                    self.play(FadeIn(c.frame), FadeIn(c[1]), Create(c.line), run_time=0.6)
        self.wait(0.2)


class Alert(Reel):
    def construct(self):
        errs = chart("Errors", [0.05, 0.06, 0.05, 0.07, 0.3, 0.6, 0.75, 0.8], T.FAILURE, w=6.4, h=2.6, threshold=0.25)
        errs.move_to(UP * 3.0)
        th_l = label("alert at 2%", size=22, color=T.FAILURE).next_to(errs.th, UP, buff=0.05).align_to(errs.th, LEFT)
        phone = Client("On-call engineer").scale(1.0).move_to(UP * 0.4 + LEFT * 1.2)
        phone.label_side(RIGHT)
        with self.voiceover("a1"):
            self.play(FadeIn(errs.frame), FadeIn(errs[1]), run_time=0.4)
            self.play(Create(errs.th), FadeIn(th_l), run_time=0.5)
            self.play(Create(errs.line), run_time=1.8, rate_func=linear)
            self.until(0.55)  # "phone rings"
            self.play(FadeIn(phone), run_time=0.3)
            ring = tag("PAGED · 2:00 AM", T.FAILURE, 26).move_to(DOWN * 1.0)
            self.play(Wiggle(phone, scale_value=1.15, rotation_angle=0.08 * TAU), FadeIn(ring), run_time=1.0)
        self.clear()


class Logs(Reel):
    def construct(self):
        h = heading("Logs: what happened")
        lines = text_panel([("21:40:03 INFO  order 991 placed", T.FG),
                            ("21:40:04 ERROR pay user=42 timeout", T.FAILURE),
                            ("21:40:04 ERROR pay user=77 timeout", T.FAILURE),
                            ("21:40:05 WARN  bank API slow 3s", T.PROGRESS)], mono=True, size=20, width=6.6)
        lines.move_to(UP * 3.0)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(lines[0]), run_time=0.6)
            self.until(0.3)
            for row in lines[1]:
                self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.4)

        servers = VGroup(*[Server(None) for _ in range(4)]).scale(0.55).arrange(RIGHT, buff=0.5).move_to(UP * 0.9)
        store = Database(None).scale(0.7).move_to(DOWN * 1.0)
        store.name_label = label("One searchable place", size=24).next_to(store.body, RIGHT, buff=0.2)
        store.add(store.name_label)
        ships = VGroup(*[varrow(s, store, start=s.body.get_bottom(), end=store.body.get_top()) for s in servers])
        with self.voiceover("l2"):
            self.play(FadeIn(servers), run_time=0.4)
            self.play(FadeIn(store), *[GrowArrow(a) for a in ships], run_time=0.6)
            self.play(*[send(a, T.PROGRESS, run_time=0.8) for a in ships])
            self.play(*[send(a, T.PROGRESS, run_time=0.8) for a in ships])
        self.clear()


class Trace(Reel):
    def construct(self):
        h = heading("Tracing: where it was slow")
        rid = tag("request id: 7f3a", T.PROGRESS, 24).move_to(UP * 4.0)
        steps = [("API", 0.0, 0.4, T.NORMAL), ("Orders", 0.4, 1.2, T.NORMAL), ("Payments", 1.2, 4.6, T.FAILURE),
                 ("Notify", 4.6, 5.0, T.NORMAL)]
        x0 = -2.0
        bars = VGroup()
        for i, (n, a, b, c) in enumerate(steps):
            y = 3.1 - i * 0.65
            name = label(n, size=24).move_to([-2.9, y, 0])
            bar = Rectangle(width=max(b - a, 0.08), height=0.4, stroke_width=0, fill_color=c, fill_opacity=0.8)
            bar.move_to([x0 + (a + b) / 2, y, 0])
            bars.add(VGroup(name, bar))
        slow = tag("Payments: 3.4 s ← the culprit", T.FAILURE, 24).move_to(UP * 0.2)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(rid), run_time=0.6)
            self.until(0.35)
            for b in bars:
                self.play(FadeIn(b[0]), GrowFromEdge(b[1], LEFT), run_time=0.45)
            self.until(0.75)
            self.play(FadeIn(slow), Indicate(bars[2][1], color=T.FAILURE), run_time=0.8)
        goal = VGroup(tag("Before users notice", T.SUCCESS, 26), tag("Cause in minutes", T.SUCCESS, 26))
        goal.arrange(DOWN, buff=0.2).move_to(DOWN * 1.1)
        with self.voiceover("w1"):
            self.play(LaggedStart(*[FadeIn(g, shift=UP * 0.2) for g in goal], lag_ratio=0.5), run_time=1.0)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Metrics: something's wrong", T.NORMAL), ("Logs: what happened", T.PROGRESS),
                          ("Traces: where", T.FAILURE)],
                   "Idempotency: no double charges", 24)
