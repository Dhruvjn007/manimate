"""Backend Dev Playlist #44: Logging, monitoring and tracing (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Database, Step, CodeBlock, label, heading, bubble
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)


def mini_chart(name, values, color, w=2.0, h=1.1, threshold=None):
    frame = Rectangle(width=w, height=h, stroke_color=T.MUTED, stroke_width=1.5)
    n = len(values)
    pts = [frame.get_corner(DL) + RIGHT * (w * i / (n - 1)) + UP * (h * v) for i, v in enumerate(values)]
    line = VMobject(color=color, stroke_width=3).set_points_as_corners(pts)
    g = VGroup(frame, line, label(name, size=20, color=color).next_to(frame, UP, buff=0.08))
    if threshold is not None:
        y = frame.get_bottom()[1] + h * threshold
        g.add(DashedLine([frame.get_left()[0], y, 0], [frame.get_right()[0], y, 0], color=T.FAILURE, stroke_width=2))
    g.line = line
    return g


class Hook(Reel):
    def construct(self):
        tw = VGroup(bubble("checkout is SO slow", T.FAILURE, 24), bubble("app stuck at payment", T.FAILURE, 24))
        tw.arrange(DOWN, buff=0.25).move_to(UP * 3.5)
        grep = mono_tag("ssh srv-14; grep ERROR app.log", T.MUTED, 22).move_to(UP * 1.9)
        clock = tag("2 hours later...", T.PROGRESS, 28).move_to(UP * 0.9)
        with self.voiceover("h1"):
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in tw], lag_ratio=0.4), run_time=0.9)
            self.until(0.4)
            self.play(FadeIn(grep), run_time=0.4)
            self.play(Indicate(grep), run_time=0.6)
            self.until(0.8)
            self.play(FadeIn(clock), run_time=0.4)
        self.clear()


class Logs(Reel):
    def construct(self):
        h = heading("1. Logs: what happened")
        bad = mono_tag("payment failed :( retrying", T.MUTED, 22).move_to(UP * 4.1)
        js = CodeBlock('{\n  "level": "error",\n  "req_id": "r-91f",\n  "user": 42,\n  "ms": 1840,\n  "msg": "payment timeout"\n}',
                       language="json", filename="structured log", size=24).move_to(UP * 1.95)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(bad), run_time=0.5)
            self.until(0.55)
            self.play(Create(Line(bad.get_left(), bad.get_right(), color=T.FAILURE, stroke_width=4)), run_time=0.3)
            self.play(FadeIn(js, shift=UP * 0.2), run_time=0.6)
        srvs = VGroup(*[Server(None).scale(0.35) for _ in range(3)]).arrange(RIGHT, buff=0.3).move_to(DOWN * 0.45 + LEFT * 1.9)
        store = Database("log store").scale(0.5).move_to(DOWN * 0.45 + RIGHT * 1.3)
        store.label_side(RIGHT)
        a = Arrow(srvs.get_right(), store.body.get_left(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE)
        q = mono_tag("user=42 AND level=error", T.SUCCESS, 22).move_to(DOWN * 1.5)
        with self.voiceover("l2"):
            self.play(Create(js.mark(1, 5, color=T.PROGRESS)), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(srvs), GrowArrow(a), FadeIn(store), run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(q, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Metrics(Reel):
    def construct(self):
        h = heading("2. Metrics: numbers over time")
        rate = mini_chart("requests / s", [0.3, 0.4, 0.5, 0.7, 0.8, 0.85, 0.9], T.NORMAL)
        errs = mini_chart("error rate", [0.05, 0.05, 0.06, 0.1, 0.3, 0.35, 0.4], T.PROGRESS)
        p99 = mini_chart("p99 latency", [0.2, 0.25, 0.3, 0.5, 0.8, 0.9, 0.95], T.FAILURE, threshold=0.6)
        VGroup(rate, errs).arrange(RIGHT, buff=0.6).move_to(UP * 3.2)
        p99.move_to(UP * 1.2)
        with self.voiceover("m1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(rate[0]), FadeIn(rate[2]), Create(rate.line), run_time=0.6)
            self.play(FadeIn(errs[0]), FadeIn(errs[2]), Create(errs.line), run_time=0.6)
            self.play(FadeIn(p99[0]), FadeIn(p99[2]), Create(p99.line), run_time=0.6)
        th = label("2 s", size=20, color=T.FAILURE).next_to(p99[3], RIGHT, buff=0.1)
        alert = tag("ALERT: p99 > 2 s", T.FAILURE, 26).move_to(DOWN * 0.4)
        with self.voiceover("m2"):
            self.until(0.5)
            self.play(Create(p99[3]), FadeIn(th), run_time=0.5)
            self.until(0.8)
            self.play(FadeIn(alert, scale=0.9), run_time=0.5)
        self.clear()


class Traces(Reel):
    def construct(self):
        h = heading("3. Traces: where the time went")
        x0, scale = -3.0, 3.0  # 1 s = 3 units
        spans = [("gateway", 0.0, 2.05, T.NORMAL), ("orders", 0.05, 2.0, T.NORMAL), ("payments", 0.15, 1.95, T.FAILURE),
                 ("db", 0.07, 0.14, T.SUCCESS)]
        bars = VGroup()
        for i, (n, a, b, c) in enumerate(spans):
            r = Rectangle(width=max((b - a) * scale, 0.25), height=0.5, stroke_width=0, fill_color=c, fill_opacity=0.6)
            r.move_to([x0 + a * scale + r.width / 2, 3.6 - i * 0.7, 0])
            t = label(n, size=20).move_to(r).align_to(r, LEFT).shift(RIGHT * 0.08) if r.width > 1 else \
                label(n, size=20).next_to(r, RIGHT, buff=0.08)
            bars.add(VGroup(r, t))
        with self.voiceover("t1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.3), run_time=1.6)
        cul = tag("payments: 1.8 s waiting on the bank", T.FAILURE, 24).move_to(UP * 0.6)
        with self.voiceover("t2"):
            self.until(0.3)
            self.play(Indicate(bars[2], color=T.FAILURE), run_time=0.8)
            self.play(FadeIn(cul, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Together(Reel):
    def construct(self):
        h = heading("Use all three")
        steps = VGroup(Step("metric alert: what", width=3.6, height=0.75, size=24, color=T.FAILURE),
                       Step("trace: where", width=3.6, height=0.75, size=24, color=T.PROGRESS),
                       Step("logs: why", width=3.6, height=0.75, size=24, color=T.NORMAL)).arrange(DOWN, buff=0.45)
        steps.move_to(UP * 2.6)
        arrows = VGroup(*[Arrow(a.get_bottom(), b.get_top(), buff=0.05, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.35) for a, b in zip(steps[:-1], steps[1:])])
        tid = mono_tag("trace_id: 7f3a91", T.SUCCESS, 24).move_to(UP * 0.5)
        otel = tag("collect with OpenTelemetry", T.SUCCESS, 24).move_to(DOWN * 0.4)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(steps[0]), run_time=0.5)
            self.until(0.2)
            self.play(GrowArrow(arrows[0]), FadeIn(steps[1]), run_time=0.5)
            self.until(0.35)
            self.play(GrowArrow(arrows[1]), FadeIn(steps[2]), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(tid), run_time=0.4)
            self.until(0.8)
            self.play(FadeIn(otel), run_time=0.4)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Avoid")
        items = VGroup(tag("logging passwords, tokens, cards", T.FAILURE, 24), tag("debug-level everything: huge bill", T.PROGRESS, 24),
                       tag("alerts nobody acts on", T.PROGRESS, 24)).arrange(DOWN, buff=0.4).move_to(UP * 2.4)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            for it, f in zip(items, (0.05, 0.4, 0.7)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.45)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Metrics: something's wrong", T.FAILURE), ("Traces: where", T.PROGRESS),
                          ("Logs: why", T.NORMAL), ("Linked by trace id", T.SUCCESS)], "Error handling", 45)
