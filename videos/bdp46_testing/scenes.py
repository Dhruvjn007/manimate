"""Backend Dev Playlist #46: Testing backend code, unit vs integration (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Step, CodeBlock, label, heading
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        fri = tag("Friday deploy", T.NORMAL, 26).move_to(UP * 3.9)
        cp = mono_tag("FLAT100", T.PROGRESS, 30).move_to(UP * 2.8)
        bad = tag("Rs 1000 off", T.FAILURE, 34).move_to(UP * 1.7)
        mon = tag("noticed Monday", T.FAILURE, 26).move_to(UP * 0.5)
        with self.voiceover("h1"):
            self.play(FadeIn(fri), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(cp), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(bad, scale=1.2), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(mon, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Unit(Reel):
    def construct(self):
        h = heading("Unit test: one piece")
        code = CodeBlock('test("FLAT100", () => {\n  expect(applyCoupon(500, "FLAT100"))\n    .toBe(400);\n});',
                         language="javascript", filename="coupon.test.js", size=26).move_to(UP * 3.0)
        with self.voiceover("u1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.5)
            self.play(Create(m := code.mark(1, color=T.NORMAL)), run_time=0.4)
        fast = VGroup(tag("3 ms", T.SUCCESS, 28), tag("no DB, no network", T.SUCCESS, 26)).arrange(RIGHT, buff=0.3)
        fast.move_to(UP * 1.0)
        with self.voiceover("u2"):
            self.play(ReplacementTransform(m, code.mark(2, color=T.SUCCESS)), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(fast, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Integration(Reel):
    def construct(self):
        h = heading("Integration test: pieces together")
        code = CodeBlock('const res = await request(app)\n  .post("/orders")\n  .send({ item: "biryani" });\n'
                         'expect(res.status).toBe(201);\nconst row = await db.orders.last();\nexpect(row.item).toBe("biryani");',
                         language="javascript", filename="orders.test.js", size=24).move_to(UP * 2.6)
        with self.voiceover("i1"):
            self.play(Write(h), FadeIn(code.block[0]), FadeIn(code.tab), FadeIn(code.lines[:3]), run_time=0.7)
            self.until(0.4)
            self.play(Create(m := code.mark(0, 2, color=T.NORMAL)), run_time=0.5)
        slow = tag("~400 ms, real DB", T.PROGRESS, 26).move_to(DOWN * 0.2)
        with self.voiceover("i2"):
            self.play(FadeIn(code.lines[3]), ReplacementTransform(m, m2 := code.mark(3, color=T.SUCCESS)), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(code.lines[4:]), ReplacementTransform(m2, code.mark(4, 5, color=T.SUCCESS)), run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(slow, shift=UP * 0.2), run_time=0.4)
        self.clear()


class Pyramid(Reel):
    def construct(self):
        h = heading("The test pyramid")
        base_y, top_y, W = 0.4, 4.0, 6.0

        def band(y0, y1, color, text):
            w0 = W * (1 - (y0 - base_y) / (top_y - base_y))
            w1 = W * (1 - (y1 - base_y) / (top_y - base_y))
            poly = Polygon([-w0 / 2, y0, 0], [w0 / 2, y0, 0], [w1 / 2, y1, 0], [-w1 / 2, y1, 0], stroke_color=color,
                           stroke_width=T.STROKE, fill_color=color, fill_opacity=0.3)
            return VGroup(poly, label(text, size=22).move_to([0, (y0 + y1) / 2, 0]))
        b1 = band(0.4, 1.6, T.SUCCESS, "unit: many, fast")
        b2 = band(1.65, 2.75, T.PROGRESS, "integration")
        b3 = band(2.8, 3.95, T.FAILURE, "e2e")
        with self.voiceover("p1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.15)
            self.play(FadeIn(b1, shift=UP * 0.2), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(b2, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(b3, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Fakes(Reel):
    def construct(self):
        h = heading("What to fake")
        pg = Step("payment gateway", width=3.2, height=0.75, size=24, color=T.MUTED).move_to(UP * 3.5 + LEFT * 1.3)
        mk = tag("mock it", T.PROGRESS, 26).next_to(pg, RIGHT, buff=0.3)
        db = Database("Postgres in Docker").scale(0.7).move_to(UP * 1.8 + LEFT * 1.3)
        db.label_side(DOWN)
        real = tag("keep it real", T.SUCCESS, 26).next_to(db.body, RIGHT, buff=0.5)
        hide = tag("fake DBs hide real bugs", T.FAILURE, 24).move_to(DOWN * 0.1)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(pg), run_time=0.5)
            self.until(0.15)
            self.play(FadeIn(mk), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(db), FadeIn(real), run_time=0.5)
            self.until(0.8)
            self.play(FadeIn(hide, shift=UP * 0.2), run_time=0.4)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Test smells")
        fl = tag("flaky: shared data, clock, order", T.FAILURE, 24).move_to(UP * 3.4)
        ign = label("team learns to ignore red", size=22, color=T.FAILURE).next_to(fl, DOWN, buff=0.15)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.1)
            self.play(FadeIn(fl, shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(ign), run_time=0.4)
        b = tag("test behaviour, not internals", T.SUCCESS, 24).move_to(UP * 1.8)
        c = tag("100% coverage, weak asserts = nothing", T.PROGRESS, 24).move_to(UP * 0.9)
        with self.voiceover("f2"):
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Unit: logic, fast", T.SUCCESS), ("Integration: pieces together", T.PROGRESS),
                          ("Keep a pyramid", T.NORMAL), ("Kill flaky tests", T.FAILURE)], "CI/CD pipeline visualized", 47)
