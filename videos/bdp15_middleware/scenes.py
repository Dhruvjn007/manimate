"""Backend Dev Playlist #15: Middleware, the request pipeline (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, CodeBlock, Request, label, heading
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)


def code_lines(colors):
    return VGroup(*[RoundedRectangle(width=0.9, height=0.12, corner_radius=0.04, stroke_width=0, fill_color=c,
                                     fill_opacity=0.8) for c in colors]).arrange(DOWN, buff=0.08)


class Hook(Reel):
    def construct(self):
        routes = ["/orders", "/users", "/cart", "/menu", "/offers", "/reviews"]
        cards = VGroup()
        for r in routes:
            t = mono_tag(r, T.NORMAL, 22)
            cards.add(VGroup(t, code_lines([T.MUTED, T.PROGRESS, T.SUCCESS]).next_to(t, DOWN, buff=0.12)))
        cards.arrange_in_grid(rows=2, cols=3, buff=(0.35, 0.4)).move_to(UP * 3.0)
        legend = VGroup(label("log", size=20, color=T.MUTED), label("auth", size=20, color=T.PROGRESS),
                        label("limit", size=20, color=T.SUCCESS)).arrange(RIGHT, buff=0.4).next_to(cards, DOWN, buff=0.3)
        with self.voiceover("h1"):
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in cards], lag_ratio=0.15), run_time=1.4)
            self.until(0.5)
            self.play(FadeIn(legend), *[Indicate(c[1]) for c in cards], run_time=0.9)
        new = VGroup(mono_tag("/orders/:id", T.FAILURE, 24), code_lines([T.MUTED, T.SUCCESS]))
        new[1].next_to(new[0], DOWN, buff=0.12)
        new.move_to(UP * 0.0)
        leak = tag("no auth: data leak", T.FAILURE, 28).move_to(DOWN * 1.2)
        with self.voiceover("h2"):
            self.play(FadeIn(new, shift=UP * 0.2), run_time=0.6)
            self.until(0.45)
            self.play(Wiggle(new), FadeIn(leak), run_time=0.9)
        self.clear()


class Airport(Reel):
    def construct(self):
        h = heading("Think: an airport")
        names = ["check-in", "security", "boarding scan", "gate"]
        steps = VGroup(*[Step(n, width=3.0, height=0.75, size=24, color=T.SUCCESS if n == "gate" else T.NORMAL)
                         .move_to([-0.8, y, 0]) for n, y in zip(names, (3.6, 2.6, 1.6, 0.6))])
        arrows = VGroup(*[Arrow(a.get_bottom(), b.get_top(), buff=0.06, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.4) for a, b in zip(steps[:-1], steps[1:])])
        p = Request(T.PROGRESS).move_to(steps[0].get_left() + LEFT * 0.4)
        with self.voiceover("a1"):
            self.play(Write(h), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.3), FadeIn(arrows), run_time=1.4)
            self.play(FadeIn(p), run_time=0.3)
            for s in steps[:3]:
                self.play(p.animate.move_to(s.get_left() + LEFT * 0.4), s.set_state(T.SUCCESS), run_time=0.5)
        stop = tag("stopped", T.FAILURE, 24).next_to(steps[1], RIGHT, buff=0.3)
        x = Request(T.FAILURE).move_to(steps[1].get_right() + RIGHT * 0.2)
        with self.voiceover("a2"):
            self.play(FadeIn(x), FadeIn(stop), run_time=0.5)
            self.until(0.4)
            self.play(p.animate.move_to(steps[3].get_left() + LEFT * 0.4), run_time=0.6)
            self.play(Indicate(steps[3], color=T.SUCCESS), run_time=0.7)
        self.clear()


class Pipeline(Reel):
    def construct(self):
        h = heading("The middleware chain")
        names = [("logger", T.NORMAL), ("CORS", T.NORMAL), ("auth", T.PROGRESS), ("rate limit", T.NORMAL),
                 ("handler", T.SUCCESS)]
        ys = [3.7, 2.85, 2.0, 1.15, 0.3]
        steps = VGroup(*[Step(n, width=2.8, height=0.65, size=24, color=c).move_to([-0.9, y, 0])
                         for (n, c), y in zip(names, ys)])
        down = Line([-2.6, 4.2, 0], [-2.6, 0.3, 0], color=T.MUTED, stroke_width=2)
        up = Arrow([1.3, 0.3, 0], [1.3, 4.0, 0], buff=0, color=T.SUCCESS, stroke_width=T.STROKE,
                   max_tip_length_to_length_ratio=0.06)
        ul = label("response", size=22, color=T.SUCCESS).next_to(up, RIGHT, buff=0.15)
        with self.voiceover("p1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(LaggedStart(*[FadeIn(s, shift=DOWN * 0.1) for s in steps], lag_ratio=0.2), run_time=1.5)
        req = Request(T.PROGRESS).move_to([-0.9, 4.4, 0])
        with self.voiceover("p2"):
            self.play(FadeIn(req), run_time=0.3)
            for s in steps[:4]:
                self.play(req.animate.move_to(s.get_right() + RIGHT * 0.35), s.set_state(T.SUCCESS), run_time=0.6)
            self.play(req.animate.move_to(steps[4].get_right() + RIGHT * 0.35), run_time=0.5)
        timing = tag("logger: 42 ms", T.NORMAL, 24).move_to(DOWN * 0.8)
        with self.voiceover("p3"):
            self.play(GrowArrow(up), FadeIn(ul), run_time=0.6)
            self.play(req.animate.set_color(T.SUCCESS).move_to([1.3, 3.7, 0]), run_time=1.2)
            self.until(0.6)
            self.play(FadeIn(timing, shift=UP * 0.2), Indicate(steps[0]), run_time=0.7)
        self.clear()


class CodeScene(Reel):
    def construct(self):
        h = heading("In Express")
        code = CodeBlock('app.use(logger);\napp.use(cors());\napp.use(requireAuth);\napp.get("/orders", listOrders);\n'
                         'function requireAuth(req, res, next) {\n  if (!req.headers.authorization)\n'
                         '    return res.status(401).end();\n  next();\n}', language="javascript",
                         filename="app.js", size=24, max_width=7.4).move_to(UP * 2.3)
        L = code.lines
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code.block[0]), FadeIn(code.tab), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(l) for l in L[:3]], lag_ratio=0.3), run_time=1.0)
            m = code.mark(0, 2)
            self.play(Create(m), run_time=0.4)
            self.until(0.75)
            self.play(FadeIn(L[3]), ReplacementTransform(m, m2 := code.mark(3, color=T.SUCCESS)), run_time=0.5)
        with self.voiceover("c2"):
            self.play(LaggedStart(*[FadeIn(l) for l in L[4:7]], lag_ratio=0.3), FadeIn(L[8]), run_time=1.0)
            self.until(0.55)
            self.play(ReplacementTransform(m2, m3 := code.mark(5, 6, color=T.FAILURE)), run_time=0.5)
        once = tag("write once, protect every route", T.SUCCESS, 26).move_to(DOWN * 1.2)
        with self.voiceover("c3"):
            self.play(FadeIn(L[7]), ReplacementTransform(m3, code.mark(7, color=T.SUCCESS)), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(once, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Two classic bugs")
        c1 = CodeBlock('app.get("/orders", listOrders);\napp.use(requireAuth);', language="javascript",
                       filename="order matters", size=24).move_to(UP * 3.3)
        t1 = tag("/orders is unprotected", T.FAILURE, 26).move_to(UP * 2.1)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(c1), run_time=0.6)
            self.until(0.45)
            self.play(Create(c1.mark(0, color=T.FAILURE)), run_time=0.4)
            self.play(FadeIn(t1, shift=UP * 0.2), run_time=0.5)
        c2 = CodeBlock('function requireAuth(req, res, next) {\n  if (ok(req)) { /* no next() */ }\n}',
                       language="javascript", filename="forgot next()", size=24).move_to(UP * 0.5)
        spin = Arc(radius=0.3, angle=1.5 * PI, color=T.PROGRESS, stroke_width=6).move_to(DOWN * 1.0 + LEFT * 1.6)
        t2 = tag("hangs until timeout", T.FAILURE, 26).next_to(spin, RIGHT, buff=0.4)
        with self.voiceover("f2"):
            self.play(FadeIn(c2), run_time=0.5)
            self.play(Create(c2.mark(1, color=T.FAILURE)), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(spin), run_time=0.2)
            self.play(Rotate(spin, -4 * PI), FadeIn(t2), run_time=1.6, rate_func=linear)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("What goes where")
        mt = tag("middleware", T.NORMAL, 28).move_to(UP * 3.8 + LEFT * 1.8)
        ht = tag("handlers / services", T.SUCCESS, 28).move_to(UP * 3.8 + RIGHT * 1.7)
        m = VGroup(*[label(t, size=26) for t in ("logging", "auth", "CORS", "rate limits")]).arrange(DOWN, buff=0.3)
        m.next_to(mt, DOWN, buff=0.4)
        hh = VGroup(*[label(t, size=26) for t in ("coupon valid?", "order rules", "pricing")]).arrange(DOWN, buff=0.3)
        hh.next_to(ht, DOWN, buff=0.4)
        fast = tag("runs on every request: keep it fast", T.PROGRESS, 26).move_to(UP * 0.2)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(mt), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(x) for x in m], lag_ratio=0.3), run_time=1.0)
            self.until(0.3)
            self.play(FadeIn(ht), LaggedStart(*[FadeIn(x) for x in hh], lag_ratio=0.3), run_time=1.2)
            self.until(0.75)
            self.play(FadeIn(fast, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("A chain of small functions", T.NORMAL), ("Each can stop or pass", T.PROGRESS),
                          ("Order matters", T.FAILURE)], "MVC and layered architecture", 16)
