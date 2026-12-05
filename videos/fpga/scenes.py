"""FPGAs: hardware you can rewrite (~6 min).

Audio:    python -m common.tts videos/fpga
Preview:  python -m common.build videos/fpga
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

from manim import *  # noqa: F403

from common import theme as T
from common.components import (Server, Database, Queue, Step, Chip, CDN, Document, Request, ToolCard,
                               connect, send, label, heading, chip, text_panel)
from common.narration import NarratedScene

T.apply()


# ---------- helpers ----------

class Scene_(NarratedScene):
    def clear(self, run_time=0.6, keep=()):
        gone = [m for m in self.mobjects if m not in keep]
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)


def arrow(a, b, color=T.MUTED):
    return Arrow(a, b, buff=0, color=color, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.12)


def swap_text(old, text, color=T.FG, size=None):
    """Animation: replace a Text's content in place."""
    new = Text(text, font=T.FONT, font_size=size or old.font_size, color=color).move_to(old)
    return Transform(old, new)


def chef():
    head = Circle(radius=0.32, stroke_color=T.FG, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    hat = VGroup(Rectangle(width=0.46, height=0.22),
                 *[Circle(radius=0.15).shift(RIGHT * dx + UP * 0.2) for dx in (-0.16, 0, 0.16)])
    hat.set_stroke(T.FG, 2).set_fill(T.FG, opacity=1).next_to(head, UP, buff=-0.02)
    body = RoundedRectangle(width=0.9, height=0.7, corner_radius=0.2, stroke_color=T.FG, stroke_width=T.STROKE,
                            fill_color=T.PANEL, fill_opacity=1).next_to(head, DOWN, buff=0.05)
    return VGroup(body, head, hat)


def conveyor(width=3.2):
    belt = RoundedRectangle(width=width, height=0.28, corner_radius=0.14, stroke_color=T.FG,
                            stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    rollers = VGroup(*[Circle(radius=0.07, stroke_color=T.MUTED, stroke_width=2)
                       for _ in range(6)]).arrange(RIGHT, buff=(width - 0.84) / 5 - 0.0).move_to(belt)
    return VGroup(belt, rollers)


def brick(color):
    b = Rectangle(width=0.62, height=0.38, stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=0.6)
    studs = VGroup(*[Rectangle(width=0.16, height=0.09, stroke_width=0, fill_color=color, fill_opacity=1)
                     for _ in range(2)]).arrange(RIGHT, buff=0.12).next_to(b, UP, buff=0)
    return VGroup(b, studs)


def flipflop(name="FF"):
    s = Step(name, width=0.95, height=0.95)
    tri = Polygon([-0.12, 0, 0], [0.12, 0, 0], [0, 0.16, 0], stroke_color=T.FG, stroke_width=2)
    tri.move_to(s.box.get_bottom() + UP * 0.12)
    s.add(tri)
    return s


def belt_stream(belt, n, color, run_time=0.9, lag=0.2):
    """Dots riding along a conveyor."""
    y = belt.get_top()[1] + 0.13
    start, end = [belt.get_left()[0] + 0.15, y, 0], [belt.get_right()[0] - 0.15, y, 0]

    def one():
        d = Request(color).move_to(start)
        return Succession(FadeIn(d, run_time=0.05),
                          MoveAlongPath(d, Line(start, end), run_time=run_time, rate_func=linear),
                          FadeOut(d, run_time=0.05))
    return LaggedStart(*[one() for _ in range(n)], lag_ratio=lag)


def ride(path, color=T.PROGRESS, run_time=1.2):
    d = Request(color).move_to(path.get_start())
    return Succession(FadeIn(d, run_time=0.1), MoveAlongPath(d, path, run_time=run_time, rate_func=linear),
                      FadeOut(d, run_time=0.1))


# ---------- 1. Problem ----------

class Problem(Scene_):
    def construct(self):
        net = CDN("Network").move_to(LEFT * 5.3)
        queue = Queue(6, "Queue").move_to(LEFT * 0.7)
        cpu = Server("CPU").move_to(RIGHT * 3.3)
        a_in, a_cpu = connect(net, queue), connect(queue, cpu)
        a_out = arrow(cpu.body.get_right() + RIGHT * 0.15, [6.6, cpu.body.get_center()[1], 0])
        rate = chip("10M packets / s", T.PROGRESS).next_to(a_in, UP, buff=0.55)

        with self.voiceover("p1"):
            self.play(FadeIn(net), run_time=0.5)
            self.play(GrowArrow(a_in), FadeIn(queue), run_time=0.6)
            self.play(GrowArrow(a_cpu), FadeIn(cpu), GrowArrow(a_out), run_time=0.6)
            self.play(FadeIn(rate, shift=DOWN * 0.2), run_time=0.5)
            self.play(LaggedStart(*[send(a_in, T.NORMAL, 0.8) for _ in range(3)], lag_ratio=0.3),
                      LaggedStart(*[send(a_cpu, T.NORMAL, 0.8) for _ in range(2)], lag_ratio=0.5),
                      LaggedStart(*[send(a_out, T.SUCCESS, 0.8) for _ in range(2)], lag_ratio=0.5))

        late = label("Too late", size=24, color=T.FAILURE).next_to(a_out, UP, buff=0.3)
        with self.voiceover("p2"):
            self.until(0.2)  # "one instruction at a time"
            flood = LaggedStart(*[send(a_in, T.NORMAL, 0.6) for _ in range(16)], lag_ratio=0.12)
            fills = Succession(*[queue.push(T.PROGRESS) for _ in range(6)], run_time=2.4)
            slow = LaggedStart(*[send(a_cpu, T.NORMAL, 1.2) for _ in range(2)], lag_ratio=0.8)
            self.play(flood, fills, slow, cpu.set_status(T.PROGRESS), run_time=2.8)
            self.until(0.6)  # "falls behind"
            self.play(cpu.set_status(T.FAILURE), *[c.animate.set_fill(T.FAILURE, opacity=0.85) for c in queue.cells],
                      run_time=0.6)
            self.play(LaggedStart(*[send(a_out, T.FAILURE, 1.0) for _ in range(2)], lag_ratio=0.5),
                      FadeIn(late), run_time=1.4)

        motto = label("Microseconds matter", size=34, color=T.PROGRESS).to_edge(UP, buff=0.6)
        uses = VGroup(chip("Trading", T.NORMAL), chip("Firewalls", T.NORMAL)).arrange(RIGHT, buff=0.5)
        uses.move_to(DOWN * 2.7)
        with self.voiceover("p3"):
            self.play(FadeOut(rate), Write(motto), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(u, shift=UP * 0.2) for u in uses], lag_ratio=0.4), run_time=1.0)
            self.until(0.7)  # "even a fast CPU isn't fast enough"
            self.play(Indicate(cpu.body, color=T.FAILURE), run_time=0.9)

        self.clear()


# ---------- 2. Analogy ----------

class Analogy(Scene_):
    def construct(self):
        xs = (-4.6, 0, 4.6)
        heads = [label(t, size=34, color=T.FG).move_to([x, 2.7, 0]) for t, x in zip(("CPU", "ASIC", "FPGA"), xs)]
        subs = [label(t, size=24, color=c).move_to([x, -1.9, 0]) for t, c, x in zip(
            ("Any dish, one step", "Fast, fixed forever", "Fast, rebuildable"),
            (T.PROGRESS, T.FAILURE, T.SUCCESS), xs)]

        # chef with a recipe and three steps underneath
        cook = chef().move_to([xs[0] - 0.5, 0.9, 0])
        recipe = Document(None).scale(0.6).next_to(cook, RIGHT, buff=0.4)
        steps = VGroup(*[Square(0.42, stroke_color=T.NORMAL, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
                         for _ in range(4)]).arrange(RIGHT, buff=0.18).move_to([xs[0], -0.8, 0])
        with self.voiceover("a1"):
            self.play(FadeIn(heads[0]), FadeIn(cook), FadeIn(recipe), run_time=0.7)
            self.play(FadeIn(steps), run_time=0.4)
            self.until(0.55)  # "one step at a time"
            for s in steps:
                self.play(s.animate.set_fill(T.PROGRESS, opacity=0.7), run_time=0.35)
                self.play(s.animate.set_fill(T.SUCCESS, opacity=0.5), run_time=0.2)
            self.play(FadeIn(subs[0]), run_time=0.4)

        line1 = conveyor().move_to([xs[1], -0.3, 0])
        machines = VGroup(*[Square(0.6, stroke_color=T.NORMAL, stroke_width=T.STROKE, fill_color=T.NORMAL,
                                   fill_opacity=0.35) for _ in range(3)]).arrange(RIGHT, buff=0.35)
        machines.next_to(line1, UP, buff=0.55)
        bolts = VGroup(*[Line(m.get_bottom(), m.get_bottom() + DOWN * 0.43, stroke_color=T.MUTED, stroke_width=3)
                         for m in machines])
        cost = chip("$$$ + years", T.FAILURE).move_to([xs[1], -1.2, 0])
        with self.voiceover("a2"):
            self.play(FadeIn(heads[1]), FadeIn(line1), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(m, shift=DOWN * 0.3) for m in machines], lag_ratio=0.3),
                      Create(bolts), run_time=0.8)
            self.play(belt_stream(line1[0], 8, T.SUCCESS, run_time=0.7, lag=0.12), run_time=1.6)
            self.play(FadeIn(subs[1]), run_time=0.4)
            self.until(0.55)  # "building a new factory"
            self.play(FadeIn(cost, shift=UP * 0.2), Wiggle(machines), run_time=0.9)

        line2 = conveyor().move_to([xs[2], -0.3, 0])
        bricks = VGroup(*[brick(c) for c in (T.NORMAL, T.PROGRESS, T.SUCCESS)]).arrange(RIGHT, buff=0.35)
        bricks.next_to(line2, UP, buff=0.2)
        with self.voiceover("a3"):
            self.play(FadeIn(heads[2]), FadeIn(line2), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(b, shift=DOWN * 0.3) for b in bricks], lag_ratio=0.3), run_time=0.8)
            self.play(belt_stream(line2[0], 5, T.SUCCESS, run_time=0.7, lag=0.15), run_time=1.3)
            self.until(0.55)  # "tear it down and rebuild it"
            spots = [b.get_center() for b in bricks]
            self.play(*[b.animate.shift(UP * 0.7) for b in bricks], run_time=0.4)
            self.play(bricks[0].animate.move_to(spots[2] + UP * 0.7), bricks[2].animate.move_to(spots[0] + UP * 0.7),
                      bricks[1].animate.set_color(T.FAILURE), run_time=0.6)
            self.play(bricks[0].animate.move_to(spots[2]), bricks[2].animate.move_to(spots[0]),
                      bricks[1].animate.move_to(spots[1]), run_time=0.4)
            self.play(belt_stream(line2[0], 5, T.SUCCESS, run_time=0.7, lag=0.15), FadeIn(subs[2]), run_time=1.3)
            box = SurroundingRectangle(VGroup(heads[2], subs[2], line2, bricks), color=T.SUCCESS, buff=0.3,
                                       corner_radius=0.15)
            self.play(Create(box), run_time=0.6)

        self.clear()


# ---------- 3. Fabric ----------

class Fabric(Scene_):
    def construct(self):
        name = "Field Programmable Gate Array"
        full = Text(name, font=T.FONT, font_size=44, color=T.FG)
        for i, ch in enumerate(c for c in name if c != " "):
            if ch.isupper():
                full[i].set_color(T.PROGRESS)
        full.move_to(UP * 0.6)
        sub = label("Rewire it after it ships", size=28, color=T.MUTED).next_to(full, DOWN, buff=0.5)

        fab = Chip(5, 7).scale(0.95).move_to(LEFT * 1.6 + DOWN * 0.3)
        right = 4.6

        def callout(text, y, target):
            t = label(text, size=26).move_to([right, y, 0])
            a = arrow(t.get_left() + LEFT * 0.15, target, color=T.FG)
            return VGroup(t, a)

        with self.voiceover("f1"):
            self.play(Write(full), run_time=1.4)
            self.until(0.4)  # "rewire it after it ships"
            self.play(FadeIn(sub, shift=UP * 0.2), run_time=0.6)
            self.until(0.85)  # "so what's inside?"
            self.play(FadeOut(sub), full.animate.scale(0.6).to_corner(UL, buff=0.45), FadeIn(fab.frame), run_time=1.0)

        with self.voiceover("f2"):
            self.play(LaggedStart(*[FadeIn(b, scale=0.6) for b in fab.blocks], lag_ratio=0.03), run_time=1.6)
            c1 = callout("Logic blocks", 1.3, fab.block(0, 6).get_right() + RIGHT * 0.05)
            self.play(FadeIn(c1), run_time=0.5)

        w1 = fab.wire((1, 1), (3, 4))
        w2 = fab.wire((0, 5), (2, 2), color=T.SUCCESS)
        with self.voiceover("f3"):
            self.play(Create(fab.channels), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(s, scale=0.4) for s in fab.switches], lag_ratio=0.01), run_time=0.8)
            c2 = callout("Programmable wires", -0.1, fab.channels[7].get_center() + DOWN * 0.3)
            self.play(FadeIn(c2), run_time=0.5)
            self.until(0.55)  # "flip the switches"
            self.play(Create(w1), fab.block(1, 1).animate.set_fill(T.PROGRESS, 0.6),
                      fab.block(3, 4).animate.set_fill(T.PROGRESS, 0.6), run_time=0.9)
            self.play(ride(w1, T.PROGRESS, 1.0))
            self.play(Create(w2), fab.block(0, 5).animate.set_fill(T.SUCCESS, 0.6),
                      fab.block(2, 2).animate.set_fill(T.SUCCESS, 0.6), run_time=0.9)
            self.play(ride(w2, T.SUCCESS, 1.0))

        pin = fab.pins[2 * 7 + 2 * 2]  # left pin of row 2
        feed = arrow(LEFT * 6.9 + pin.get_center()[1] * UP, pin.get_left() + LEFT * 0.05, color=T.FG)
        into = Line(pin.get_right(), fab.block(2, 0).get_left(), stroke_color=T.NORMAL, stroke_width=4)
        with self.voiceover("f4"):
            self.play(LaggedStart(*[FadeIn(p) for p in fab.pins], lag_ratio=0.02), run_time=1.0)
            c3 = callout("I/O pins", -1.6, fab.pins[2 * 7 + 4 * 2 + 1].get_right() + RIGHT * 0.05)
            self.play(FadeIn(c3), run_time=0.5)
            self.play(GrowArrow(feed), Create(into), run_time=0.6)
            self.play(LaggedStart(*[ride(VMobject().set_points_as_corners(
                [feed.get_start(), into.get_end()]), T.NORMAL, 0.9) for _ in range(3)], lag_ratio=0.35),
                fab.block(2, 0).animate.set_fill(T.NORMAL, 0.6))

        self.clear()


# ---------- 4. LUT ----------

class LUT(Scene_):
    def construct(self):
        mini = Chip(3, 4).scale(0.7)
        target = mini.block(1, 1)

        frame = RoundedRectangle(width=3.4, height=3.6, corner_radius=0.15, stroke_color=T.NORMAL,
                                 stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1).move_to(DOWN * 0.3)
        name = label("Lookup table (LUT)", size=30).next_to(frame, UP, buff=0.3)
        hdr = VGroup(label("A  B", size=22, color=T.MUTED), label("Out", size=22, color=T.MUTED))
        addrs = VGroup(*[label(f"{a}  {b}", size=28) for a in (0, 1) for b in (0, 1)])
        cells = VGroup(*[Square(0.55, stroke_color=T.FG, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
                         for _ in range(4)])
        rows = VGroup(*[VGroup(a, c).arrange(RIGHT, buff=0.9) for a, c in zip(addrs, cells)]).arrange(DOWN, buff=0.18)
        hdr[0].next_to(addrs[0], UP, buff=0.25)
        hdr[1].next_to(cells[0], UP, buff=0.25)
        table = VGroup(hdr, rows).move_to(frame)
        bits = VGroup(*[label("?", size=28, color=T.MUTED).move_to(c) for c in cells])

        ins = VGroup()
        vals = []
        for i, n in enumerate("AB"):
            ring = Circle(radius=0.3, stroke_color=T.FG, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
            ring.move_to(frame.get_left() + LEFT * 1.6 + UP * (0.6 - 1.2 * i))
            v = label("0", size=26).move_to(ring)
            tag = label(n, size=24, color=T.MUTED).next_to(ring, LEFT, buff=0.2)
            wire = Line(ring.get_right(), [frame.get_left()[0], ring.get_center()[1], 0], stroke_color=T.MUTED,
                        stroke_width=3)
            ins.add(VGroup(wire, ring, v, tag))
            vals.append(v)
        out_ring = Circle(radius=0.35, stroke_color=T.FG, stroke_width=3, fill_color=T.PANEL, fill_opacity=1)
        out_ring.move_to(frame.get_right() + RIGHT * 1.6 + DOWN * 0.3)
        out_v = label("?", size=28, color=T.MUTED).move_to(out_ring)
        out_wire = arrow(frame.get_right(), out_ring.get_left())
        outs = VGroup(out_wire, out_ring, out_v)
        hl = SurroundingRectangle(rows[0], color=T.PROGRESS, buff=0.08, corner_radius=0.08)
        gate = chip("= AND", T.PROGRESS, size=26).next_to(out_ring, UP, buff=0.5)
        table_bits = ["0", "0", "0", "0"]

        def inputs(a, b):
            row = 2 * a + b
            v = table_bits[row]
            col = T.SUCCESS if v == "1" else T.FG
            return [swap_text(vals[0], str(a)), swap_text(vals[1], str(b)),
                    hl.animate.move_to(rows[row]),
                    swap_text(out_v, v, color=col),
                    out_ring.animate.set_fill(T.SUCCESS if v == "1" else T.PANEL, opacity=0.35 if v == "1" else 1)]

        def load(pattern):
            table_bits[:] = list(pattern)
            stream = label(" ".join(pattern), size=30, color=T.PROGRESS).next_to(frame, UP, buff=0.3)
            return stream, [swap_text(b, v, color=T.SUCCESS if v == "1" else T.FG) for b, v in zip(bits, pattern)]

        with self.voiceover("l1"):
            self.play(FadeIn(mini), run_time=0.5)
            self.play(Indicate(target, color=T.PROGRESS, scale_factor=1.4), run_time=0.8)
            self.play(FadeOut(mini), ReplacementTransform(target.copy(), frame), run_time=0.9)
            self.until(0.45)  # "a lookup table"
            self.play(FadeIn(name, shift=DOWN * 0.2), run_time=0.6)

        with self.voiceover("l2"):
            self.play(FadeIn(ins), FadeIn(hdr), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(a, shift=RIGHT * 0.2) for a in addrs], lag_ratio=0.25), run_time=1.2)
            self.until(0.55)  # "one answer bit for each"
            self.play(FadeIn(cells), FadeIn(bits), FadeIn(outs), run_time=0.8)

        with self.voiceover("l3"):
            stream, anims = load("0001")
            self.play(FadeOut(name), FadeIn(stream, shift=DOWN * 0.2), run_time=0.5)
            self.play(stream.animate.move_to(cells).set_opacity(0), *anims, run_time=1.0)
            self.play(FadeIn(hl), *inputs(0, 0), run_time=0.5)
            self.until(0.4)  # "only when both inputs are one"
            self.play(*inputs(0, 1), run_time=0.5)
            self.wait(0.3)
            self.play(*inputs(1, 1), run_time=0.5)
            self.until(0.8)  # "that's an AND gate"
            self.play(FadeIn(gate, shift=DOWN * 0.2), run_time=0.5)

        lesson = label("Any logic = a lookup", size=30, color=T.PROGRESS).to_edge(DOWN, buff=0.4)
        with self.voiceover("l4"):
            stream, anims = load("0110")
            self.play(FadeIn(stream, shift=DOWN * 0.2), run_time=0.5)
            self.play(stream.animate.move_to(cells).set_opacity(0), *anims, *inputs(1, 1), run_time=1.0)
            self.until(0.4)  # "it's an XOR gate"
            self.play(Transform(gate, chip("= XOR", T.PROGRESS, size=26).move_to(gate)), run_time=0.5)
            self.play(*inputs(0, 1), run_time=0.5)
            self.wait(0.3)
            self.play(*inputs(1, 0), run_time=0.5)
            self.wait(0.3)
            self.play(*inputs(1, 1), run_time=0.5)
            self.until(0.75)  # "any logic at all is just a lookup"
            self.play(Write(lesson), run_time=0.8)

        lut = Step("LUT", width=2.0, height=1.6, size=34).move_to(LEFT * 1.6)
        ff = flipflop().scale(1.3).move_to(RIGHT * 1.9)
        in_lines = VGroup(*[Line(lut.get_left() + LEFT * 1.6 + UP * y, lut.get_left() + UP * y,
                                 stroke_color=T.MUTED, stroke_width=3) for y in np.linspace(0.6, -0.6, 6)])
        n_in = label("6 inputs", size=24, color=T.MUTED).next_to(in_lines, UP, buff=0.2)
        rows64 = label("64 rows", size=24, color=T.MUTED).next_to(lut, DOWN, buff=0.25)
        l_ff = arrow(lut.get_right(), ff.get_left())
        l_out = arrow(ff.get_right(), ff.get_right() + RIGHT * 1.6)
        clk_start = ff.get_bottom() + DOWN * 1.3
        clk = Line(clk_start, ff.get_bottom(), stroke_color=T.PROGRESS, stroke_width=3)
        clk_t = label("clock", size=22, color=T.PROGRESS).next_to(clk_start, DOWN, buff=0.15)
        ff_t = label("Flip-flop: holds a value", size=26).next_to(ff, UP, buff=0.4)
        with self.voiceover("l5"):
            self.clear(run_time=0.5)
            self.play(FadeIn(lut), Create(in_lines), FadeIn(n_in), run_time=0.8)
            self.play(FadeIn(rows64), run_time=0.4)
            self.until(0.45)  # "a flip-flop"
            self.play(GrowArrow(l_ff), FadeIn(ff), run_time=0.7)
            self.play(FadeIn(ff_t), GrowArrow(l_out), Create(clk), FadeIn(clk_t), run_time=0.7)
            for _ in range(2):
                self.play(ride(clk, T.PROGRESS, 0.5), run_time=0.5)
                self.play(Indicate(ff.box, color=T.PROGRESS), send(l_out, T.SUCCESS, 0.6), run_time=0.6)

        self.clear()


# ---------- 5. Bitstream ----------

class Bitstream(Scene_):
    def construct(self):
        steps = VGroup(Step("Verilog"), Step("Synthesis"), Step("Place & route", width=2.2), Step("Bitstream"))
        steps.arrange(RIGHT, buff=0.9).move_to(UP * 2.4)
        links = VGroup(*[arrow(a.get_right() + RIGHT * 0.1, b.get_left() + LEFT * 0.1)
                         for a, b in zip(steps, steps[1:])])

        code = text_panel([("always @(posedge clk)", T.FG), ("  y <= a & b;", T.SUCCESS)], mono=True,
                          width=3.4, size=20).next_to(steps[0], DOWN, buff=0.6)
        with self.voiceover("b1"):
            self.play(FadeIn(steps[0]), run_time=0.5)
            self.play(steps[0].set_state(T.PROGRESS), run_time=0.4)
            self.until(0.55)  # "you describe a circuit"
            self.play(FadeIn(code, shift=UP * 0.2), run_time=0.7)

        net = VGroup(Step("LUT", width=0.9, height=0.7), Step("FF", width=0.9, height=0.7)).arrange(RIGHT, buff=0.4)
        net.add(arrow(net[0].get_right(), net[1].get_left()))
        net.next_to(steps[1], DOWN, buff=2.1)
        placed = Chip(3, 3, cell=0.4, gap=0.26).scale(0.8).next_to(steps[2], DOWN, buff=1.4)
        pw = placed.wire((0, 0), (2, 2))
        with self.voiceover("b2"):
            self.play(steps[0].set_state(T.SUCCESS), GrowArrow(links[0]), FadeIn(steps[1]), run_time=0.6)
            self.play(steps[1].set_state(T.PROGRESS), FadeIn(net, shift=UP * 0.2), run_time=0.7)
            self.until(0.45)  # "place and route"
            self.play(steps[1].set_state(T.SUCCESS), GrowArrow(links[1]), FadeIn(steps[2]), run_time=0.6)
            self.play(steps[2].set_state(T.PROGRESS), FadeIn(placed), run_time=0.6)
            self.play(placed.light([(0, 0), (2, 2)], T.PROGRESS), run_time=0.5)
            self.play(Create(pw), run_time=0.8)

        bits = Text("0110 1001 1100 0101", font="DejaVu Sans Mono", font_size=24, color=T.PROGRESS)
        bits.next_to(steps[3], DOWN, buff=0.5)
        big = Chip(4, 6).scale(0.7).move_to(DOWN * 1.6)
        lit = [(0, 1), (1, 3), (2, 0), (3, 4), (1, 5), (3, 2)]
        wires = VGroup(big.wire((0, 1), (1, 3)), big.wire((2, 0), (3, 2)), big.wire((1, 5), (3, 4)))
        done = label("The chip becomes your circuit", size=28, color=T.SUCCESS).next_to(big, RIGHT, buff=0.4)
        if done.get_right()[0] > 6.8:
            done.next_to(big, DOWN, buff=0.25)
        with self.voiceover("b3"):
            self.play(steps[2].set_state(T.SUCCESS), GrowArrow(links[2]), FadeIn(steps[3]), run_time=0.6)
            self.play(steps[3].set_state(T.PROGRESS), Write(bits), run_time=0.8)
            self.until(0.4)  # "load it in"
            self.play(FadeOut(code), FadeOut(net), FadeOut(placed), FadeOut(pw), FadeIn(big), run_time=0.7)
            self.play(bits.animate.move_to(big).scale(0.5).set_opacity(0), run_time=0.8)
            self.play(big.light(lit, T.SUCCESS), Create(wires), steps[3].set_state(T.SUCCESS), run_time=1.0)
            self.play(FadeIn(done), *[ride(w, T.SUCCESS, 0.9) for w in wires])

        self.clear()


# ---------- 6. Parallel ----------

class Parallel(Scene_):
    def construct(self):
        names = ("Parse", "Check", "Hash", "Send")

        def lane(y, title_text):
            st = VGroup(*[Step(n, width=1.6, height=0.8) for n in names]).arrange(RIGHT, buff=0.55)
            st.move_to([0.2, y, 0])
            t = label(title_text, size=30).move_to([-5.6, y, 0])
            lk = VGroup(*[arrow(a.get_right() + RIGHT * 0.06, b.get_left() + LEFT * 0.06)
                          for a, b in zip(st, st[1:])])
            cnt_t = label("Done", size=22, color=T.MUTED).move_to([5.7, y + 0.35, 0])
            cnt = Text("0", font=T.FONT, font_size=40, color=T.SUCCESS, weight="BOLD").move_to([5.7, y - 0.2, 0])
            return st, VGroup(t, lk, cnt_t), cnt

        cpu, cpu_deco, cpu_n = lane(1.5, "CPU")
        fpga, fpga_deco, fpga_n = lane(-1.5, "FPGA")
        clock = VGroup(Dot(radius=0.12, color=T.PROGRESS), label("tick", size=22, color=T.PROGRESS)).arrange(RIGHT)
        clock.to_corner(UR, buff=0.45)
        state = {"cpu_t": 0, "fpga_t": 0, "cpu": 0, "fpga": 0, "cpu_dot": None, "fpga_dots": {}}

        def pos(st, i):
            return st[i].get_top() + UP * 0.32

        def cpu_tick():
            t = state["cpu_t"]
            s = t % 4
            anims = []
            if s == 0:
                if state["cpu_dot"] is not None:
                    old = state["cpu_dot"]
                    anims.append(FadeOut(old, shift=RIGHT * 0.6))
                    state["cpu"] += 1
                    anims.append(swap_text(cpu_n, str(state["cpu"]), color=T.SUCCESS))
                d = Request(T.NORMAL, number=t // 4 + 1).scale(0.7).move_to(pos(cpu, 0))
                state["cpu_dot"] = d
                anims.append(FadeIn(d))
            else:
                anims.append(state["cpu_dot"].animate.move_to(pos(cpu, s)))
            anims += [cpu[i].set_state(T.PROGRESS if i == s else T.NORMAL) for i in range(4)]
            state["cpu_t"] += 1
            return anims

        def fpga_tick():
            t = state["fpga_t"]
            anims, dots = [], state["fpga_dots"]
            for p in sorted(dots):
                stage = t - p
                if stage >= 4:
                    anims.append(FadeOut(dots.pop(p), shift=RIGHT * 0.6))
                    state["fpga"] += 1
                else:
                    anims.append(dots[p].animate.move_to(pos(fpga, stage)))
            if state["fpga"] and any(isinstance(a, FadeOut) for a in anims):
                anims.append(swap_text(fpga_n, str(state["fpga"]), color=T.SUCCESS))
            d = Request(T.NORMAL, number=t + 1).scale(0.7).move_to(pos(fpga, 0))
            dots[t] = d
            anims.append(FadeIn(d))
            busy = {t - p for p in dots}
            anims += [fpga[i].set_state(T.PROGRESS if i in busy else T.NORMAL) for i in range(4)]
            state["fpga_t"] += 1
            return anims

        def tick(both=True):
            anims = cpu_tick() + (fpga_tick() if both else [])
            self.play(*anims, Flash(clock[0], color=T.PROGRESS, flash_radius=0.25), run_time=0.55)

        with self.voiceover("x1"):
            self.play(LaggedStart(*[FadeIn(s, shift=RIGHT * 0.2) for s in cpu], lag_ratio=0.25),
                      FadeIn(cpu_deco[1]), run_time=1.4)

        with self.voiceover("x2"):
            self.play(FadeIn(cpu_deco[0]), FadeIn(cpu_deco[2]), FadeIn(cpu_n), FadeIn(clock), run_time=0.5)
            for _ in range(4):
                tick(both=False)
            self.until(0.6)  # "while it's hashing, nothing is being parsed"
            tick(both=False)
            tick(both=False)
            tick(both=False)
            self.play(Indicate(cpu[0], color=T.FAILURE), run_time=0.7)

        with self.voiceover("x3"):
            self.play(LaggedStart(*[FadeIn(s, shift=RIGHT * 0.2) for s in fpga], lag_ratio=0.2), FadeIn(fpga_deco),
                      FadeIn(fpga_n), run_time=1.2)
            # fair race: both lanes start empty
            self.play(FadeOut(state["cpu_dot"]), swap_text(cpu_n, "0", color=T.SUCCESS),
                      *[st.set_state(T.NORMAL) for st in cpu], run_time=0.4)
            state.update(cpu_t=0, cpu=0, cpu_dot=None)
            self.until(0.3)  # "on every clock tick"
            for _ in range(12):
                tick()

        steady = chip("4 ticks, every time", T.SUCCESS).next_to(fpga, DOWN, buff=0.45)
        miss = label("Cache miss", size=24, color=T.FAILURE).next_to(cpu[2], UP, buff=0.75)
        motto = label("Fast... and predictable", size=30, color=T.SUCCESS).to_edge(DOWN, buff=0.3)
        with self.voiceover("x4"):
            self.play(FadeIn(steady, shift=UP * 0.2), run_time=0.6)
            self.until(0.45)  # "no cache misses"
            self.play(cpu[2].set_state(T.FAILURE), FadeIn(miss), run_time=0.6)
            self.play(Wiggle(cpu[2]), run_time=0.8)
            self.until(0.82)  # "fast... and predictable"
            self.play(FadeIn(motto, shift=UP * 0.2), run_time=0.6)

        self.clear()


# ---------- 7. In the system ----------

class InTheSystem(Scene_):
    def construct(self):
        net = CDN("Internet").move_to(LEFT * 5.6)
        cpu = Server("CPU").move_to(RIGHT * 1.6)
        db = Database("Database").move_to(RIGHT * 5.0)
        fpga_chip = Chip(3, 3, cell=0.4, gap=0.25).scale(0.75).move_to([-2.1, cpu.body.get_center()[1], 0])
        fpga = VGroup(fpga_chip, label("FPGA NIC", color=T.PROGRESS).next_to(fpga_chip, DOWN, buff=0.2))
        direct = connect(net, cpu)
        a_db = connect(cpu, db)
        a1 = Arrow(net.body.get_right(), fpga_chip.frame.get_left(), buff=0.15, color=T.MUTED,
                   stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.12)
        a2 = Arrow(fpga_chip.frame.get_right(), cpu.body.get_left(), buff=0.15, color=T.MUTED,
                   stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.12)

        with self.voiceover("s1"):
            self.play(FadeIn(net), FadeIn(cpu), FadeIn(db), GrowArrow(direct), GrowArrow(a_db), run_time=0.8)
            mix = [T.FAILURE if i % 3 == 1 else T.NORMAL for i in range(10)]
            self.play(LaggedStart(*[send(direct, c, 0.8) for c in mix], lag_ratio=0.15),
                      cpu.set_status(T.FAILURE), run_time=2.2)
            self.until(0.5)  # "right on the network card"
            self.play(FadeOut(direct), FadeIn(fpga, scale=0.8), GrowArrow(a1), GrowArrow(a2), run_time=0.9)

        jobs = VGroup(*[chip(t, T.PROGRESS, size=20) for t in ("Filter", "Encrypt", "Compress")])
        jobs.arrange(DOWN, buff=0.15).next_to(fpga, DOWN, buff=0.3)
        hot = label("Offload the hot path", size=32, color=T.PROGRESS).to_edge(UP, buff=0.6)
        with self.voiceover("s2"):
            self.play(FadeIn(hot), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(j, shift=UP * 0.15) for j in jobs], lag_ratio=0.4), run_time=1.2)
            for _ in range(2):
                ins = [send(a1, T.FAILURE if i % 3 == 1 else T.NORMAL, 0.8, lost_at=0.95 if i % 3 == 1 else None)
                       for i in range(6)]
                self.play(LaggedStart(*ins, lag_ratio=0.15),
                          LaggedStart(*[send(a2, T.SUCCESS, 0.8) for _ in range(4)], lag_ratio=0.25),
                          Indicate(fpga_chip.frame, color=T.PROGRESS, scale_factor=1.05), run_time=1.6)
            self.until(0.6)  # "only the packets that matter reach the CPU"
            self.play(cpu.set_status(T.SUCCESS), send(a_db, T.SUCCESS, 0.9), run_time=0.9)
            self.play(send(a2, T.SUCCESS, 0.8), send(a_db, T.SUCCESS, 0.8), run_time=0.9)

        users = VGroup(chip("Microsoft: Bing, Azure", T.NORMAL), chip("Trading: under 1 µs", T.NORMAL))
        users.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(RIGHT * 3.4 + DOWN * 2.5)
        with self.voiceover("s3"):
            self.play(FadeIn(users[0], shift=UP * 0.2), run_time=0.6)
            self.until(0.55)  # "trading firms"
            self.play(FadeIn(users[1], shift=UP * 0.2), run_time=0.6)
            self.play(LaggedStart(*[send(a1, T.NORMAL, 0.5) for _ in range(3)], lag_ratio=0.3),
                      LaggedStart(*[send(a2, T.SUCCESS, 0.5) for _ in range(3)], lag_ratio=0.3), run_time=1.4)

        self.clear()


# ---------- 8. Timing failure ----------

class TimingFailure(Scene_):
    def construct(self):
        ff_a = flipflop().move_to(LEFT * 5.2 + UP * 0.6)
        ff_b = flipflop().move_to(RIGHT * 5.2 + UP * 0.6)
        pts = [ff_a.get_right(), [-3, 0.6, 0], [-3, 2.0, 0], [-0.5, 2.0, 0], [-0.5, -0.6, 0], [2.5, -0.6, 0],
               [2.5, 0.6, 0], ff_b.get_left()]
        path = VMobject().set_points_as_corners([np.array(p, dtype=float) for p in pts])
        path.set_stroke(T.MUTED, 4)
        luts = VGroup(*[Step("LUT", width=0.8, height=0.55, size=18).move_to(p)
                        for p in ([-3, 1.3, 0], [-1.75, 2.0, 0], [1.0, -0.6, 0])])

        clk_t = label("clock", size=22, color=T.PROGRESS).move_to(DOWN * 3.3)
        clk_lines = VGroup(*[VMobject().set_points_as_corners([clk_t.get_left() + LEFT * 0.15 if x < 0
                                                                else clk_t.get_right() + RIGHT * 0.15,
                                                                [x, -3.3, 0], [x, 0.6 - 0.48, 0]])
                             for x in (-5.2, 5.2)]).set_stroke(T.PROGRESS, 2)

        bar_frame = Rectangle(width=6.0, height=0.32, stroke_color=T.FG, stroke_width=2).move_to(DOWN * 2.2)
        bar_t = label("1 tick", size=22, color=T.MUTED).next_to(bar_frame, LEFT, buff=0.25)

        def bar(color=T.PROGRESS):
            b = Rectangle(width=6.0, height=0.32, stroke_width=0, fill_color=color, fill_opacity=0.7)
            b.stretch(0.001, 0).align_to(bar_frame, LEFT).move_to(bar_frame, coor_mask=[0, 1, 0])
            return b

        def fill(b, run_time):
            return b.animate(run_time=run_time, rate_func=linear).stretch_to_fit_width(6.0).align_to(bar_frame, LEFT)

        def pulse():
            return AnimationGroup(*[ride(l, T.PROGRESS, 0.5) for l in clk_lines])

        with self.voiceover("t1"):
            self.play(FadeIn(ff_a), FadeIn(ff_b), run_time=0.5)
            self.play(Create(path), FadeIn(luts), run_time=1.2)
            self.play(Create(clk_lines), FadeIn(clk_t), FadeIn(bar_frame), FadeIn(bar_t), run_time=0.8)
            self.until(0.45)  # "exactly one clock tick"
            b = bar()
            self.add(b)
            self.play(fill(b, 1.6))
            self.play(pulse(), Indicate(ff_a.box, color=T.PROGRESS), Indicate(ff_b.box, color=T.PROGRESS),
                      run_time=0.6)

        late = label("Timing violation", size=34, color=T.FAILURE).to_edge(UP, buff=0.35)
        with self.voiceover("t2"):
            self.play(FadeOut(b), run_time=0.3)
            b = bar()
            self.add(b)
            sig = Request(T.NORMAL).move_to(path.get_start())
            self.play(MoveAlongPath(sig, path, run_time=3.0, rate_func=linear),
                      Succession(fill(b, 2.0), AnimationGroup(pulse(), ff_b.set_state(T.FAILURE), run_time=0.6)))
            self.play(sig.animate.set_color(T.FAILURE), b.animate.set_fill(T.FAILURE),
                      Flash(ff_b.box, color=T.FAILURE), run_time=0.5)
            self.play(FadeOut(sig), Write(late), run_time=0.8)

        mid_pt = path.point_from_proportion(0.5)
        ff_m = flipflop().scale(0.8).move_to(mid_pt)
        half1, half2 = path.get_subcurve(0, 0.5), path.get_subcurve(0.5, 1)
        slow = chip("or: a slower clock", T.PROGRESS).to_corner(UR, buff=0.45)
        with self.voiceover("t3"):
            self.play(FadeOut(late), FadeOut(b), ff_b.set_state(T.NORMAL), run_time=0.4)
            self.play(FadeIn(ff_m, scale=0.6), run_time=0.6)
            for half, dst in ((half1, ff_m), (half2, ff_b)):
                b = bar()
                self.add(b)
                sig = Request(T.NORMAL).move_to(half.get_start())
                self.play(MoveAlongPath(sig, half, run_time=1.5, rate_func=linear), fill(b, 2.0))
                self.play(dst.set_state(T.SUCCESS), FadeOut(sig), pulse(), run_time=0.5)
                self.remove(b)
            self.until(0.75)  # "or you slow down the clock"
            self.play(FadeIn(slow, shift=DOWN * 0.2), run_time=0.5)

        def build_bar(y, name, color):
            t = label(name, size=26).move_to([-3.8, y, 0])
            frame = Rectangle(width=6.0, height=0.4, stroke_color=T.FG, stroke_width=2).move_to([1.6, y, 0])
            b = Rectangle(width=6.0, height=0.4, stroke_width=0, fill_color=color, fill_opacity=0.7)
            b.stretch(0.001, 0).align_to(frame, LEFT).move_to(frame, coor_mask=[0, 1, 0])
            return t, frame, b

        hw = build_bar(0.7, "Hardware build", T.PROGRESS)
        sw = build_bar(-0.9, "Software build", T.SUCCESS)
        hw_time = label("hours", size=26, color=T.PROGRESS).next_to(hw[1], RIGHT, buff=0.3)
        sw_time = label("seconds", size=26, color=T.SUCCESS).next_to(sw[1], RIGHT, buff=0.3)
        with self.voiceover("t4"):
            self.clear(run_time=0.5)
            self.play(FadeIn(VGroup(hw[0], hw[1])), run_time=0.4)
            self.add(hw[2])
            self.play(hw[2].animate(rate_func=linear).stretch_to_fit_width(1.8).align_to(hw[1], LEFT),
                      FadeIn(hw_time), run_time=2.5)
            self.until(0.6)  # "a few seconds to recompile software"
            self.play(FadeIn(VGroup(sw[0], sw[1])), run_time=0.4)
            self.add(sw[2])
            self.play(sw[2].animate.stretch_to_fit_width(6.0).align_to(sw[1], LEFT), FadeIn(sw_time), run_time=0.6)
            self.play(hw[2].animate(rate_func=linear).stretch_to_fit_width(2.2).align_to(hw[1], LEFT), run_time=1.2)

        self.clear()


# ---------- 9. Trade-offs ----------

class Tradeoffs(Scene_):
    def construct(self):
        head = heading("Which chip?")
        cards = [
            ToolCard("CPU", pros=["Runs anything", "Easy to program"], cons=["Mostly step by step"], width=5.4),
            ToolCard("GPU", pros=["Huge batches of math"], cons=["Throughput, not latency"], width=5.4),
            ToolCard("FPGA", pros=["Custom + predictable", "Can change it"], cons=["Hard to build"], width=5.4),
            ToolCard("ASIC", pros=["Fastest, cheap at scale"], cons=["Fixed forever", "Millions upfront"],
                     width=5.4),
        ]
        grid = VGroup(*cards).arrange_in_grid(2, 2, buff=(0.5, 0.4))
        cards[1].align_to(cards[0], UP)
        cards[3].align_to(cards[2], UP)
        grid.scale_to_fit_height(min(grid.height, 5.6)).next_to(head, DOWN, buff=0.35).set_x(0)

        def reveal(c):
            return Succession(FadeIn(c.header), *[FadeIn(r, shift=RIGHT * 0.2) for r in (*c.pro_rows, *c.con_rows)],
                              run_time=0.6 + 0.4 * (len(c.pro_rows) + len(c.con_rows)))

        with self.voiceover("w1"):
            self.play(FadeIn(head), run_time=0.5)
            self.play(reveal(cards[0]))
        with self.voiceover("w2"):
            self.play(reveal(cards[1]))
        with self.voiceover("w3"):
            self.play(reveal(cards[2]))
            self.play(Indicate(cards[2].frame, color=T.SUCCESS, scale_factor=1.03), run_time=0.6)
            self.until(0.45)  # "an ASIC"
            self.play(reveal(cards[3]))

        nots = VGroup(*[VGroup(Dot(radius=0.09, color=T.FAILURE), label(t, size=32)).arrange(RIGHT, buff=0.3)
                        for t in ("Logic changes every week", "No hardware engineers", "Mostly floating-point math")])
        nots.arrange(DOWN, buff=0.6, aligned_edge=LEFT).move_to(DOWN * 0.2)
        gpu = chip("GPU wins", T.SUCCESS).next_to(nots[2], RIGHT, buff=0.4)
        VGroup(nots, gpu).set_x(0)
        not_head = heading("When NOT to use one").set_color(T.FAILURE)
        with self.voiceover("w4"):
            self.play(FadeOut(grid), ReplacementTransform(head, not_head), run_time=0.7)
            self.until(0.2)  # "if your logic changes every week"
            self.play(FadeIn(nots[0], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.35)  # "nobody on your team writes hardware"
            self.play(FadeIn(nots[1], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.55)  # "big floating point math"
            self.play(FadeIn(nots[2], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.8)  # "a GPU will win"
            self.play(FadeIn(gpu, scale=0.8), run_time=0.5)

        self.clear()


# ---------- 10. Recap ----------

class Recap(Scene_):
    def construct(self):
        head = heading("Recap")
        lines = VGroup(*[chip(t, c, size=32) for t, c in (
            ("Hardware you can rewrite", T.NORMAL),
            ("Parallel + predictable", T.SUCCESS),
            ("Slow to build, hard to hire", T.FAILURE))]).arrange(DOWN, buff=0.45).move_to(UP * 0.2)
        final = label("Use it for the hot path", size=34, color=T.PROGRESS).next_to(lines, DOWN, buff=0.7)
        with self.voiceover("r1"):
            self.play(FadeIn(head), run_time=0.5)
            self.until(0.08)  # "hardware you can rewrite"
            self.play(FadeIn(lines[0], shift=UP * 0.2), run_time=0.6)
            self.until(0.25)  # "everything runs in parallel"
            self.play(FadeIn(lines[1], shift=UP * 0.2), run_time=0.6)
            self.until(0.6)  # "slow build loop and rare skills"
            self.play(FadeIn(lines[2], shift=UP * 0.2), run_time=0.6)
            self.until(0.82)  # "use it for the hot path"
            self.play(Write(final), run_time=0.9)
        self.wait(0.8)
        self.clear(run_time=1.0)
