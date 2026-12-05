"""Backend Dev Playlist #14: Blocking vs non-blocking I/O, Python asyncio (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, CodeBlock, Request, send, label, heading
from common.reel import Reel, person, big_text, tag

T.apply(vertical=True)
X0, PER_S = -3.0, 2.0
STORES = [("Amazon", T.PROGRESS), ("Flipkart", T.NORMAL), ("Myntra", "#B07CFF")]


def axis(y):
    line = Line([X0, y, 0], [X0 + 3 * PER_S, y, 0], color=T.MUTED, stroke_width=2)
    ticks = VGroup(*[VGroup(Line([X0 + i * PER_S, y - 0.08, 0], [X0 + i * PER_S, y + 0.08, 0], color=T.MUTED,
                                 stroke_width=2),
                            label(f"{i} s", size=20, color=T.MUTED).move_to([X0 + i * PER_S, y - 0.3, 0]))
                     for i in range(4)])
    return VGroup(line, ticks)


def bar(name, color, start, y):
    r = Rectangle(width=PER_S - 0.06, height=0.42, stroke_width=0, fill_color=color, fill_opacity=0.7)
    r.move_to([X0 + (start + 0.5) * PER_S, y, 0])
    return VGroup(r, label(name, size=20).move_to(r))


class Hook(Reel):
    def construct(self):
        ep = Step("/compare", width=2.4, height=0.8, size=26).move_to(UP * 3.9)
        stores = VGroup(*[Step(n, width=2.0, height=0.75, size=24, color=c) for n, c in STORES]).arrange(RIGHT, buff=0.3)
        stores.move_to(UP * 2.2)
        arrows = VGroup(*[Arrow(ep.get_bottom(), s.get_top(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.2) for s in stores])
        with self.voiceover("h1"):
            self.play(FadeIn(ep), run_time=0.4)
            self.until(0.4)
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(s)) for a, s in zip(arrows, stores)],
                                  lag_ratio=0.3), run_time=1.2)
        clock = tag("3 s", T.FAILURE, 34).move_to(UP * 0.6)
        q = big_text("Why not all at once?", T.PROGRESS, 36).move_to(DOWN * 0.6)
        with self.voiceover("h2"):
            for a in arrows:
                self.play(send(a, T.NORMAL, 0.6), run_time=0.6)
            self.play(FadeIn(clock, scale=0.8), run_time=0.4)
            self.until(0.7)
            self.play(Write(q), run_time=0.7)
        self.clear()


class Terms(Reel):
    def construct(self):
        h = heading("Blocking vs non-blocking")
        bl = tag("Blocking", T.FAILURE, 30).move_to(UP * 3.7 + LEFT * 1.8)
        p1 = person(None, T.FAILURE, size=1.0).move_to(UP * 2.4 + LEFT * 1.8)
        s1 = label("stares at the chai", size=24, color=T.FAILURE).next_to(p1, DOWN, buff=0.25)
        with self.voiceover("t1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.15)
            self.play(FadeIn(bl), FadeIn(p1), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(s1), run_time=0.4)
            self.play(Wiggle(p1), run_time=0.8)
        nb = tag("Non-blocking", T.SUCCESS, 30).move_to(UP * 3.7 + RIGHT * 1.8)
        p2 = person(None, T.SUCCESS, size=1.0).move_to(UP * 2.4 + RIGHT * 1.8)
        timer = tag("timer set", T.PROGRESS, 24).next_to(p2, DOWN, buff=0.25)
        toast = tag("makes toast", T.SUCCESS, 24).next_to(timer, DOWN, buff=0.2)
        with self.voiceover("t2"):
            self.play(FadeIn(nb), FadeIn(p2), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(timer), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(toast, shift=UP * 0.2), p2.animate.shift(RIGHT * 0.3), run_time=0.5)
        self.clear()


class SyncCode(Reel):
    def construct(self):
        h = heading("Synchronous")
        code = CodeBlock("import requests\ndef compare():\n    a = requests.get(AMAZON_URL)\n"
                         "    f = requests.get(FLIPKART_URL)\n    m = requests.get(MYNTRA_URL)\n    return a, f, m",
                         language="python", filename="sync.py", size=24).move_to(UP * 2.7)
        ax = axis(-1.6)
        bars = [bar(n, c, i, -1.05) for i, (n, c) in enumerate(STORES)]
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(code), run_time=0.7)
            self.until(0.45)
            self.play(Create(code.mark(2, 4)), run_time=0.5)
        total = tag("3 s total", T.FAILURE, 28).move_to(DOWN * 0.2)
        with self.voiceover("s2"):
            self.play(FadeIn(ax), run_time=0.3)
            for b in bars:
                self.play(GrowFromEdge(b, LEFT), run_time=0.8)
            self.play(FadeIn(total), run_time=0.4)
        self.clear()


class AsyncCode(Reel):
    def construct(self):
        h = heading("Async with asyncio")
        code = CodeBlock("# c = httpx.AsyncClient()\nasync def compare(c):\n"
                         "    return await asyncio.gather(\n        c.get(AMAZON_URL),\n"
                         "        c.get(FLIPKART_URL),\n        c.get(MYNTRA_URL))",
                         language="python", filename="async.py", size=24).move_to(UP * 2.7)
        L = code.lines
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(code.block[0]), FadeIn(code.tab), run_time=0.5)
            self.play(FadeIn(L[0]), FadeIn(L[1]), run_time=0.6)
            self.play(Create(m := code.mark(0, 1)), run_time=0.4)
        note = tag("await: pause here, loop runs others", T.PROGRESS, 24).move_to(UP * 0.4)
        with self.voiceover("a2"):
            self.play(FadeIn(L[2]), ReplacementTransform(m, m2 := code.mark(2)), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(note, shift=UP * 0.2), run_time=0.5)
        ax = axis(-1.65)
        bars = [bar(n, c, 0, -0.25 - 0.45 * i) for i, (n, c) in enumerate(STORES)]
        bars_g = VGroup(*bars)
        bars_g.shift(UP * 0.0)
        total = tag("1 s total", T.SUCCESS, 28).move_to(DOWN * 0.7 + RIGHT * 2.0)
        with self.voiceover("a3"):
            self.play(FadeOut(note), FadeIn(L[3:]), ReplacementTransform(m2, code.mark(3, 5, color=T.SUCCESS)),
                      run_time=0.6)
            self.until(0.4)
            self.play(FadeIn(ax), run_time=0.3)
            self.play(*[GrowFromEdge(b, LEFT) for b in bars], run_time=0.8)
            self.play(FadeIn(total), run_time=0.4)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("The classic mistake")
        code = CodeBlock("async def handler():\n    time.sleep(2)\n    r = requests.get(URL)", language="python",
                         filename="oops.py", size=26).move_to(UP * 3.1)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(code), run_time=0.7)
            self.until(0.5)
            self.play(Create(code.mark(1, color=T.FAILURE)), run_time=0.4)
            self.until(0.75)
            self.play(Create(code.mark(2, color=T.FAILURE)), run_time=0.4)
        loop = Circle(radius=0.75, color=T.NORMAL, stroke_width=T.STROKE).move_to(UP * 0.5 + LEFT * 1.8)
        ll = label("event loop", size=20, color=T.NORMAL).move_to(loop)
        users = VGroup(*[Request(T.NORMAL) for _ in range(5)]).arrange(DOWN, buff=0.18).move_to(UP * 0.5 + RIGHT * 1.8)
        down = tag("async all the way down", T.SUCCESS, 26).move_to(DOWN * 1.6)
        with self.voiceover("f2"):
            self.play(Create(loop), FadeIn(ll), FadeIn(users), run_time=0.6)
            self.play(loop.animate.set_color(T.FAILURE), ll.animate.set_color(T.FAILURE),
                      *[u.animate.set_color(T.FAILURE) for u in users], run_time=0.8)
            self.until(0.65)
            self.play(FadeIn(down, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("When async doesn't help")
        items = VGroup(tag("helps waiting, not CPU", T.PROGRESS, 28), tag("1 quick DB call: sync is fine", T.SUCCESS, 28),
                       tag("adds complexity", T.MUTED, 28)).arrange(DOWN, buff=0.5).move_to(UP * 2.0)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            for it, f in zip(items, (0.05, 0.4, 0.75)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Blocking: wait in line", T.FAILURE), ("Non-blocking: wait together", T.SUCCESS),
                          ("One blocking call freezes async", T.PROGRESS)], "Middleware: the request pipeline", 15)
