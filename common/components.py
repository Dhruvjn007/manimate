"""Shared visual vocabulary. Every video builds its diagrams from these pieces.

    Client   – rounded rectangle with a small screen
    Server   – box with rack lines and a status light
    Database – cylinder
    Cache    – small box with a lightning bolt
    Queue    – horizontal row of slots
    Request  – small glowing dot that travels along an arrow
               (optionally numbered, e.g. packet #3)
    Document – page with a folded corner
    LLM      – rounded box with a spark
    Step     – a box in a pipeline diagram (text inside), can light up
    Vector   – row of shaded cells (an embedding)
    CodeSnippet – one or two lines of highlighted code (keep it tiny)
    CodeBlock – multi-line code in any language with a filename tab; .lines, .mark()
    ToolCard – a tool's name with pros (green) and cons (red)
    Bucket   – open container of tokens (token bucket); .take() / .refill()
    LoadBalancer – box with a one-in, three-out splitter icon
    CDN      – globe (edge network / CDN)
    UserCounter – corner badge "Users: 1K"; .to("10K") animates the number
    AttentionGrid – n x n heatmap of attention weights (row = query word);
               .set_weights(m), .mask_causal(), .outline_cell(i, j)
    Chip     – FPGA-style fabric: grid of logic blocks, routing channels with
               switch boxes, I/O pins; .wire(a, b), .light(cells, color)
    heading(), bubble(), chip(), text_panel() – small text helpers
"""
from manim import (
    DOWN, UP, LEFT, RIGHT, ORIGIN,
    VGroup, Rectangle, RoundedRectangle, Square, PI, Circle, Ellipse, Line, Arrow, Polygon,
    Text, Dot, Star, Code, MoveAlongPath, FadeIn, FadeOut, Succession, Indicate, Flash,
    AnimationGroup, MoveToTarget, Wait, UL, linear,
)
import numpy as np

from common import theme as T


def label(text, size=T.LABEL_SIZE, color=T.FG):
    """Short on-screen label (keep it under ~5 words)."""
    return Text(text, font=T.FONT, font_size=size, color=color)


def title(text):
    return Text(text, font=T.FONT, font_size=T.TITLE_SIZE, color=T.FG, weight="BOLD")


class Component(VGroup):
    """Base: a body plus an optional label underneath."""

    def __init__(self, body, name=None, **kwargs):
        super().__init__(**kwargs)
        self.body = body
        self.add(body)
        self.name_label = None
        if name:
            self.name_label = label(name).next_to(body, DOWN, buff=0.2)
            self.add(self.name_label)

    def label_side(self, direction=RIGHT, buff=0.25):
        """Move the name label beside the body (instant). Use it in vertical Reel
        layouts, where arrows run top-to-bottom through a label underneath."""
        if self.name_label is not None:
            self.name_label.next_to(self.body, direction, buff=buff)
        return self


class Client(Component):
    def __init__(self, name="Client", color=T.NORMAL, **kwargs):
        frame = RoundedRectangle(width=1.2, height=0.9, corner_radius=0.18,
                                 stroke_color=color, stroke_width=T.STROKE,
                                 fill_color=T.PANEL, fill_opacity=1)
        screen = Rectangle(width=0.7, height=0.42, stroke_color=color, stroke_width=2,
                           fill_color=color, fill_opacity=0.25).move_to(frame).shift(UP * 0.06)
        stand = Line(LEFT * 0.18, RIGHT * 0.18, stroke_color=color, stroke_width=2)
        stand.next_to(screen, DOWN, buff=0.1)
        super().__init__(VGroup(frame, screen, stand), name, **kwargs)
        self.frame = frame


class Server(Component):
    def __init__(self, name="Server", color=T.NORMAL, **kwargs):
        box = Rectangle(width=1.2, height=1.5, stroke_color=color, stroke_width=T.STROKE,
                        fill_color=T.PANEL, fill_opacity=1)
        racks = VGroup(*[
            Line(LEFT * 0.4, RIGHT * 0.25, stroke_color=T.MUTED, stroke_width=2)
            for _ in range(3)
        ]).arrange(DOWN, buff=0.28).move_to(box).shift(LEFT * 0.08 + DOWN * 0.1)
        light = Circle(radius=0.08, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=1)
        light.move_to(box.get_corner(UP + RIGHT) + DOWN * 0.2 + LEFT * 0.2)
        super().__init__(VGroup(box, racks, light), name, **kwargs)
        self.box, self.light = box, light

    def set_status(self, color):
        """Animation: change the status light (and outline) to a theme color.
        Use T.SUCCESS for healthy, T.PROGRESS for busy, T.FAILURE for overloaded."""
        # Animate the whole server (not just a part) so the box never jumps
        # in front of the light and rack lines.
        self.generate_target()
        self.target.light.set_fill(color)
        self.target.box.set_stroke(T.FAILURE if color == T.FAILURE else T.NORMAL)
        return MoveToTarget(self)


class Database(Component):
    def __init__(self, name="Database", color=T.NORMAL, width=1.3, height=1.4, **kwargs):
        eh = 0.32  # ellipse height
        top = Ellipse(width=width, height=eh, stroke_color=color, stroke_width=T.STROKE,
                      fill_color=T.PANEL, fill_opacity=1).shift(UP * height / 2)
        bottom = Ellipse(width=width, height=eh, stroke_color=color, stroke_width=T.STROKE,
                         fill_color=T.PANEL, fill_opacity=1).shift(DOWN * height / 2)
        # Filled rectangle hides the upper half of the bottom ellipse.
        fill = Rectangle(width=width, height=height, stroke_width=0,
                         fill_color=T.PANEL, fill_opacity=1)
        sides = VGroup(
            Line(top.get_left(), bottom.get_left()),
            Line(top.get_right(), bottom.get_right()),
        ).set_stroke(color, T.STROKE)
        super().__init__(VGroup(bottom, fill, sides, top), name, **kwargs)


class Cache(Component):
    def __init__(self, name="Cache", color=T.NORMAL, **kwargs):
        box = RoundedRectangle(width=0.9, height=0.9, corner_radius=0.12,
                               stroke_color=color, stroke_width=T.STROKE,
                               fill_color=T.PANEL, fill_opacity=1)
        bolt = Polygon(
            [0.08, 0.32, 0], [-0.16, -0.03, 0], [0.0, -0.03, 0],
            [-0.08, -0.32, 0], [0.16, 0.06, 0], [0.0, 0.06, 0],
            stroke_width=0, fill_color=T.FG, fill_opacity=1,
        ).move_to(box)
        super().__init__(VGroup(box, bolt), name, **kwargs)
        self.box = box

    def flash(self, hit=True):
        """Animation: green flash for a hit, red for a miss."""
        color = T.SUCCESS if hit else T.FAILURE
        return AnimationGroup(Flash(self.box, color=color, flash_radius=0.7),
                              Indicate(self.body, color=color, scale_factor=1.1))


class Queue(Component):
    def __init__(self, slots=5, name="Queue", color=T.NORMAL, **kwargs):
        cells = VGroup(*[
            Rectangle(width=0.45, height=0.45, stroke_color=color, stroke_width=2,
                      fill_color=T.PANEL, fill_opacity=1)
            for _ in range(slots)
        ]).arrange(RIGHT, buff=0)
        super().__init__(cells, name, **kwargs)
        self.cells = cells
        self.count = 0

    def push(self, color=T.PROGRESS):
        """Animation: fill the next empty slot (left to right)."""
        cell = self.cells[min(self.count, len(self.cells) - 1)]
        self.count = min(self.count + 1, len(self.cells))
        return cell.animate.set_fill(color, opacity=0.85)

    def pop(self):
        """Animation: empty the last filled slot."""
        self.count = max(self.count - 1, 0)
        return self.cells[self.count].animate.set_fill(T.PANEL, opacity=1)

    def is_full(self):
        return self.count >= len(self.cells)


def connect(a, b, color=T.MUTED, buff=0.15, end_shift=ORIGIN, tip=True):
    """Arrow from component a to component b (edge to edge, using bodies not labels).
    end_shift nudges the arrow tip, e.g. to fan several arrows into one server.
    tip=False gives a plain line, for two-way links."""
    a, b = getattr(a, "body", a), getattr(b, "body", b)
    direction = b.get_center() - a.get_center()
    if abs(direction[0]) >= abs(direction[1]):
        start = a.get_right() if direction[0] > 0 else a.get_left()
        end = b.get_left() if direction[0] > 0 else b.get_right()
    else:
        start = a.get_top() if direction[1] > 0 else a.get_bottom()
        end = b.get_bottom() if direction[1] > 0 else b.get_top()
    if not tip:
        return Line(start, end + end_shift, buff=buff, color=color, stroke_width=T.STROKE)
    return Arrow(start, end + end_shift, buff=buff, color=color, stroke_width=T.STROKE,
                 max_tip_length_to_length_ratio=0.12)


class Request(VGroup):
    """A small glowing dot. Pass number=3 to show a packet number on it."""

    def __init__(self, color=T.NORMAL, number=None, **kwargs):
        super().__init__(**kwargs)
        core = 0.17 if number is not None else 0.08
        for r, op in [(core + 0.14, 0.12), (core + 0.07, 0.25), (core, 1.0)]:
            self.add(Dot(radius=r, color=color, fill_opacity=op))
        if number is not None:
            self.add(Text(str(number), font=T.FONT, font_size=20, color=T.BG,
                          weight="BOLD").move_to(self))


def send(arrow, color=T.NORMAL, run_time=1.0, reverse=False, number=None,
         lost_at=None, scale=1.0):
    """Animation: a request dot appears at the arrow's start, travels, and vanishes.
    reverse=True  sends it back along the same arrow (e.g. a response / ACK).
    number=3      shows a packet number on the dot.
    lost_at=0.5   the dot stops halfway, turns red and fades out (a lost packet).
    scale=0.6     smaller dot, e.g. for acknowledgements."""
    start, end = arrow.get_start(), arrow.get_end()
    if reverse:
        start, end = end, start
    dot = Request(color, number).scale(scale).move_to(start)
    if lost_at is None:
        return Succession(
            FadeIn(dot, run_time=0.1 * run_time),
            MoveAlongPath(dot, Line(start, end), run_time=0.8 * run_time, rate_func=linear),
            FadeOut(dot, run_time=0.1 * run_time),
        )
    stop = start + (end - start) * lost_at
    return Succession(
        FadeIn(dot, run_time=0.1 * run_time),
        MoveAlongPath(dot, Line(start, stop), run_time=0.5 * run_time, rate_func=linear),
        dot.animate(run_time=0.15 * run_time).set_color(T.FAILURE),
        FadeOut(dot, shift=np.array([0, -0.4, 0]), run_time=0.25 * run_time),
    )


class Document(Component):
    def __init__(self, name="Document", color=T.NORMAL, **kwargs):
        w, h, fold = 0.9, 1.15, 0.25
        page = Polygon(
            [-w / 2, h / 2, 0], [w / 2 - fold, h / 2, 0], [w / 2, h / 2 - fold, 0],
            [w / 2, -h / 2, 0], [-w / 2, -h / 2, 0],
            stroke_color=color, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1,
        )
        corner = Polygon([w / 2 - fold, h / 2, 0], [w / 2 - fold, h / 2 - fold, 0],
                         [w / 2, h / 2 - fold, 0], stroke_color=color, stroke_width=2)
        lines = VGroup(*[Line(LEFT * 0.28, RIGHT * (0.28 - 0.12 * (i % 2))) for i in range(4)])
        lines.arrange(DOWN, buff=0.15, aligned_edge=LEFT).set_stroke(T.MUTED, 2)
        lines.move_to(page).shift(DOWN * 0.08)
        super().__init__(VGroup(page, corner, lines), name, **kwargs)
        self.page = page


class LLM(Component):
    def __init__(self, name="LLM", color=T.NORMAL, **kwargs):
        box = RoundedRectangle(width=1.5, height=1.1, corner_radius=0.25,
                               stroke_color=color, stroke_width=T.STROKE,
                               fill_color=T.PANEL, fill_opacity=1)
        spark = Star(n=4, outer_radius=0.3, inner_radius=0.09, stroke_width=0,
                     fill_color=T.PROGRESS, fill_opacity=1).move_to(box)
        super().__init__(VGroup(box, spark), name, **kwargs)
        self.box = box


class Step(Component):
    """A box in a pipeline diagram with its name inside.
    .mark(color) recolors instantly; .set_state(color) animates it."""

    def __init__(self, name, width=1.8, height=0.8, color=T.NORMAL, size=22, **kwargs):
        box = RoundedRectangle(width=width, height=height, corner_radius=0.12,
                               stroke_color=color, stroke_width=T.STROKE,
                               fill_color=T.PANEL, fill_opacity=1)
        text = Text(name, font=T.FONT, font_size=size, color=T.FG)
        if text.width > width - 0.2:
            text.scale_to_fit_width(width - 0.2)
        text.move_to(box)
        super().__init__(VGroup(box, text), None, **kwargs)
        self.box, self.text = box, text

    @staticmethod
    def _paint(step, color):
        if color == T.NORMAL:
            step.box.set_stroke(T.NORMAL).set_fill(T.PANEL, opacity=1)
        else:
            step.box.set_stroke(color).set_fill(color, opacity=0.25)

    def mark(self, color):
        self._paint(self, color)
        return self

    def set_state(self, color):
        """Animation: light the step up (T.SUCCESS done, T.PROGRESS current,
        T.FAILURE broken, T.NORMAL reset). Animates the whole step to keep layering."""
        self.generate_target()
        self._paint(self.target, color)
        return MoveToTarget(self)


class Vector(VGroup):
    """An embedding: a row of cells shaded by value. Same seed -> same vector;
    noise > 0 gives a slightly different, 'similar' vector."""

    def __init__(self, cells=8, seed=0, noise=0.0, color=T.NORMAL, size=0.3, **kwargs):
        super().__init__(**kwargs)
        rng = np.random.RandomState(seed)
        values = rng.uniform(0.15, 1.0, cells)
        if noise:
            values = np.clip(values + np.random.RandomState(seed + 1000).normal(0, noise, cells), 0.1, 1.0)
        for v in values:
            self.add(Rectangle(width=size, height=size, stroke_color=color, stroke_width=1.5,
                               fill_color=color, fill_opacity=float(v)))
        self.arrange(RIGHT, buff=0)


class CodeSnippet(VGroup):
    """One or two lines of highlighted Python on a dark panel. Keep it short:
    it illustrates the idea, the narration explains it."""

    def __init__(self, code, max_width=9.0, size=22, **kwargs):
        super().__init__(**kwargs)
        block = Code(code_string=code, language="python", formatter_style="github-dark",
                     add_line_numbers=False, background="rectangle",
                     background_config={"fill_color": "#161B22", "stroke_color": T.MUTED,
                                        "stroke_width": 1.5, "buff": 0.2},
                     paragraph_config={"font": "DejaVu Sans Mono", "font_size": size})
        if block.width > max_width:
            block.scale_to_fit_width(max_width)
        self.add(block)


class CodeBlock(VGroup):
    """Multi-line highlighted code in any Pygments language (python, javascript, sql,
    yaml, dockerfile, protobuf, http, bash...) on a dark panel, with an optional
    filename tab. .lines[i] is line i (reveal lines one by one with FadeIn);
    .mark(i, j=None, color) returns a box around lines i..j to Create.
    Keep it to ~12 short lines on a Reel; it scales down to max_width."""

    def __init__(self, code, language="python", filename=None, max_width=7.2, size=22, **kwargs):
        super().__init__(**kwargs)
        block = Code(code_string=code, language=language, formatter_style="github-dark",
                     add_line_numbers=False, background="rectangle",
                     background_config={"fill_color": "#161B22", "stroke_color": T.MUTED,
                                        "stroke_width": 1.5, "buff": 0.25},
                     paragraph_config={"font": "DejaVu Sans Mono", "font_size": size})
        if block.width > max_width:
            block.scale_to_fit_width(max_width)
        self.block, self.lines = block, block.code_lines
        self.add(block)
        if filename:
            t = Text(filename, font="DejaVu Sans Mono", font_size=18, color=T.MUTED)
            tab = RoundedRectangle(width=t.width + 0.4, height=t.height + 0.2, corner_radius=0.08,
                                   stroke_color=T.MUTED, stroke_width=1.5, fill_color="#161B22", fill_opacity=1)
            t.move_to(tab)
            g = VGroup(tab, t).next_to(block, UP, buff=0.0).align_to(block, LEFT).shift(RIGHT * 0.15)
            self.tab = g
            self.add(g)

    def mark(self, i, j=None, color=T.PROGRESS):
        from manim import SurroundingRectangle
        rows = self.lines[i:(j if j is not None else i) + 1]
        return SurroundingRectangle(VGroup(*rows), color=color, buff=0.06, corner_radius=0.05)


class ToolCard(VGroup):
    """A tool's name (and optional kind), then pros in green and cons in red.
    Reveal piece by piece: .header first, then each of .pro_rows / .con_rows."""

    def __init__(self, name, pros=(), cons=(), kind=None, width=5.4, size=22, **kwargs):
        super().__init__(**kwargs)
        head = VGroup(Text(name, font=T.FONT, font_size=size + 8, color=T.FG, weight="BOLD"))
        if kind:
            head.add(Text(kind, font=T.FONT, font_size=size - 2, color=T.MUTED))
            head.arrange(RIGHT, buff=0.25, aligned_edge=DOWN)

        def row(text, color):
            return VGroup(Dot(radius=0.06, color=color),
                          Text(text, font=T.FONT, font_size=size, color=T.FG)).arrange(RIGHT, buff=0.2)

        self.pro_rows = VGroup(*[row(t, T.SUCCESS) for t in pros])
        self.con_rows = VGroup(*[row(t, T.FAILURE) for t in cons])
        body = VGroup(head, *self.pro_rows, *self.con_rows).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        frame = RoundedRectangle(width=max(width, body.width + 0.6), height=body.height + 0.6,
                                 corner_radius=0.15, stroke_color=T.NORMAL, stroke_width=2,
                                 fill_color=T.PANEL, fill_opacity=1)
        body.move_to(frame).align_to(frame, LEFT).shift(RIGHT * 0.3)
        self.frame = frame
        self.header = VGroup(frame, head)
        self.add(frame, body)


class Bucket(Component):
    """Open-topped container holding up to `capacity` tokens (dots).
    .take() empties the top token, .refill(n) restores n tokens; both return
    animations and keep .count up to date."""

    def __init__(self, capacity=10, cols=5, name="Token bucket", color=T.NORMAL, **kwargs):
        rows = -(-capacity // cols)
        step = 0.34
        w, h = cols * step + 0.3, rows * step + 0.45
        walls = VGroup(Line([-w / 2, h / 2, 0], [-w / 2, -h / 2, 0]), Line([-w / 2, -h / 2, 0], [w / 2, -h / 2, 0]),
                       Line([w / 2, -h / 2, 0], [w / 2, h / 2, 0])).set_stroke(color, T.STROKE)
        tokens = VGroup()
        for i in range(capacity):
            r, c = divmod(i, cols)
            tokens.add(Dot(radius=0.12, color=T.PROGRESS).move_to(
                [-w / 2 + 0.15 + step * (c + 0.5), -h / 2 + 0.1 + step * (r + 0.5), 0]))
        super().__init__(VGroup(walls, tokens), name, **kwargs)
        self.tokens, self.capacity, self.count = tokens, capacity, capacity

    def take(self):
        """Animation: remove the top token (call only when .count > 0)."""
        self.count -= 1
        return self.tokens[self.count].animate.set_opacity(0)

    def refill(self, n=None):
        """Animation: add back n tokens (default: fill up)."""
        n = self.capacity - self.count if n is None else min(n, self.capacity - self.count)
        anims = [self.tokens[i].animate.set_opacity(1) for i in range(self.count, self.count + n)]
        self.count += n
        return AnimationGroup(*anims, lag_ratio=0.15) if anims else Wait(0.01)

    def empty(self):
        """Start with no tokens (instant)."""
        for t in self.tokens:
            t.set_opacity(0)
        self.count = 0
        return self


def heading(text):
    """Scene heading: top-left corner (landscape) or centred at the top of the
    stage (vertical Reels, below Instagram's top bar)."""
    h = title(text).scale(0.7)
    if T.is_vertical():
        if h.width > T.STAGE_W:
            h.scale_to_fit_width(T.STAGE_W)
        return h.move_to(UP * (T.STAGE_TOP - h.height / 2))
    return h.to_corner(UL, buff=0.45)


def stage(y=0.0):
    """Point on the vertical Reel stage: stage(0) is its centre, stage(1) one unit up."""
    return np.array([0.0, T.STAGE_Y + y, 0.0])


def bubble(text, color=T.FG, size=26):
    """Text in a rounded box (speech bubble, message)."""
    t = label(text, size=size, color=color)
    box = RoundedRectangle(width=t.width + 0.5, height=t.height + 0.4, corner_radius=0.15,
                           stroke_color=color, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
    return VGroup(box, t.move_to(box))


def chip(text, color=T.NORMAL, size=22):
    """Small tinted tag."""
    t = label(text, size=size, color=T.FG)
    box = RoundedRectangle(width=t.width + 0.4, height=t.height + 0.25, corner_radius=0.12,
                           stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=0.15)
    return VGroup(box, t.move_to(box))


def text_panel(lines, color=T.NORMAL, width=4.6, mono=False, size=20):
    """Panel of text lines; lines = [(text, color), ...]. mono=True for code/HTTP."""
    font = "DejaVu Sans Mono" if mono else T.FONT
    rows = VGroup(*[Text(l, font=font, font_size=size, color=c) for l, c in lines])
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    frame = RoundedRectangle(width=max(width, rows.width + 0.6), height=rows.height + 0.6, corner_radius=0.12,
                             stroke_color=color, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
    rows.move_to(frame).align_to(frame, LEFT).shift(RIGHT * 0.3)
    return VGroup(frame, rows)


class LoadBalancer(Component):
    """A box with a splitter icon: one line in, fanning out to three."""

    def __init__(self, name="Load balancer", color=T.NORMAL, **kwargs):
        box = RoundedRectangle(width=1.3, height=1.0, corner_radius=0.15,
                               stroke_color=color, stroke_width=T.STROKE,
                               fill_color=T.PANEL, fill_opacity=1)
        hub = np.array([-0.1, 0, 0])
        icon = VGroup(Line([-0.42, 0, 0], hub),
                      *[Line(hub, [0.38, y, 0]) for y in (0.27, 0, -0.27)],
                      Dot(hub, radius=0.06, color=T.FG))
        icon.set_stroke(T.FG, 2.5).move_to(box)
        super().__init__(VGroup(box, icon), name, **kwargs)
        self.box = box


class CDN(Component):
    """A globe: an edge network / content delivery network node."""

    def __init__(self, name="CDN", color=T.NORMAL, radius=0.5, **kwargs):
        ball = Circle(radius=radius, stroke_color=color, stroke_width=T.STROKE,
                      fill_color=T.PANEL, fill_opacity=1)
        grid = VGroup(Ellipse(width=radius, height=2 * radius),
                      Line(LEFT * radius, RIGHT * radius),
                      Ellipse(width=2 * radius, height=0.7 * radius).shift(UP * radius * 0.45),
                      Ellipse(width=2 * radius, height=0.7 * radius).shift(DOWN * radius * 0.45))
        grid.set_stroke(color, 1.5).set_fill(opacity=0)
        # Clip the latitude ellipses to the ball by shrinking them in x near the poles.
        grid[2].stretch(0.8, 0)
        grid[3].stretch(0.8, 0)
        super().__init__(VGroup(ball, grid), name, **kwargs)
        self.ball = ball


class UserCounter(VGroup):
    """Corner badge showing the current user count. .to("10K") returns an
    animation that swaps the number (with a small pulse)."""

    def __init__(self, value="1", color=T.PROGRESS, **kwargs):
        super().__init__(**kwargs)
        self.color = color
        self.caption = label("Users", size=22, color=T.MUTED)
        self.value = Text(value, font=T.FONT, font_size=34, color=color, weight="BOLD")
        row = VGroup(self.caption, self.value).arrange(RIGHT, buff=0.2, aligned_edge=DOWN)
        self.frame = RoundedRectangle(width=2.6, height=row.height + 0.35, corner_radius=0.12,
                                      stroke_color=color, stroke_width=2,
                                      fill_color=T.PANEL, fill_opacity=1)
        row.move_to(self.frame)
        self.add(self.frame, self.caption, self.value)

    def to(self, value, run_time=0.5):
        from manim import Transform
        new = Text(value, font=T.FONT, font_size=34, color=self.color, weight="BOLD")
        new.move_to(self.value).align_to(self.value, LEFT)
        return Transform(self.value, new, run_time=run_time)


class AttentionGrid(VGroup):
    """n x n heatmap of attention weights: cell (i, j) = how much word i looks at word j.
    labels=[...] adds the words on the left (rows) and on top (columns, rotated).
    .cells[i][j] is one cell. .paint(m) fills instantly; .set_weights(m) and
    .mask_causal() return animations; .outline_cell(i, j) returns a highlight square."""

    def __init__(self, n, labels=None, cell=0.36, color=T.NORMAL, size=18, **kwargs):
        super().__init__(**kwargs)
        self.n, self.color, self.cell = n, color, cell
        self.cells = VGroup(*[
            VGroup(*[Square(cell, stroke_color=T.MUTED, stroke_width=1,
                            fill_color=color, fill_opacity=0) for _ in range(n)]).arrange(RIGHT, buff=0)
            for _ in range(n)
        ]).arrange(DOWN, buff=0)
        self.add(self.cells)
        self.row_labels, self.col_labels = VGroup(), VGroup()
        if labels:
            self.row_labels = VGroup(*[
                Text(w, font=T.FONT, font_size=size, color=T.FG).next_to(row, LEFT, buff=0.15)
                for w, row in zip(labels, self.cells)])
            self.col_labels = VGroup(*[
                Text(w, font=T.FONT, font_size=size, color=T.FG).rotate(PI / 2)
                .next_to(self.cells[0][j], UP, buff=0.15) for j, w in enumerate(labels)])
            self.add(self.row_labels, self.col_labels)

    def paint(self, m, color=None):
        for i, row in enumerate(self.cells):
            for j, c in enumerate(row):
                c.set_fill(color or self.color, opacity=float(m[i][j]))
        return self

    def set_weights(self, m, color=None, rows=None, lag_ratio=0.0):
        """Animation: fade cells to the weights in m (values 0-1). rows=[7] only touches row 7."""
        rows = range(self.n) if rows is None else rows
        return AnimationGroup(*[
            AnimationGroup(*[c.animate.set_fill(color or self.color, opacity=float(m[i][j]))
                             for j, c in enumerate(self.cells[i])])
            for i in rows], lag_ratio=lag_ratio)

    def mask_causal(self):
        """Animation: grey out the upper triangle (a word can't see words after it)."""
        return AnimationGroup(*[self.cells[i][j].animate.set_fill(T.MUTED, opacity=0.55)
                                for i in range(self.n) for j in range(i + 1, self.n)])

    def outline_cell(self, i, j, color=T.PROGRESS):
        return Square(self.cell, stroke_color=color, stroke_width=4).move_to(self.cells[i][j])


class Chip(VGroup):
    """FPGA-style chip: a rows x cols grid of logic blocks with routing channels
    (thin lines) between them, switch boxes where channels cross, and I/O pins
    on the edge. Parts: .frame, .blocks, .channels, .switches, .pins.
    .block(r, c) is one block; .wire((r1, c1), (r2, c2)) returns a routed path
    along the channels; .light(cells, color) animates blocks (whole chip, to keep layering)."""

    def __init__(self, rows=5, cols=7, cell=0.5, gap=0.32, color=T.NORMAL, **kwargs):
        super().__init__(**kwargs)
        self.rows, self.cols = rows, cols
        pitch = cell + gap
        w, h = cols * pitch + gap, rows * pitch + gap
        self.frame = RoundedRectangle(width=w + 0.3, height=h + 0.3, corner_radius=0.12,
                                      stroke_color=T.FG, stroke_width=T.STROKE,
                                      fill_color=T.PANEL, fill_opacity=1)
        x0, y0 = -w / 2 + gap + cell / 2, h / 2 - gap - cell / 2
        self._xs = [x0 + c * pitch for c in range(cols)]
        self._ys = [y0 - r * pitch for r in range(rows)]
        # channel centre lines: index i sits before block i (i = 0 .. n)
        self._cx = [-w / 2 + gap / 2 + i * pitch for i in range(cols + 1)]
        self._cy = [h / 2 - gap / 2 - i * pitch for i in range(rows + 1)]
        self.blocks = VGroup(*[
            Square(cell, stroke_color=color, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
            .move_to([x, y, 0]) for y in self._ys for x in self._xs])
        self.channels = VGroup(
            *[Line([x, h / 2, 0], [x, -h / 2, 0]) for x in self._cx],
            *[Line([-w / 2, y, 0], [w / 2, y, 0]) for y in self._cy],
        ).set_stroke(T.MUTED, 1, opacity=0.5)
        self.switches = VGroup(*[
            Square(gap * 0.45, stroke_width=0, fill_color=T.MUTED, fill_opacity=0.8)
            .rotate(PI / 4).move_to([x, y, 0]) for y in self._cy for x in self._cx])
        pins = VGroup()
        for x in self._xs:
            for y in (h / 2 + 0.15, -h / 2 - 0.15):
                pins.add(Rectangle(width=0.14, height=0.2).move_to([x, y + np.sign(y) * 0.1, 0]))
        for y in self._ys:
            for x in (-w / 2 - 0.15, w / 2 + 0.15):
                pins.add(Rectangle(width=0.2, height=0.14).move_to([x + np.sign(x) * 0.1, y, 0]))
        self.pins = pins.set_stroke(T.FG, 1.5).set_fill(T.MUTED, opacity=1)
        self.add(self.pins, self.frame, self.channels, self.switches, self.blocks)

    def block(self, r, c):
        return self.blocks[r * self.cols + c]

    def wire(self, a, b, color=T.PROGRESS, width=4):
        """A path from block a=(r, c) to block b along the channels (Manhattan routing)."""
        from manim import VMobject
        (r1, c1), (r2, c2) = a, b
        A, B = self.block(r1, c1), self.block(r2, c2)
        right = c2 >= c1
        start = A.get_right() if right else A.get_left()
        end = B.get_left() if right else B.get_right()
        # read channel positions from the live mobjects, so moving/scaling the chip works
        cx = lambda i: self.channels[i].get_center()[0]
        cy = lambda j: self.channels[self.cols + 1 + j].get_center()[1]
        x1 = cx(c1 + 1) if right else cx(c1)
        x2 = cx(c2) if right else cx(c2 + 1)
        y = cy(r2) if r2 > r1 else cy(r2 + 1) if r2 < r1 else cy(r1)
        ys, ye = start[1], end[1]
        pts = [start, [x1, ys, 0], [x1, y, 0], [x2, y, 0], [x2, ye, 0], end]
        path = VMobject().set_points_as_corners([np.array(p, dtype=float) for p in pts])
        path.set_stroke(color, width)
        return path

    def light(self, cells, color=T.SUCCESS, opacity=0.6):
        """Animation: fill the given (r, c) blocks with a color (T.PANEL resets)."""
        self.generate_target()
        for r, c in cells:
            b = self.target.blocks[r * self.cols + c]
            b.set_fill(color, opacity=1 if color == T.PANEL else opacity).set_stroke(
                T.NORMAL if color == T.PANEL else color)
        return MoveToTarget(self)
