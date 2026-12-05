"""Backend Dev Playlist #06: What makes an API RESTful (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Step, CodeBlock, send, label, heading, text_panel
from common.reel import Reel, Table, big_text, tag

T.apply(vertical=True)
MONO = "DejaVu Sans Mono"


def mono_tag(text, color=T.NORMAL, size=26):
    t = Text(text, font=MONO, font_size=size, color=T.FG)
    box = RoundedRectangle(width=t.width + 0.45, height=t.height + 0.3, corner_radius=0.1, stroke_color=color,
                           stroke_width=2, fill_color=color, fill_opacity=0.15)
    g = VGroup(box, t.move_to(box))
    if g.width > T.STAGE_W:
        g.scale_to_fit_width(T.STAGE_W)
    return g


class Hook(Reel):
    def construct(self):
        eps = ["/getRestaurants", "/createNewRestaurant", "/deleteRestaurantById", "/restaurantUpdate2"]
        tags = VGroup(*[mono_tag(e, c, 26) for e, c in zip(eps, (T.NORMAL, T.PROGRESS, T.FAILURE, "#B07CFF"))])
        for t, y, x, r in zip(tags, (3.8, 2.8, 1.8, 0.8), (-0.6, 0.5, -0.3, 0.6), (0.04, -0.05, 0.03, -0.04)):
            t.move_to([x, y, 0]).rotate(r)
        with self.voiceover("h1"):
            for i, t in enumerate(tags):
                self.until(0.2 + 0.18 * i)
                self.play(FadeIn(t, shift=DOWN * 0.2), run_time=0.4)
        qs = VGroup(*[label("?", size=40, color=T.PROGRESS).next_to(t, RIGHT, buff=0.15) for t in tags])
        fix = big_text("REST: a few simple rules", T.SUCCESS, 36).move_to(DOWN * 0.9)
        with self.voiceover("h2"):
            self.play(LaggedStart(*[FadeIn(q, scale=1.5) for q in qs], lag_ratio=0.2), run_time=1.0)
            self.until(0.6)
            self.play(Write(fix), run_time=0.8)
        self.clear()


class Idea(Reel):
    def construct(self):
        h = heading("URLs are nouns")
        a = mono_tag("/restaurants", T.NORMAL, 34).move_to(UP * 3.2)
        al = label("the collection", size=26, color=T.MUTED).next_to(a, DOWN, buff=0.15)
        b = mono_tag("/restaurants/42", T.NORMAL, 34).move_to(UP * 1.6)
        bl = label("one restaurant", size=26, color=T.MUTED).next_to(b, DOWN, buff=0.15)
        with self.voiceover("i1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(a, shift=DOWN * 0.2), FadeIn(al), run_time=0.6)
        verbs = VGroup(*[tag(v, c, 28) for v, c in (("GET", T.SUCCESS), ("POST", T.NORMAL), ("PATCH", T.PROGRESS),
                                                     ("DELETE", T.FAILURE))]).arrange(RIGHT, buff=0.2)
        verbs.move_to(DOWN * 0.2)
        vl = label("the action = the HTTP method", size=26, color=T.PROGRESS).next_to(verbs, DOWN, buff=0.25)
        with self.voiceover("i2"):
            self.play(FadeIn(b, shift=DOWN * 0.2), FadeIn(bl), run_time=0.6)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(v, shift=UP * 0.2) for v in verbs], lag_ratio=0.2), run_time=0.9)
            self.play(FadeIn(vl), run_time=0.4)
        self.clear()


class Routes(Reel):
    def construct(self):
        h = heading("Two URLs, five methods")
        t = Table(["Request", "Means"], [("GET /restaurants", "list all"), ("POST /restaurants", "create one"),
                                             ("GET /restaurants/42", "fetch one"), ("PATCH /restaurants/42", "update it"),
                                             ("DELETE /restaurants/42", "remove it")],
                      col_w=[4.4, 2.6], row_h=0.72, size=24).move_to(UP * 2.0)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(t.rows[0]), run_time=0.6)
            for i, f in zip((1, 2, 3), (0.1, 0.4, 0.7)):
                self.until(f)
                self.play(FadeIn(t.rows[i], shift=RIGHT * 0.2), run_time=0.5)
        guess = tag("a new dev can guess it all", T.SUCCESS, 28).move_to(DOWN * 1.0)
        with self.voiceover("t2"):
            self.play(FadeIn(t.rows[4], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.2)
            self.play(FadeIn(t.rows[5], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(guess, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Express(Reel):
    def construct(self):
        h = heading("In Express")
        code = CodeBlock(
            'const r = express.Router();\n'
            'r.get("/restaurants", list);\n'
            'r.post("/restaurants", create);\n'
            'r.get("/restaurants/:id", getOne);\n'
            'r.patch("/restaurants/:id", update);\n'
            'r.delete("/restaurants/:id", remove);',
            language="javascript", filename="routes.js", size=24, max_width=7.5).move_to(UP * 2.7)
        L = code.lines
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code.block[0]), FadeIn(code.tab), run_time=0.6)
            self.play(FadeIn(L[0]), run_time=0.3)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.1) for l in L[1:]], lag_ratio=0.2), run_time=1.8)
            self.until(0.6)
            m = code.mark(1)
            self.play(Create(m), run_time=0.5)
        s201 = tag("create -> 201 Created", T.SUCCESS, 26).move_to(UP * 0.5)
        s204 = tag("delete -> 204 No Content", T.SUCCESS, 26).move_to(DOWN * 0.2)
        with self.voiceover("c2"):
            m2 = code.mark(3)
            self.play(ReplacementTransform(m, m2), run_time=0.5)
            self.until(0.35)
            m3 = code.mark(2, color=T.SUCCESS)
            self.play(ReplacementTransform(m2, m3), FadeIn(s201, shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            m4 = code.mark(5, color=T.SUCCESS)
            self.play(ReplacementTransform(m3, m4), FadeIn(s204, shift=UP * 0.2), run_time=0.5)
        fast = CodeBlock('@app.get("/restaurants/{id}")\ndef get_one(id: int): ...', language="python",
                         filename="main.py (FastAPI)", size=24).move_to(DOWN * 1.3)
        with self.voiceover("c3"):
            self.play(FadeOut(m4), FadeOut(s201), FadeOut(s204), FadeIn(fast, shift=UP * 0.2), run_time=0.7)
        self.clear()


class Rules(Reel):
    def construct(self):
        h = heading("What makes it RESTful")
        rules = ["Stateless: auth on every call", "Real status codes", "JSON representations", "Cacheable GETs",
                 "Nesting: /restaurants/42/menu"]
        steps = VGroup(*[Step(r, width=6.4, height=0.75, size=24).move_to([0, y, 0])
                         for r, y in zip(rules, (3.5, 2.5, 1.5, 0.5, -0.5))])
        with self.voiceover("r1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(steps[0]), steps[0].set_state(T.SUCCESS), run_time=0.6)
        with self.voiceover("r2"):
            for i, f in zip(range(1, 5), (0.0, 0.25, 0.5, 0.72)):
                self.until(f)
                self.play(FadeIn(steps[i]), steps[i].set_state(T.SUCCESS), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("The anti-pattern")
        p = text_panel([("POST /api", T.FAILURE), ('{"action": "deleteRestaurant",', T.FG), (' "id": 42}', T.FG)],
                       T.FAILURE, mono=True, size=26).move_to(UP * 3.0)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(p.submobjects[0]), FadeIn(p[1][0]), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(p[1][1:]), run_time=0.5)
        breaks = VGroup(tag("caches: can't cache", T.FAILURE, 26), tag("retries: safe or not?", T.FAILURE, 26),
                        tag("HTTP tools: blind", T.FAILURE, 26)).arrange(DOWN, buff=0.35).move_to(UP * 0.2)
        with self.voiceover("f2"):
            for i, b in enumerate(breaks):
                self.until(0.05 + 0.27 * i)
                self.play(FadeIn(b, shift=UP * 0.2), run_time=0.45)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Don't force it")
        ok = mono_tag("POST /orders/42/refund", T.SUCCESS, 28).move_to(UP * 3.3)
        okl = label("perfectly fine", size=26, color=T.SUCCESS).next_to(ok, DOWN, buff=0.15)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(ok, shift=DOWN * 0.2), run_time=0.6)
            self.play(FadeIn(okl), run_time=0.4)
        phone = Client(None).scale(0.8).move_to(UP * 0.5 + LEFT * 2.4)
        eps = VGroup(*[mono_tag(e, T.MUTED, 20) for e in ("/restaurants/42", "/menu", "/reviews", "/offers", "/eta")])
        eps.arrange(DOWN, buff=0.12).move_to(UP * 0.5 + RIGHT * 1.4)
        arrows = VGroup(*[Arrow(phone.body.get_right(), e.get_left(), buff=0.1, color=T.MUTED, stroke_width=2,
                                max_tip_length_to_length_ratio=0.1) for e in eps])
        nxt = tag("chatty: GraphQL is next", T.PROGRESS, 26).move_to(DOWN * 1.55)
        with self.voiceover("w2"):
            self.play(FadeIn(phone), FadeIn(eps), run_time=0.5)
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.15), run_time=1.0)
            self.play(LaggedStart(*[send(a, T.PROGRESS, 0.5) for a in arrows], lag_ratio=0.15), run_time=1.2)
            self.until(0.65)
            self.play(FadeIn(nxt, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Nouns in the URL", T.NORMAL), ("Verbs in the method", T.SUCCESS),
                          ("Real status codes", T.PROGRESS), ("No hidden state", T.NORMAL)],
                   "Designing good endpoints", 7)
