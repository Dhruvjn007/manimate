"""Backend Dev Playlist #13: Node.js event loop visualized (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, CodeBlock, Request, label, heading
from common.reel import Reel, Meter, big_text, tag

T.apply(vertical=True)
PUZZLE = 'log(1);\nsetTimeout(() => log(2), 0);\nPromise.resolve().then(() => log(3));\nlog(4);'


def box(name, w, h, color):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=T.STROKE,
                         fill_color=T.PANEL, fill_opacity=0.6)
    l = label(name, size=22, color=color).next_to(r, UP, buff=0.08)
    g = VGroup(r, l)
    g.r = r
    return g


def board():
    """Call stack (left), Node APIs (top right), microtask + task queues (right), output row (bottom)."""
    stack = box("call stack", 2.0, 2.4, T.NORMAL).move_to([-2.45, 1.25, 0])
    apis = box("Node APIs (libuv)", 3.6, 0.9, T.PROGRESS).move_to([1.55, 2.0, 0])
    micro = box("microtask queue", 3.6, 0.7, T.SUCCESS).move_to([1.55, 0.6, 0])
    tasks = box("task queue", 3.6, 0.7, "#B07CFF").move_to([1.55, -0.55, 0])
    loop = CurvedArrow(tasks.r.get_bottom() + LEFT * 1.2, stack.r.get_bottom() + RIGHT * 0.3, angle=-PI / 3,
                       color=T.MUTED, stroke_width=T.STROKE)
    out_l = label("output:", size=26, color=T.MUTED).move_to([-2.6, -1.55, 0])
    g = VGroup(stack, apis, micro, tasks, loop, out_l)
    g.stack, g.apis, g.micro, g.tasks, g.loop, g.out_l = stack, apis, micro, tasks, loop, out_l
    return g


def chip(text, color, size=22):
    return tag(text, color, size)


def printed(n, i):
    return Text(str(n), font="DejaVu Sans Mono", font_size=40, color=T.SUCCESS, weight="BOLD").move_to(
        [-1.5 + 0.7 * i, -1.55, 0])


def puzzle_code():
    return CodeBlock(PUZZLE, language="javascript", size=24, max_width=7.4).move_to(UP * 4.15)


class Hook(Reel):
    def construct(self):
        code = CodeBlock(PUZZLE, language="javascript", filename="puzzle.js", size=26, max_width=7.4).move_to(UP * 3.0)
        q = big_text("What prints?", T.PROGRESS, 40).move_to(UP * 1.0)
        with self.voiceover("h1"):
            self.play(FadeIn(code.block[0]), FadeIn(code.tab), run_time=0.4)
            for i, f in enumerate((0.15, 0.35, 0.6, 0.85)):
                self.until(f)
                self.play(FadeIn(code.lines[i], shift=RIGHT * 0.1), run_time=0.4)
            self.play(Write(q), run_time=0.6)
        guess = tag("guess: 1 2 3 4", T.FAILURE, 30).move_to(DOWN * 0.2)
        real = tag("real: 1 4 3 2", T.SUCCESS, 30).move_to(DOWN * 1.1)
        with self.voiceover("h2"):
            self.play(FadeIn(guess, shift=UP * 0.2), run_time=0.5)
            self.until(0.45)
            self.play(Create(Line(guess.get_left(), guess.get_right(), color=T.FAILURE, stroke_width=5)), run_time=0.4)
            self.play(FadeIn(real, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Parts(Reel):
    def construct(self):
        h = heading("The moving parts")
        b = board()
        with self.voiceover("p1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(b.stack), run_time=0.6)
            self.play(Indicate(b.stack.r, color=T.NORMAL), run_time=0.8)
        with self.voiceover("p2"):
            self.until(0.3)
            self.play(FadeIn(b.apis), run_time=0.6)
        with self.voiceover("p3"):
            self.until(0.3)
            self.play(FadeIn(b.micro), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(b.tasks), run_time=0.5)
            self.play(Create(b.loop), run_time=0.7)
        self.clear()


class Walk(Reel):
    def construct(self):
        code = puzzle_code()
        b = board()
        self.add(code, b)
        m = code.mark(0)
        c1 = chip("log(1)", T.NORMAL).move_to(b.stack.r)
        t = chip("timer 0 ms", T.PROGRESS).move_to(b.apis.r)
        cb2 = chip("log(2)", "#B07CFF").move_to(b.tasks.r)
        with self.voiceover("w1"):
            self.play(Create(m), FadeIn(c1, shift=DOWN * 0.3), run_time=0.6)
            self.play(FadeOut(c1), FadeIn(printed(1, 0)), run_time=0.5)
            self.until(0.35)
            m2 = code.mark(1)
            self.play(ReplacementTransform(m, m2), FadeIn(t, shift=DOWN * 0.3), run_time=0.6)
            self.until(0.7)
            self.play(ReplacementTransform(t.copy(), cb2), t.animate.set_opacity(0.3), run_time=0.8)
        cb3 = chip("then: log(3)", T.SUCCESS).move_to(b.micro.r)
        with self.voiceover("w2"):
            m3 = code.mark(2)
            self.play(ReplacementTransform(m2, m3), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(cb3, shift=DOWN * 0.3), run_time=0.6)
        c4 = chip("log(4)", T.NORMAL).move_to(b.stack.r)
        empty = label("empty", size=24, color=T.MUTED).move_to(b.stack.r)
        with self.voiceover("w3"):
            m4 = code.mark(3)
            self.play(ReplacementTransform(m3, m4), FadeIn(c4, shift=DOWN * 0.3), run_time=0.5)
            self.play(FadeOut(c4), FadeIn(printed(4, 1)), run_time=0.5)
            self.until(0.6)
            self.play(FadeOut(m4), FadeIn(empty), run_time=0.4)
        self.wait(0.3)


class Drain(Reel):
    def construct(self):
        code = puzzle_code()
        b = board()
        cb2 = chip("log(2)", "#B07CFF").move_to(b.tasks.r)
        cb3 = chip("then: log(3)", T.SUCCESS).move_to(b.micro.r)
        self.add(code, b, cb2, cb3, printed(1, 0), printed(4, 1))
        rule = tag("1st: all microtasks", T.SUCCESS, 24).move_to(UP * 2.95)
        with self.voiceover("d1"):
            self.until(0.15)
            self.play(FadeIn(rule), run_time=0.4)
            self.play(cb3.animate.move_to(b.stack.r), run_time=0.7)
            self.play(FadeOut(cb3), FadeIn(printed(3, 2)), run_time=0.5)
        rule2 = tag("then: one task", "#B07CFF", 24).move_to(UP * 2.95)
        final = tag("1 4 3 2", T.SUCCESS, 34).move_to([1.4, -1.55, 0])
        with self.voiceover("d2"):
            self.play(ReplacementTransform(rule, rule2), run_time=0.4)
            self.play(cb2.animate.move_to(b.stack.r), run_time=0.7)
            self.play(FadeOut(cb2), FadeIn(printed(2, 3)), run_time=0.5)
            self.until(0.7)
            self.play(Indicate(b.loop, color=T.PROGRESS), run_time=0.7)
        self.wait(0.3)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Blocking the loop")
        code = CodeBlock('setTimeout(() => log("timer"), 0);\nconst end = Date.now() + 2000;\n'
                         'while (Date.now() < end) {}', language="javascript", filename="block.js", size=24).move_to(UP * 3.2)
        busy = Meter("stack busy", width=3.4, color=T.FAILURE).move_to(UP * 1.5 + RIGHT * 0.4)
        fires = tag("0 ms timer fires at 2000 ms", T.FAILURE, 24).move_to(UP * 0.7)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(code), run_time=0.7)
            self.until(0.35)
            self.play(Create(code.mark(2, color=T.FAILURE)), FadeIn(busy), run_time=0.5)
            self.play(busy.set(1.0), run_time=2.0, rate_func=linear)
            self.play(FadeIn(fires, shift=UP * 0.2), run_time=0.5)
        block = Step("JSON.parse(50 MB)", width=3.6, height=0.8, size=24, color=T.FAILURE).move_to(DOWN * 0.4)
        users = VGroup(*[Request(T.NORMAL) for _ in range(6)]).arrange(RIGHT, buff=0.35).move_to(DOWN * 1.4)
        with self.voiceover("f2"):
            self.play(FadeIn(block), block.set_state(T.FAILURE), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(users), run_time=0.4)
            self.play(*[u.animate.set_color(T.FAILURE) for u in users], run_time=0.8)
        self.clear()


class Offload(Reel):
    def construct(self):
        h = heading("Keep the loop free")
        loop = Circle(radius=0.9, color=T.SUCCESS, stroke_width=T.STROKE).move_to(UP * 2.8 + LEFT * 1.8)
        ll = label("event loop", size=22, color=T.SUCCESS).move_to(loop)
        w = Step("worker thread", width=2.6, height=0.85, size=24, color=T.PROGRESS).move_to(UP * 2.8 + RIGHT * 1.9)
        a = Arrow(loop.get_right(), w.get_left(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.25)
        heavy = tag("heavy CPU work", T.PROGRESS, 24).next_to(w, DOWN, buff=0.25)
        asy = tag("keep handlers async", T.SUCCESS, 28).move_to(UP * 0.6)
        with self.voiceover("x1"):
            self.play(Write(h), Create(loop), FadeIn(ll), run_time=0.6)
            self.play(Rotate(loop, 2 * PI), run_time=1.0)
            self.until(0.4)
            self.play(GrowArrow(a), FadeIn(w), FadeIn(heavy), run_time=0.7)
            self.play(FadeIn(asy, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Stack first", T.NORMAL), ("Then all microtasks", T.SUCCESS), ("Then one task, repeat", "#B07CFF"),
                          ("Never block the loop", T.FAILURE)], "Blocking vs non-blocking I/O", 14)
