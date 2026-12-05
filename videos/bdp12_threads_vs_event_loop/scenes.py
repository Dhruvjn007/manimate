"""Backend Dev Playlist #12: Threads vs event loop (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Database, Step, Request, send, label, heading
from common.reel import Reel, Meter, person, big_text, tag

T.apply(vertical=True)


def row_arrow(a, b, color=T.MUTED):
    return Arrow(a.get_right(), b.get_left(), buff=0.12, color=color, stroke_width=T.STROKE,
                 max_tip_length_to_length_ratio=0.25)


class Hook(Reel):
    def construct(self):
        reqs = VGroup(*[Request(T.NORMAL, i) for i in (1, 2, 3)]).arrange(RIGHT, buff=0.6).move_to(UP * 4.0 + LEFT * 1.0)
        srv = Server("Server").move_to(UP * 2.0 + LEFT * 1.0)
        db = Database("DB").scale(0.8).move_to(UP * 2.0 + RIGHT * 2.3)
        a = Arrow(srv.body.get_right(), db.body.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.15)
        with self.voiceover("h1"):
            self.play(FadeIn(reqs), FadeIn(srv), FadeIn(db), run_time=0.6)
            self.until(0.3)
            reqs[0].set_z_index(3)
            self.play(reqs[0].animate.move_to(srv.body.get_top() + DOWN * 0.3).scale(0.8), run_time=0.6)
            self.until(0.65)
            self.play(GrowArrow(a), run_time=0.3)
            self.play(send(a, T.NORMAL, 0.8), run_time=0.8)
        idle = tag("200 ms doing nothing", T.PROGRESS, 26).move_to(UP * 0.3)
        q = label("waiting in line", size=24, color=T.FAILURE).next_to(reqs[1:], UP, buff=0.15)
        with self.voiceover("h2"):
            self.play(srv.set_status(T.PROGRESS), FadeIn(idle), run_time=0.6)
            self.until(0.5)
            self.play(reqs[1:].animate.set_color(T.FAILURE), FadeIn(q), run_time=0.5)
            self.play(Wiggle(reqs[1]), Wiggle(reqs[2]), run_time=0.8)
        self.clear()


class Waiting(Reel):
    def construct(self):
        h = heading("Requests mostly wait")
        parts = [("CPU", 0.25, T.SUCCESS), ("waiting on DB", 2.6, T.PROGRESS), ("CPU", 0.25, T.SUCCESS),
                 ("waiting on API", 1.8, T.PROGRESS), ("CPU", 0.2, T.SUCCESS)]
        total = sum(p[1] for p in parts)
        bar = VGroup()
        for n, w, c in parts:
            r = Rectangle(width=6.8 * w / total, height=0.8, stroke_color=c, stroke_width=1.5, fill_color=c,
                          fill_opacity=0.4)
            g = VGroup(r)
            if w > 1:
                g.add(label(n, size=22).move_to(r))
            bar.add(g)
        bar.arrange(RIGHT, buff=0).move_to(UP * 2.8)
        bl = label("one request's time", size=24, color=T.MUTED).next_to(bar, UP, buff=0.15)
        cpu = label("green = actual work", size=22, color=T.SUCCESS).next_to(bar, DOWN, buff=0.2)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(bl), run_time=0.5)
            self.until(0.3)
            self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bar], lag_ratio=0.4), run_time=2.0)
            self.play(FadeIn(cpu), run_time=0.4)
        q = big_text("What happens while it waits?", T.PROGRESS, 34).move_to(UP * 0.4)
        with self.voiceover("w2"):
            self.play(Write(q), run_time=0.9)
        self.clear()


class Threads(Reel):
    def construct(self):
        h = heading("Threads: a waiter per table")
        db = Database("DB").scale(0.7).move_to(UP * 2.3 + RIGHT * 2.7)
        rows = VGroup()
        for i, y in enumerate((3.6, 2.75, 1.9, 1.05)):
            r = Request(T.NORMAL, i + 1).move_to([-3.0, y, 0])
            w = person(None, T.NORMAL, size=0.55).move_to([-0.6, y, 0])
            a1 = row_arrow(r, w.body)
            a2 = Arrow(w.body.get_right(), db.body.get_left(), buff=0.12, color=T.MUTED, stroke_width=2,
                       max_tip_length_to_length_ratio=0.1)
            g = VGroup(r, a1, w, a2)
            g.w, g.a2 = w, a2
            rows.add(g)
        wl = label("thread", size=22, color=T.MUTED).next_to(rows[0].w, UP, buff=0.1)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(db), run_time=0.5)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.2), FadeIn(wl), run_time=1.2)
            self.until(0.7)
            self.play(*[send(r.a2, T.NORMAL, 0.7) for r in rows], run_time=0.7)
            self.play(*[r.w.body.animate.set_color(T.PROGRESS) for r in rows], run_time=0.4)
        mem = Meter("memory", width=3.4).move_to(DOWN * 0.1 + RIGHT * 0.4)
        mb = tag("~1 MB per thread", T.PROGRESS, 24).move_to(DOWN * 0.9)
        with self.voiceover("t2"):
            self.play(FadeIn(mem), run_time=0.3)
            self.play(mem.set(0.3), run_time=0.6)
            self.until(0.45)
            self.play(FadeIn(mb, shift=UP * 0.2), run_time=0.5)
        tk = tag("10,000 threads, mostly idle", T.FAILURE, 26).move_to(DOWN * 1.65)
        with self.voiceover("t3"):
            self.play(mem.set(0.95), FadeIn(tk, shift=UP * 0.2), run_time=1.2)
        self.clear()


class EventLoop(Reel):
    def construct(self):
        h = heading("Event loop: one busy waiter")
        loop = Circle(radius=1.1, color=T.NORMAL, stroke_width=T.STROKE).move_to(UP * 2.3 + LEFT * 1.3)
        ll = label("event loop", size=22, color=T.NORMAL).move_to(loop)
        waiter = Dot(radius=0.16, color=T.PROGRESS).move_to(loop.point_from_proportion(0))
        kitchen = Step("OS (kitchen)", width=2.2, height=0.9, size=22, color=T.PROGRESS).move_to(UP * 2.3 + RIGHT * 2.3)
        to_k = Arrow(loop.get_right() + UP * 0.25, kitchen.get_left() + UP * 0.25, buff=0.1, color=T.MUTED,
                     stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.25)
        from_k = Arrow(kitchen.get_left() + DOWN * 0.25, loop.get_right() + DOWN * 0.25, buff=0.1, color=T.MUTED,
                       stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.25)
        tables = VGroup(*[Request(T.NORMAL, i) for i in range(1, 5)]).arrange(RIGHT, buff=0.5).move_to(UP * 0.5 + LEFT * 1.3)
        with self.voiceover("e1"):
            self.play(Write(h), Create(loop), FadeIn(ll), FadeIn(waiter), FadeIn(tables), run_time=0.8)
            self.play(FadeIn(kitchen), GrowArrow(to_k), run_time=0.5)
            self.until(0.35)
            for _ in range(3):
                self.play(MoveAlongPath(waiter, loop), send(to_k, T.NORMAL, 0.9), run_time=1.0, rate_func=linear)
        with self.voiceover("e2"):
            self.play(GrowArrow(from_k), run_time=0.4)
            self.until(0.15)
            self.play(send(from_k, T.SUCCESS, 0.8), Flash(kitchen, color=T.SUCCESS), run_time=0.8)
            self.play(MoveAlongPath(waiter, loop), tables[1].animate.set_color(T.SUCCESS), run_time=1.0, rate_func=linear)
            self.play(send(from_k, T.SUCCESS, 0.8), MoveAlongPath(waiter, loop), tables[3].animate.set_color(T.SUCCESS),
                      run_time=1.0, rate_func=linear)
        one = tag("1 thread, thousands of connections", T.SUCCESS, 26).move_to(DOWN * 0.7)
        who = VGroup(tag("Node.js", T.NORMAL, 24), tag("nginx", T.NORMAL, 24)).arrange(RIGHT, buff=0.3).move_to(DOWN * 1.45)
        with self.voiceover("e3"):
            self.play(FadeIn(one, shift=UP * 0.2), MoveAlongPath(waiter, loop), run_time=1.0, rate_func=linear)
            self.until(0.55)
            self.play(FadeIn(who, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Failure modes")
        loop = Circle(radius=0.85, color=T.NORMAL, stroke_width=T.STROKE).move_to(UP * 3.0 + LEFT * 1.6)
        waiter = Dot(radius=0.14, color=T.PROGRESS).move_to(loop.point_from_proportion(0))
        tables = VGroup(*[Request(T.NORMAL) for _ in range(5)]).arrange(DOWN, buff=0.22).move_to(UP * 3.0 + RIGHT * 2.2)
        cook = tag("resize image: 2 s", T.FAILURE, 24).next_to(loop, DOWN, buff=0.2)
        with self.voiceover("f1"):
            self.play(Write(h), Create(loop), FadeIn(waiter), FadeIn(tables), run_time=0.6)
            self.play(MoveAlongPath(waiter, loop), run_time=0.8, rate_func=linear)
            self.until(0.3)
            self.play(FadeIn(cook, scale=0.8), waiter.animate.set_color(T.FAILURE), loop.animate.set_color(T.FAILURE),
                      run_time=0.5)
            self.play(*[t.animate.set_color(T.FAILURE) for t in tables], run_time=0.8)
        db = Database("DB").scale(0.6).move_to(DOWN * 0.3 + RIGHT * 2.6)
        pool = VGroup(*[person(None, T.PROGRESS, size=0.45) for _ in range(4)]).arrange(RIGHT, buff=0.25)
        pool.move_to(DOWN * 0.3 + LEFT * 0.6)
        pl = label("thread pool: all stuck", size=22, color=T.PROGRESS).next_to(pool, UP, buff=0.15)
        nr = Request(T.NORMAL).move_to(DOWN * 0.3 + LEFT * 3.2)
        refused = tag("503: refused", T.FAILURE, 24).move_to(DOWN * 1.4 + LEFT * 1.2)
        with self.voiceover("f2"):
            self.play(FadeIn(db), FadeIn(pool), FadeIn(pl), run_time=0.6)
            self.until(0.45)
            self.play(FadeIn(nr), run_time=0.3)
            self.play(nr.animate.shift(RIGHT * 0.8), run_time=0.4)
            self.play(nr.animate.set_color(T.FAILURE).shift(DOWN * 0.5), FadeIn(refused), run_time=0.5)
        self.clear()


class Choose(Reel):
    def construct(self):
        h = heading("Which one?")
        rows = [("many slow I/O connections", "event loop", T.NORMAL, 3.3),
                ("heavy CPU work", "threads / processes", T.PROGRESS, 2.0),
                ("Go, Java virtual threads", "both", T.SUCCESS, 0.7)]
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            for (need, pick, c, y), f in zip(rows, (0.05, 0.3, 0.55)):
                n = label(need, size=26).move_to([0, y + 0.3, 0])
                p = tag(pick, c, 28).move_to([0, y - 0.3, 0])
                self.until(f)
                self.play(FadeIn(n), run_time=0.4)
                self.play(FadeIn(p, shift=UP * 0.2), run_time=0.4)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Requests mostly wait", T.PROGRESS), ("Threads: wait in parallel", T.NORMAL),
                          ("Event loop: never wait", T.SUCCESS)], "Node.js event loop visualized", 13)
