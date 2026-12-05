"""Backend Dev Playlist #22: The N+1 query problem (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Database, Step, CodeBlock, send, label, heading, text_panel
from common.reel import Reel, big_text, tag

T.apply(vertical=True)


def counter(n, color=T.PROGRESS):
    return tag(f"queries: {n}", color, 32)


class Hook(Reel):
    def construct(self):
        lap = Client("laptop").move_to(UP * 3.3 + LEFT * 1.8)
        lt = tag("5 rows: fast", T.SUCCESS, 26).next_to(lap, DOWN, buff=0.25)
        with self.voiceover("h1"):
            self.play(FadeIn(lap), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(lt), run_time=0.4)
        prod = Client("production").move_to(UP * 3.3 + RIGHT * 1.8)
        pt = tag("50 rows: 3 s", T.FAILURE, 26).next_to(prod, DOWN, buff=0.25)
        c = counter(51, T.FAILURE).move_to(UP * 0.6)
        with self.voiceover("h2"):
            self.play(FadeIn(prod), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(pt), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(c, scale=0.8), run_time=0.5)
        self.clear()


class LoopCode(Reel):
    def construct(self):
        h = heading("Innocent-looking code")
        code = CodeBlock("rs = db.query(Restaurant).limit(50)\nfor r in rs:\n    top = r.dishes[0]",
                         language="python", filename="views.py", size=26).move_to(UP * 2.9)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(code.block[0]), FadeIn(code.tab), FadeIn(code.lines[0]), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(code.lines[1:]), run_time=0.5)
        hidden = tag("a hidden query each loop", T.FAILURE, 28).move_to(UP * 1.0)
        with self.voiceover("c2"):
            self.play(Create(code.mark(2, color=T.FAILURE)), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(hidden, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Queries(Reel):
    def construct(self):
        h = heading("1 + N queries")
        app = Step("App", width=1.8, height=0.85, size=26).move_to(UP * 3.2 + LEFT * 2.2)
        db = Database("DB").scale(0.75).move_to(UP * 3.2 + RIGHT * 2.2)
        db.shift(UP * (app.get_center()[1] - db.body.get_center()[1]))
        a = Arrow(app.get_right(), db.body.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.12)
        c = counter(1).move_to(UP * 1.5)
        with self.voiceover("q1"):
            self.play(Write(h), FadeIn(app), FadeIn(db), GrowArrow(a), run_time=0.6)
            self.play(send(a, T.NORMAL, 0.8, scale=1.6), FadeIn(c), run_time=0.8)
            self.until(0.35)
            self.play(LaggedStart(*[send(a, T.FAILURE, 0.5, scale=0.7) for _ in range(16)], lag_ratio=0.18),
                      Transform(c, counter(51, T.FAILURE).move_to(c)), run_time=2.6)
        trips = tag("51 round trips add up", T.FAILURE, 28).move_to(UP * 0.4)
        with self.voiceover("q2"):
            self.play(LaggedStart(*[send(a, T.FAILURE, 0.5, scale=0.7) for _ in range(10)], lag_ratio=0.2),
                      run_time=1.8)
            self.play(FadeIn(trips, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Fix(Reel):
    def construct(self):
        h = heading("Eager loading")
        code = CodeBlock("rs = (db.query(Restaurant)\n      .options(selectinload(\n          Restaurant.dishes))\n"
                         "      .limit(50).all())", language="python", filename="views.py", size=26).move_to(UP * 3.0)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(code), run_time=0.6)
            self.play(Create(code.mark(1, 2, color=T.SUCCESS)), run_time=0.5)
        sql = text_panel([("SELECT * FROM restaurants LIMIT 50", T.FG),
                          ("SELECT * FROM dishes", T.FG), ("  WHERE restaurant_id IN (...)", T.FG)], T.SUCCESS,
                         mono=True, size=22).move_to(UP * 0.7)
        c = counter(51, T.FAILURE).move_to(DOWN * 0.9)
        with self.voiceover("f2"):
            self.play(FadeIn(sql, shift=UP * 0.2), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(c), run_time=0.3)
            self.play(Transform(c, counter(2, T.SUCCESS).move_to(c)), run_time=0.7)
        self.clear()


class Detect(Reel):
    def construct(self):
        h = heading("Catch it early")
        log = text_panel([("SELECT ... FROM dishes WHERE id=1", T.MUTED), ("SELECT ... FROM dishes WHERE id=2", T.MUTED),
                          ("SELECT ... FROM dishes WHERE id=3", T.MUTED), ("... 48 more", T.FAILURE)], T.MUTED,
                         mono=True, size=22).move_to(UP * 2.9)
        per = tag("queries per request: 51", T.FAILURE, 26).move_to(UP * 1.1)
        grows = tag("grows with data = N+1", T.PROGRESS, 26).move_to(UP * 0.2)
        with self.voiceover("d1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(log[0]), LaggedStart(*[FadeIn(r) for r in log[1]], lag_ratio=0.3), run_time=1.4)
            self.until(0.5)
            self.play(FadeIn(per, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(grows, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Don't over-correct")
        a = tag("eager-load everything: over-fetching", T.FAILURE, 26).move_to(UP * 3.0)
        b = tag("load what the page shows", T.SUCCESS, 28).move_to(UP * 1.9)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Lazy load in a loop = N+1", T.FAILURE), ("Eager load: 2 queries", T.SUCCESS),
                          ("Watch query counts", T.PROGRESS)], "What ORMs hide from you", 23)
