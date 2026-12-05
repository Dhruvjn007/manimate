"""Shared visuals for the DSA playlist Reels (vertical 9:16). Reuse these in every
dsaNN video instead of redefining per video.

    ArrayRow(values)      – boxes with indices; .cell(i), .highlight(i, color), .reset(i)
    Pointer(name, color)  – labelled arrow above (or below) a cell; .at(cell) / .to(cell)
    HashMapPanel(title)   – key -> value table that grows; .put(k, v), .flash(k, color)
    CodeBlock(lines)      – multi-line Python-like pseudocode; .focus(i) moves a highlight bar
    complexity(time, space) – the two "Time O(..)" / "Space O(..)" chips
    intro_card(number, title, topic, difficulty, source="LeetCode")
    followup_card(question, hint)

Stage: x in [-3.6, 3.6], y in [-1.9, 5.1] (see common/reel.py).
"""
import re

from manim import (DOWN, UP, LEFT, RIGHT, VGroup, Square, Rectangle, RoundedRectangle, Arrow, Text,
                   MoveToTarget, Indicate, FadeIn, ORIGIN)

from common import theme as T
from common.components import label, chip

MONO = "DejaVu Sans Mono"
KEYWORDS = ["for", "in", "if", "elif", "else", "return", "while", "def", "and", "or", "not", "None",
            "True", "False", "break", "continue"]


# ---------- arrays ----------

class ArrayRow(VGroup):
    """Row of value boxes with muted indices underneath. Animate whole cells (lesson 11)."""

    def __init__(self, values, size=0.85, buff=0.08, font_size=34, show_index=True, color=T.NORMAL, **kwargs):
        super().__init__(**kwargs)
        self.color = color
        self.cells = VGroup()
        for v in values:
            box = Square(side_length=size, stroke_color=color, stroke_width=T.STROKE,
                         fill_color=T.PANEL, fill_opacity=1)
            blank = v is None or str(v) == ""
            t = Text("0" if blank else str(v), font=T.FONT, font_size=font_size, color=T.FG, weight="BOLD",
                     fill_opacity=0 if blank else 1)
            if t.width > size - 0.15:
                t.scale_to_fit_width(size - 0.15)
            cell = VGroup(box, t.move_to(box))
            cell.box, cell.text = box, t
            self.cells.add(cell)
        self.cells.arrange(RIGHT, buff=buff)
        self.add(self.cells)
        self.indices = VGroup()
        if show_index:
            for i, c in enumerate(self.cells):
                self.indices.add(Text(str(i), font=MONO, font_size=22, color=T.MUTED).next_to(c, DOWN, buff=0.12))
            self.add(self.indices)
        if self.width > T.STAGE_W:
            self.scale_to_fit_width(T.STAGE_W)

    def cell(self, i):
        return self.cells[i]

    def highlight(self, idx, color=T.SUCCESS, opacity=0.35):
        """idx: int or list of ints. Returns one animation."""
        idx = [idx] if isinstance(idx, int) else list(idx)
        self.cells.generate_target()
        for i in idx:
            self.cells.target[i][0].set_fill(color, opacity=opacity).set_stroke(color)
        return MoveToTarget(self.cells)

    def reset(self, idx=None):
        idx = range(len(self.cells)) if idx is None else ([idx] if isinstance(idx, int) else idx)
        self.cells.generate_target()
        for i in idx:
            self.cells.target[i][0].set_fill(T.PANEL, opacity=1).set_stroke(self.color)
        return MoveToTarget(self.cells)


class Pointer(VGroup):
    """A short arrow with a name, pointing at a cell from above (side=UP) or below (side=DOWN)."""

    def __init__(self, name, color=T.PROGRESS, side=UP, length=0.55, size=28, **kwargs):
        super().__init__(**kwargs)
        self.side = side
        self.arrow = Arrow(ORIGIN, -side * length, buff=0, color=color, stroke_width=4,
                           max_tip_length_to_length_ratio=0.45)
        self.name = Text(name, font=MONO, font_size=size, color=color, weight="BOLD").next_to(self.arrow, side, buff=0.06)
        self.add(self.arrow, self.name)

    def _place(self, mob, cell, buff):
        mob.next_to(cell, self.side, buff=buff)
        return mob

    def at(self, cell, buff=0.1):
        """Instant placement. For side=DOWN pass extra buff to clear the index labels."""
        return self._place(self, cell, buff)

    def to(self, cell, buff=0.1):
        self.generate_target()
        self._place(self.target, cell, buff)
        return MoveToTarget(self)


# ---------- hash map ----------

class HashMapPanel(VGroup):
    """Titled two-column table (key | value) that grows downward.
    .put(k, v) returns (row, animation); .flash(k, color) returns an animation."""

    def __init__(self, title="seen", headers=("num", "idx"), col_w=1.3, row_h=0.5, size=24, color=T.PROGRESS,
                 **kwargs):
        super().__init__(**kwargs)
        self.col_w, self.row_h, self.size, self.color = col_w, row_h, size, color
        self.title = Text(title, font=MONO, font_size=26, color=color, weight="BOLD")
        self.header = self._row(headers, header=True)
        self.header.next_to(self.title, DOWN, buff=0.15)
        self.rows = {}
        self.add(self.title, self.header)

    def _row(self, vals, header=False):
        g = VGroup()
        for v in vals:
            box = Rectangle(width=self.col_w, height=self.row_h, stroke_color=self.color, stroke_width=1.5,
                            fill_color=self.color if header else T.PANEL, fill_opacity=0.3 if header else 1)
            t = Text(str(v), font=MONO if not header else T.FONT, font_size=self.size - (2 if header else 0),
                     color=T.FG, weight="BOLD" if header else "NORMAL")
            if t.width > self.col_w - 0.12:
                t.scale_to_fit_width(self.col_w - 0.12)
            g.add(VGroup(box, t.move_to(box)))
        return g.arrange(RIGHT, buff=0)

    def put(self, key, value):
        row = self._row((key, value))
        last = list(self.rows.values())[-1] if self.rows else self.header
        row.next_to(last, DOWN, buff=0)
        self.rows[key] = row
        self.add(row)
        self.remove(row)          # caller animates it in
        return row, FadeIn(row, shift=LEFT * 0.3)

    def flash(self, key, color=T.SUCCESS):
        row = self.rows[key]
        row.generate_target()
        for c in row.target:
            c[0].set_fill(color, opacity=0.4).set_stroke(color)
        return MoveToTarget(row)


# ---------- code ----------

def _comment_start(line):
    """Index of a real '#' comment (not inside quotes), or len(line)."""
    q = None
    for i, ch in enumerate(line):
        if q:
            if ch == q:
                q = None
        elif ch in "'\"":
            q = ch
        elif ch == "#":
            return i
    return len(line)


def _code_line(line, size):
    """manim's t2c matches literal substrings (or '[a:b]' slices), so turn regex hits into slices.
    Keywords/numbers are coloured only before the comment, so ranges never overlap."""
    cut = _comment_start(line)
    code = line[:cut]
    t2c = {}
    for pat, col in [(rf"\b{kw}\b", "#FF7B72") for kw in KEYWORDS] + [(r"\b\d+\b", "#79C0FF")]:
        for m in re.finditer(pat, code):
            t2c[f"[{m.start()}:{m.end()}]"] = col
    if cut < len(line):
        t2c[f"[{cut}:{len(line)}]"] = T.MUTED
    return Text(line if line.strip() else ".", font=MONO, font_size=size, color=T.FG,
                t2c=t2c, fill_opacity=1 if line.strip() else 0)


class CodeBlock(VGroup):
    """Python-like pseudocode on a dark panel, one Text per line so lines can be
    revealed (.lines[i]) and focused (.focus(i) slides a highlight bar behind them)."""

    def __init__(self, code, size=24, width=T.STAGE_W, title=None, **kwargs):
        super().__init__(**kwargs)
        raw = code.strip("\n").split("\n")
        self.lines = VGroup()
        for ln in raw:
            indent = len(ln) - len(ln.lstrip(" "))
            t = _code_line(ln.strip(), size)
            t.indent = indent
            self.lines.add(t)
        self.lines.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        char_w = Text("m" * 10, font=MONO, font_size=size).width / 10
        for t in self.lines:
            t.shift(RIGHT * t.indent * char_w)
        if self.lines.width > width - 0.6:
            self.lines.scale_to_fit_width(width - 0.6)
        self.frame = RoundedRectangle(width=width, height=self.lines.height + 0.6, corner_radius=0.15,
                                      stroke_color=T.MUTED, stroke_width=1.5, fill_color="#161B22", fill_opacity=1)
        self.lines.move_to(self.frame).align_to(self.frame, LEFT).shift(RIGHT * 0.3)
        self.bar = Rectangle(width=width - 0.16, height=self.lines[0].height + 0.16, stroke_width=0,
                             fill_color=T.PROGRESS, fill_opacity=0.0)
        self.bar.move_to([self.frame.get_center()[0], self.lines[0].get_center()[1], 0])
        self.add(self.frame, self.bar, self.lines)
        if title:
            self.title = label(title, size=24, color=T.MUTED).next_to(self.frame, UP, buff=0.12).align_to(self.frame, LEFT)
            self.add(self.title)

    def focus(self, i, color=T.PROGRESS):
        """Animate the highlight bar onto line i (or a list of lines)."""
        idx = [i] if isinstance(i, int) else list(i)
        top = self.lines[idx[0]].get_top()[1] + 0.08
        bot = self.lines[idx[-1]].get_bottom()[1] - 0.08
        self.generate_target()
        b = self.target.bar
        b.stretch_to_fit_height(top - bot).set_fill(color, opacity=0.18)
        b.move_to([self.frame.get_center()[0], (top + bot) / 2, 0])
        return MoveToTarget(self)

    def unfocus(self):
        self.generate_target()
        self.target.bar.set_fill(opacity=0)
        return MoveToTarget(self)


# ---------- cards ----------

def complexity(time, space, size=30):
    """Two chips side by side: Time O(..) (yellow) and Space O(..) (blue)."""
    g = VGroup(chip(f"Time  {time}", T.PROGRESS, size=size), chip(f"Space  {space}", T.NORMAL, size=size))
    return g.arrange(RIGHT, buff=0.3)


def _fit(m, w=T.STAGE_W):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m


def intro_card(number, title, topic, difficulty, source="LeetCode", series_no=None, series_total=None):
    """Badge ('LeetCode #1'), big title, topic + difficulty chips. Returns VGroup with
    .badge .title .tags .series (laid out around y=2..4.5)."""
    dcol = {"Easy": T.SUCCESS, "Medium": T.PROGRESS, "Hard": T.FAILURE}.get(difficulty, T.NORMAL)
    badge = chip(f"{source} #{number}", T.PROGRESS, size=40)
    t = _fit(Text(title, font=T.FONT, font_size=72, color=T.FG, weight="BOLD"))
    tags = VGroup(chip(topic, T.NORMAL, size=28), chip(difficulty, dcol, size=28)).arrange(RIGHT, buff=0.3)
    g = VGroup(badge, t, tags).arrange(DOWN, buff=0.5)
    g.badge, g.title, g.tags = badge, t, tags
    g.series = VGroup()
    if series_no:
        g.series = label(f"DSA Playlist  ·  {series_no:02d} / {series_total}", size=24, color=T.MUTED)
        g.series.next_to(g, UP, buff=0.6)
        g.add(g.series)
    return g


def followup_card(question, hint=None, width=T.STAGE_W):
    """Yellow-bordered card: 'Follow-up' + question lines (+ optional hint)."""
    head = Text("Follow-up", font=T.FONT, font_size=36, color=T.PROGRESS, weight="BOLD")
    q = VGroup(*[label(s, size=30) for s in question.split("\n")]).arrange(DOWN, buff=0.15)
    body = VGroup(head, q).arrange(DOWN, buff=0.35)
    if hint:
        body.add(label(f"Hint: {hint}", size=26, color=T.MUTED).next_to(q, DOWN, buff=0.35))
    _fit(body, width - 0.6)
    frame = RoundedRectangle(width=width, height=body.height + 0.8, corner_radius=0.2, stroke_color=T.PROGRESS,
                             stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    card = VGroup(frame, body.move_to(frame))
    card.head, card.q = head, q
    card.hint = body[2] if hint else VGroup()
    return card
