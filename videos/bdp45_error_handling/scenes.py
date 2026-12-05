"""Backend Dev Playlist #45: Error handling and graceful failures (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Step, CodeBlock, label, heading, text_panel
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        trace = text_panel([("TypeError: cannot read 'price'", T.FAILURE), ("  at checkout (/srv/app/orders.js:88)", T.FG),
                            ("  at pg@8.11.3 query()", T.FG), ("  SELECT * FROM orders WHERE ...", T.FG)], T.FAILURE,
                           mono=True, size=20).move_to(UP * 3.2)
        if trace.width > 7.2:
            trace.scale_to_fit_width(7.2)
        leak = tag("leaks your internals", T.FAILURE, 26).move_to(UP * 1.6)
        srv = Server("server").scale(0.7).move_to(UP * 0.1)
        with self.voiceover("h1"):
            self.play(FadeIn(trace), run_time=0.6)
            self.until(0.35)
            self.play(FadeIn(leak, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(srv), run_time=0.3)
            self.play(srv.set_status(T.FAILURE), Wiggle(srv), run_time=0.7)
        self.clear()


class Kinds(Reel):
    def construct(self):
        h = heading("Two kinds of errors")
        et = tag("expected", T.PROGRESS, 30).move_to(UP * 3.8 + LEFT * 1.8)
        ut = tag("unexpected", T.FAILURE, 30).move_to(UP * 3.8 + RIGHT * 1.8)
        exp = VGroup(*[label(t, size=24) for t in ("invalid input: 400", "not found: 404", "out of stock: 409")])
        exp.arrange(DOWN, buff=0.3).next_to(et, DOWN, buff=0.4)
        une = VGroup(*[label(t, size=24) for t in ("a bug", "DB down")]).arrange(DOWN, buff=0.3).next_to(ut, DOWN, buff=0.4)
        five = tag("-> 500", T.FAILURE, 26).next_to(une, DOWN, buff=0.3)
        with self.voiceover("k1"):
            self.play(Write(h), FadeIn(et), run_time=0.5)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(e, shift=UP * 0.1) for e in exp], lag_ratio=0.35), run_time=1.2)
        with self.voiceover("k2"):
            self.play(FadeIn(ut), LaggedStart(*[FadeIn(u, shift=UP * 0.1) for u in une], lag_ratio=0.35), run_time=1.0)
            self.until(0.5)
            self.play(FadeIn(five), run_time=0.4)
        self.clear()


class Global(Reel):
    def construct(self):
        h = heading("One global error handler")
        code = CodeBlock('app.use((err, req, res, next) => {\n  if (err instanceof AppError)\n'
                         '    return res.status(err.status)\n      .json({ error: err.message });\n  log.error(err);\n'
                         '  res.status(500).json({\n    error: "Something went wrong" });\n});', language="javascript",
                         filename="errors.js", size=24).move_to(UP * 2.3)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.4)
            self.play(Create(m := code.mark(0, color=T.NORMAL)), run_time=0.4)
        ex = mono_tag("409  out of stock", T.PROGRESS, 24).move_to(DOWN * 0.6)
        with self.voiceover("g2"):
            self.play(ReplacementTransform(m, m2 := code.mark(1, 3, color=T.PROGRESS)), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(ex, shift=UP * 0.2), run_time=0.4)
        gen = mono_tag("500  Something went wrong", T.FAILURE, 24).move_to(DOWN * 1.4)
        with self.voiceover("g3"):
            self.play(ReplacementTransform(m2, code.mark(4, 6, color=T.FAILURE)), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(gen, shift=UP * 0.2), run_time=0.4)
        self.clear()


class Shape(Reel):
    def construct(self):
        h = heading("One error shape")
        js = CodeBlock('{\n  "error": {\n    "code": "OUT_OF_STOCK",\n    "message": "Biryani is sold out",\n'
                       '    "request_id": "r-91f"\n  }\n}', language="json", size=26).move_to(UP * 2.5)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(js.block[0]), FadeIn(js.lines[:2]), FadeIn(js.lines[5:]), run_time=0.6)
            for i, f in zip((2, 3, 4), (0.15, 0.4, 0.65)):
                self.until(f)
                self.play(FadeIn(js.lines[i], shift=RIGHT * 0.1), run_time=0.4)
        self.clear()


class Graceful(Reel):
    def construct(self):
        h = heading("Fail gracefully")
        t = tag("timeout every call: 2 s", T.NORMAL, 26).move_to(UP * 3.7)
        with self.voiceover("r1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(t, shift=UP * 0.2), run_time=0.5)
        retry = tag("retry: 100 ms, 400 ms, give up", T.PROGRESS, 24).move_to(UP * 2.8)
        rec = Step("recommendations", width=3.2, height=0.7, size=22, color=T.FAILURE).move_to(UP * 1.8 + LEFT * 1.6)
        x = Cross(rec, stroke_color=T.FAILURE, stroke_width=5).scale(0.6)
        fb = tag("show cached picks", T.SUCCESS, 24).move_to(UP * 1.8 + RIGHT * 1.9)
        cb = tag("circuit breaker: pause calls 30 s", T.PROGRESS, 24).move_to(UP * 0.6)
        with self.voiceover("r2"):
            self.play(FadeIn(retry, shift=UP * 0.2), run_time=0.5)
            self.until(0.2)
            self.play(FadeIn(rec), Create(x), run_time=0.6)
            self.play(FadeIn(fb, shift=LEFT * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(cb, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Three mistakes")
        sw = CodeBlock("try { await charge(order); }\ncatch (e) {}", language="javascript", size=26).move_to(UP * 3.4)
        items = VGroup(tag("errors swallowed silently", T.FAILURE, 24), tag("internals sent to users", T.FAILURE, 24),
                       tag("auto-retrying a payment", T.FAILURE, 24)).arrange(DOWN, buff=0.3).move_to(UP * 1.4)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(sw), run_time=0.5)
            self.play(Create(sw.mark(1, color=T.FAILURE)), run_time=0.4)
            for it, f in zip(items, (0.2, 0.5, 0.7)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.45)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Expected vs unexpected", T.PROGRESS), ("One global handler", T.NORMAL),
                          ("One error shape", T.SUCCESS), ("Degrade gracefully", T.FAILURE)], "Testing backend code", 46)
