"""Backend Dev Playlist #26: Authentication vs authorization (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, CodeBlock, Request, label, heading, text_panel
from common.reel import Reel, Table, person, big_text, tag, mono_tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        url = mono_tag("/orders/1001", T.NORMAL, 34).move_to(UP * 3.9)
        mine = text_panel([("Your order", T.SUCCESS), ("Biryani x2", T.FG)], T.SUCCESS, size=26).move_to(UP * 2.4)
        with self.voiceover("h1"):
            self.play(FadeIn(url), FadeIn(mine), run_time=0.6)
            self.until(0.65)
            self.play(Transform(url, mono_tag("/orders/1002", T.FAILURE, 34).move_to(url)), run_time=0.6)
        theirs = text_panel([("Someone else's order", T.FAILURE), ("Addr: 12, MG Road", T.FG), ("Ph: 98290 xxxxx", T.FG)],
                            T.FAILURE, size=26).move_to(UP * 2.2)
        chk = VGroup(tag("logged in? checked", T.SUCCESS, 24), tag("whose order? never", T.FAILURE, 24)).arrange(DOWN, buff=0.2)
        chk.move_to(UP * 0.0)
        with self.voiceover("h2"):
            self.play(ReplacementTransform(mine, theirs), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(chk[0]), run_time=0.4)
            self.until(0.75)
            self.play(FadeIn(chk[1]), run_time=0.4)
        self.clear()


class Office(Reel):
    def construct(self):
        h = heading("Think: an office")
        gate = Step("gate: show badge", width=3.6, height=0.8, size=26).move_to(UP * 3.5)
        who = tag("who are you? = authentication", T.NORMAL, 26).move_to(UP * 2.5)
        with self.voiceover("a1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(gate), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(who, shift=UP * 0.2), run_time=0.5)
        floors = VGroup(*[Step(f"floor {i}", width=1.5, height=0.7, size=22) for i in (1, 2, 3)]).arrange(RIGHT, buff=0.3)
        floors.move_to(UP * 1.2)
        what = tag("what can you do? = authorization", T.PROGRESS, 26).move_to(UP * 0.1)
        with self.voiceover("a2"):
            self.play(FadeIn(floors), run_time=0.5)
            self.play(floors[0].set_state(T.SUCCESS), floors[1].set_state(T.SUCCESS), floors[2].set_state(T.FAILURE),
                      run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(what, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Pipeline(Reel):
    def construct(self):
        h = heading("Two checks per request")
        steps = VGroup(Step("authentication", width=3.4, height=0.8, size=26, color=T.NORMAL),
                       Step("authorization", width=3.4, height=0.8, size=26, color=T.PROGRESS),
                       Step("handler", width=3.4, height=0.8, size=26, color=T.SUCCESS)).arrange(DOWN, buff=0.7)
        steps.move_to(UP * 2.3 + LEFT * 0.9)
        arrows = VGroup(*[Arrow(a.get_bottom(), b.get_top(), buff=0.08, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.3) for a, b in zip(steps[:-1], steps[1:])])
        e401 = tag("401", T.FAILURE, 28).next_to(steps[0], RIGHT, buff=0.4)
        e403 = tag("403", T.FAILURE, 28).next_to(steps[1], RIGHT, buff=0.4)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(steps[0]), run_time=0.5)
            self.until(0.35)
            self.play(Indicate(steps[0]), run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(e401, shift=LEFT * 0.2), run_time=0.4)
        note = label("401 really means: who are you?", size=24, color=T.MUTED).move_to(DOWN * 0.9)
        with self.voiceover("p2"):
            self.play(GrowArrow(arrows[0]), FadeIn(steps[1]), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(e403, shift=LEFT * 0.2), run_time=0.4)
            self.play(GrowArrow(arrows[1]), FadeIn(steps[2]), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(note), run_time=0.4)
        self.clear()


class Fix(Reel):
    def construct(self):
        h = heading("The missing line")
        code = CodeBlock('if (!req.user)\n  return res.sendStatus(401);\nconst o = await db.orders.find(id);\n'
                         'if (o.userId !== req.user.id)\n  return res.sendStatus(403);\nres.json(o);',
                         language="javascript", filename="orders.js", size=26).move_to(UP * 2.5)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.2)
            self.play(Create(m := code.mark(0, 1, color=T.NORMAL)), run_time=0.4)
            self.until(0.65)
            self.play(ReplacementTransform(m, m2 := code.mark(2, color=T.MUTED)), run_time=0.4)
        near = tag("check next to the data", T.SUCCESS, 26).move_to(DOWN * 0.6)
        with self.voiceover("c2"):
            self.play(ReplacementTransform(m2, code.mark(3, 4, color=T.SUCCESS)), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(near, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Roles(Reel):
    def construct(self):
        h = heading("Roles (RBAC)")
        t = Table(["role", "can"], [("customer", "see own orders"), ("restaurant owner", "edit own menu"),
                                    ("admin", "issue refunds")], col_w=[3.0, 3.4], row_h=0.7, size=24).move_to(UP * 2.4)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(t.rows[0]), run_time=0.5)
            for i, f in zip((1, 2, 3), (0.15, 0.35, 0.55)):
                self.until(f)
                self.play(FadeIn(t.rows[i], shift=RIGHT * 0.2), run_time=0.4)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Hiding a button isn't security")
        btn = tag("Refund", T.MUTED, 30).move_to(UP * 3.4)
        hidden = label("hidden for normal users", size=24, color=T.MUTED).next_to(btn, DOWN, buff=0.2)
        curl = mono_tag("curl -X POST /refunds/77", T.FAILURE, 24).move_to(UP * 1.6)
        srv = tag("server must check, every time", T.SUCCESS, 26).move_to(UP * 0.4)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(btn), FadeIn(hidden), run_time=0.6)
            self.play(btn.animate.set_opacity(0.25), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(curl, shift=UP * 0.2), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(srv, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Build vs buy")
        a = tag("authentication: use a proven library", T.NORMAL, 26).move_to(UP * 3.0)
        b = tag("authorization: your server code", T.PROGRESS, 26).move_to(UP * 1.9)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.1)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("AuthN: who are you? (401)", T.NORMAL), ("AuthZ: what can you do? (403)", T.PROGRESS),
                          ("Both on the server", T.SUCCESS)], "Sessions vs JWT", 27)
