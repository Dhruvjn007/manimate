"""Backend Dev Playlist #16: MVC and layered architecture (vertical Reel)."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Step, CodeBlock, Request, label, heading
from common.reel import Reel, big_text, tag, varrow

T.apply(vertical=True)
LAYERS = [("Controller", "HTTP in / out", T.NORMAL), ("Service", "business rules", T.PROGRESS),
          ("Repository", "talks to the DB", T.SUCCESS)]


def stack(x=-1.0, ys=(3.5, 2.3, 1.1), db_y=-0.3, w=2.8):
    steps = VGroup(*[Step(n, width=w, height=0.8, size=26, color=c).move_to([x, y, 0])
                     for (n, _, c), y in zip(LAYERS, ys)])
    db = Database("DB").scale(0.65).move_to([x, db_y, 0])
    db.label_side(RIGHT)
    arrows = VGroup(*[varrow(a, b) for a, b in zip(list(steps), list(steps[1:]) + [db])])
    return steps, db, arrows


class Hook(Reel):
    def construct(self):
        card = RoundedRectangle(width=3.6, height=5.0, corner_radius=0.15, stroke_color=T.MUTED, stroke_width=2,
                                fill_color=T.PANEL, fill_opacity=1).move_to(UP * 2.3 + LEFT * 1.3)
        name = Text("orders.js  (400 lines)", font="DejaVu Sans Mono", font_size=22, color=T.MUTED)
        name.next_to(card, UP, buff=0.1)
        rnd = random.Random(7)
        cols = [T.NORMAL, T.PROGRESS, T.FAILURE]
        stripes = VGroup(*[RoundedRectangle(width=rnd.uniform(1.2, 3.0), height=0.13, corner_radius=0.04,
                                            stroke_width=0, fill_color=rnd.choice(cols), fill_opacity=0.8)
                           for _ in range(24)]).arrange(DOWN, buff=0.06, aligned_edge=LEFT)
        stripes.move_to(card).align_to(card, LEFT).shift(RIGHT * 0.25)
        key = VGroup(*[tag(t, c, 22) for t, c in (("HTTP", T.NORMAL), ("rules", T.PROGRESS), ("SQL", T.FAILURE))])
        key.arrange(DOWN, buff=0.25).move_to(UP * 2.3 + RIGHT * 2.3)
        with self.voiceover("h1"):
            self.play(FadeIn(card), FadeIn(name), run_time=0.5)
            self.play(LaggedStart(*[GrowFromEdge(s, LEFT) for s in stripes], lag_ratio=0.05), run_time=1.6)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(k) for k in key], lag_ratio=0.3), run_time=1.0)
        bad = VGroup(tag("can't test", T.FAILURE, 28), tag("can't reuse", T.FAILURE, 28)).arrange(RIGHT, buff=0.4)
        bad.move_to(DOWN * 0.9)
        with self.voiceover("h2"):
            self.play(FadeIn(bad[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(bad[1], shift=UP * 0.2), run_time=0.5)
        self.clear()


class MVC(Reel):
    def construct(self):
        h = heading("MVC")
        m = Step("Model: data", width=2.8, height=0.8, size=24, color=T.SUCCESS).move_to(UP * 1.3 + LEFT * 1.8)
        v = Step("View: what you see", width=3.2, height=0.8, size=24, color=T.PROGRESS).move_to(UP * 1.3 + RIGHT * 1.7)
        c = Step("Controller", width=2.8, height=0.8, size=24, color=T.NORMAL).move_to(UP * 3.3)
        a1, a2 = varrow(c, m), varrow(c, v)
        with self.voiceover("m1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.25)
            self.play(FadeIn(m), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(v), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(c), GrowArrow(a1), GrowArrow(a2), run_time=0.6)
        js = Step("View: JSON", width=3.2, height=0.8, size=24, color=T.PROGRESS).move_to(v)
        more = tag("APIs split further", T.NORMAL, 26).move_to(DOWN * 0.4)
        with self.voiceover("m2"):
            self.play(ReplacementTransform(v, js), run_time=0.7)
            self.until(0.6)
            self.play(FadeIn(more, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Layers(Reel):
    def construct(self):
        h = heading("Three layers")
        steps, db, arrows = stack()
        jobs = VGroup(*[tag(j, c, 22).next_to(s, RIGHT, buff=0.3) for (_, j, c), s in zip(LAYERS, steps)])
        for i, seg in enumerate(("l1", "l2", "l3")):
            with self.voiceover(seg):
                if i == 0:
                    self.play(Write(h), run_time=0.4)
                self.play(FadeIn(steps[i]), *([GrowArrow(arrows[i - 1])] if i else []), run_time=0.5)
                self.until(0.3)
                self.play(FadeIn(jobs[i], shift=LEFT * 0.2), run_time=0.5)
                if i == 2:
                    self.play(GrowArrow(arrows[1]), GrowArrow(arrows[2]), FadeIn(db), run_time=0.5)
                    dot = Request(T.PROGRESS).move_to(steps[0].get_top() + UP * 0.3)
                    self.play(FadeIn(dot), run_time=0.2)
                    for target in (steps[1], steps[2], db.body):
                        self.play(dot.animate.move_to(target.get_center()), run_time=0.45)
                    self.play(dot.animate.set_color(T.SUCCESS).move_to(steps[0].get_center()), run_time=0.8)
                    self.play(FadeOut(dot), run_time=0.2)
        self.clear()


class Folders(Reel):
    def construct(self):
        h = heading("As folders")
        tree = CodeBlock("src/\n├─ controllers/\n│   └─ orders.controller.js\n├─ services/\n│   └─ orders.service.js\n"
                         "├─ repositories/\n│   └─ orders.repo.js\n└─ models/\n    └─ order.js", language="text",
                         size=26).move_to(UP * 2.0)
        L = tree.lines
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(tree.block[0]), FadeIn(L[0]), run_time=0.5)
            for i, f in zip((1, 3, 5, 7), (0.25, 0.42, 0.6, 0.8)):
                self.until(f)
                self.play(FadeIn(L[i]), FadeIn(L[i + 1]), run_time=0.4)
        bug = tag("discount bug? open the service", T.PROGRESS, 26).move_to(DOWN * 1.2)
        with self.voiceover("f2"):
            self.play(Create(tree.mark(3, 4, color=T.PROGRESS)), run_time=0.5)
            self.play(FadeIn(bug, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Snippets(Reel):
    def construct(self):
        h = heading("The flow in code")
        ctrl = CodeBlock("const o = await svc.place(user, body);\nres.status(201).json(o);",
                         language="javascript", filename="orders.controller.js", size=26).move_to(UP * 3.6)
        svc = CodeBlock("if (!shop.isOpen) throw new Closed();\no.total = applyCoupon(cart, code);\n"
                        "return repo.save(o);", language="javascript", filename="orders.service.js",
                        size=26).move_to(UP * 1.5)
        repo = CodeBlock('db.query("INSERT INTO orders ...");', language="javascript",
                         filename="orders.repo.js", size=26).move_to(DOWN * 0.3)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(ctrl, shift=DOWN * 0.2), run_time=0.6)
        with self.voiceover("c2"):
            self.play(FadeIn(svc, shift=DOWN * 0.2), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(repo, shift=DOWN * 0.2), run_time=0.6)
        fake = tag("test the service with a fake repo", T.SUCCESS, 26).move_to(DOWN * 1.5)
        with self.voiceover("c3"):
            self.play(FadeIn(fake, shift=UP * 0.2), Indicate(svc), run_time=0.8)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("How it goes wrong")
        steps, db, arrows = stack(x=-1.4, ys=(3.6, 2.5, 1.4), db_y=0.0, w=2.6)
        skip = CurvedArrow(steps[0].get_right() + RIGHT * 0.05, db.body.get_right() + RIGHT * 0.1, angle=-PI / 2.2,
                           color=T.FAILURE, stroke_width=T.STROKE)
        sl = label("quick SQL", size=24, color=T.FAILURE).move_to(RIGHT * 2.3 + UP * 2.0)
        with self.voiceover("x1"):
            self.play(Write(h), FadeIn(steps), FadeIn(arrows), FadeIn(db), run_time=0.7)
            self.until(0.3)
            self.play(Create(skip), FadeIn(sl), run_time=0.8)
            self.play(steps[1].set_state(T.FAILURE), run_time=0.5)
        hollow = tag("layer that only passes calls along", T.MUTED, 24).move_to(DOWN * 1.0)
        job = tag("every layer owns a real job", T.SUCCESS, 26).move_to(DOWN * 1.7)
        with self.voiceover("x2"):
            self.play(FadeOut(skip), FadeOut(sl), steps[1].set_state(T.NORMAL), run_time=0.4)
            self.play(steps[1].animate.set_opacity(0.35), FadeIn(hollow), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(job, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Don't over-layer")
        a = tag("script / prototype: 1 file is fine", T.MUTED, 28).move_to(UP * 2.8)
        b = tag("add layers when it hurts", T.SUCCESS, 28).move_to(UP * 1.6)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Controller: HTTP", T.NORMAL), ("Service: rules", T.PROGRESS),
                          ("Repository: database", T.SUCCESS)], "SQL vs NoSQL", 17)
