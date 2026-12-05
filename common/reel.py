"""Helpers for the vertical System Design Playlist Reels (9:16).

Layout: the frame is 8 x 14.22 units. Keep diagrams on the stage:
x in [-3.6, 3.6], y in [T.STAGE_BOTTOM, T.STAGE_TOP] = [-1.9, 5.1].
heading() sits at the top of the stage (y ~ 4.8); captions are burned in below y = -2.
"""
from manim import (DOWN, UP, LEFT, RIGHT, VGroup, Circle, Dot, RoundedRectangle, Arrow, Text,
                   FadeIn, FadeOut, Write, Indicate, LaggedStart)

import numpy as np

from common import theme as T
from common.components import label, chip, heading
from common.narration import NarratedScene


class Reel(NarratedScene):
    def clear(self, run_time=0.6, keep=()):
        gone = [m for m in self.mobjects if m not in keep]
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)

    def outro(self, seg_id, recap_items, next_title, part):
        """Last beat of every video: recap chips, then 'Next: ...' + 'Follow for Part N'."""
        h = heading("Quick recap")
        items = VGroup(*[chip(t, c, size=28) for t, c in recap_items]).arrange(DOWN, buff=0.25)
        items.move_to(UP * 2.4)
        nxt = VGroup(label("Next:", size=26, color=T.MUTED),
                     label(next_title, size=30, color=T.PROGRESS)).arrange(DOWN, buff=0.12)
        if nxt.width > T.STAGE_W:
            nxt.scale_to_fit_width(T.STAGE_W)
        nxt.move_to(DOWN * 0.15)
        follow = Text(f"Follow for Part {part}", font=T.FONT, font_size=44, color=T.SUCCESS, weight="BOLD")
        follow.move_to(DOWN * 1.35)
        with self.voiceover(seg_id):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(i, shift=UP * 0.2) for i in items], lag_ratio=0.3), run_time=1.4)
            self.until(0.6)
            self.play(FadeIn(nxt, shift=UP * 0.2), run_time=0.5)
            self.until(0.78)
            self.play(FadeIn(follow, scale=0.9), run_time=0.5)
            self.play(Indicate(follow, color=T.SUCCESS), run_time=0.7)
        self.wait(0.5)


def person(name, color=T.NORMAL, hat=False, size=1.5):
    """A simple round figure (cook, waiter, user) with a label underneath."""
    head = Circle(radius=0.32, stroke_color=color, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    parts = VGroup(head)
    if hat:
        parts.add(RoundedRectangle(width=0.5, height=0.28, corner_radius=0.08, stroke_color=T.FG, stroke_width=2,
                                   fill_color=T.FG, fill_opacity=0.9).next_to(head, UP, buff=-0.05))
    parts.scale(size)
    g = VGroup(parts)
    if name:
        g.add(label(name, size=26, color=color).next_to(parts, DOWN, buff=0.12))
    g.body = parts
    return g


def crowd(n, cols, color=T.NORMAL, r=0.07, buff=0.12):
    return VGroup(*[Dot(radius=r, color=color) for _ in range(n)]).arrange_in_grid(cols=cols, buff=buff)


def varrow(a, b, color=T.MUTED, buff=0.12, start=None, end=None):
    """Arrow between two components' bodies with a visible tip even when short.
    Uses bottom->top (or top->bottom) edges for vertical layouts, sides otherwise."""
    a_, b_ = getattr(a, "body", a), getattr(b, "body", b)
    d = b_.get_center() - a_.get_center()
    if start is None or end is None:
        if abs(d[1]) >= abs(d[0]) * 0.6:
            s, e = (a_.get_bottom(), b_.get_top()) if d[1] < 0 else (a_.get_top(), b_.get_bottom())
        else:
            s, e = (a_.get_right(), b_.get_left()) if d[0] > 0 else (a_.get_left(), b_.get_right())
        start = s if start is None else start
        end = e if end is None else end
    return Arrow(start, end, buff=buff, color=color, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.25)


def fan(n_users=3, n_servers=3, middle=None, y_users=4.0, y_mid=2.5, y_srv=0.6, server_names=None,
        user_scale=0.7, server_scale=0.85):
    """Users row -> one middle box (load balancer, gateway...) -> servers row, top to bottom.
    middle: a component (default LoadBalancer). Returns a VGroup with .users .mid .servers .ins .outs."""
    from common.components import Client, Server, LoadBalancer
    users = VGroup(*[Client(None) for _ in range(n_users)]).scale(user_scale).arrange(RIGHT, buff=0.6)
    users.move_to(UP * y_users)
    mid = middle if middle is not None else LoadBalancer("Load balancer")
    mid.move_to(UP * y_mid)
    if getattr(mid, "name_label", None) is not None:
        mid.name_label.next_to(mid.body, RIGHT, buff=0.25)
    servers = VGroup(*[Server(None) for _ in range(n_servers)]).scale(server_scale).arrange(RIGHT, buff=0.6)
    servers.move_to(UP * y_srv)
    if server_names:
        for s, n in zip(servers, server_names):
            s.name_label = label(n, size=24).next_to(s.body, DOWN, buff=0.12)
            s.add(s.name_label)
    mb = getattr(mid, "body", mid)
    ins = VGroup(*[varrow(u, mb, start=u.body.get_bottom(), end=mb.get_top()) for u in users])
    outs = VGroup(*[varrow(mb, s, start=mb.get_bottom(), end=s.body.get_top()) for s in servers])
    g = VGroup(users, ins, mid, outs, servers)
    g.users, g.mid, g.servers, g.ins, g.outs = users, mid, servers, ins, outs
    return g


class Meter(VGroup):
    """Horizontal bar with a name on the left: CPU load, cost, progress.
    .set(frac, color) returns an animation; color defaults by level (green/yellow/red)."""

    def __init__(self, name, width=3.2, height=0.32, frac=0.0, color=None, size=24, **kwargs):
        from manim import Rectangle
        super().__init__(**kwargs)
        self.w, self.fixed = width, color
        self.frame = RoundedRectangle(width=width, height=height, corner_radius=0.06, stroke_color=T.MUTED,
                                      stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
        self.bar = Rectangle(width=width, height=height * 0.8, stroke_width=0, fill_opacity=1)
        self.name = label(name, size=size, color=T.FG).next_to(self.frame, LEFT, buff=0.2)
        self._paint(self.bar, frac)
        self.add(self.name, self.frame, self.bar)

    def _paint(self, bar, frac):
        frac = max(frac, 0.001)
        color = self.fixed or (T.SUCCESS if frac < 0.6 else T.PROGRESS if frac < 0.85 else T.FAILURE)
        bar.stretch_to_fit_width(self.w * frac).set_fill(color)
        bar.move_to(self.frame).align_to(self.frame, LEFT)

    def set(self, frac):
        from manim import MoveToTarget
        self.generate_target()
        self._paint(self.target.bar, frac)
        return MoveToTarget(self)


class Lifelines(VGroup):
    """Sequence diagram: named boxes on top, dashed lifelines going down (time flows down).
    .msg(i, j, y, text, color) builds an arrow (+ label) from lane i to lane j at height y.
    .x(i) is lane i's x position."""

    def __init__(self, names, xs=None, top=4.3, bottom=-1.6, colors=None, size=26, **kwargs):
        from manim import DashedLine
        super().__init__(**kwargs)
        n = len(names)
        xs = xs or [(-2.4 + 4.8 * i / (n - 1)) if n > 1 else 0 for i in range(n)]
        colors = colors or [T.NORMAL] * n
        self.xs, self.heads, self.lines = xs, VGroup(), VGroup()
        for name, x, c in zip(names, xs, colors):
            t = label(name, size=size, color=T.FG)
            box = RoundedRectangle(width=max(1.5, t.width + 0.4), height=0.6, corner_radius=0.1, stroke_color=c,
                                   stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
            head = VGroup(box, t.move_to(box)).move_to([x, top, 0])
            self.heads.add(head)
            self.lines.add(DashedLine([x, top - 0.3, 0], [x, bottom, 0], dash_length=0.12, color=T.MUTED,
                                      stroke_width=2))
        self.add(self.lines, self.heads)

    def x(self, i):
        return self.xs[i]

    def msg(self, i, j, y, text=None, color=T.NORMAL, size=24, dashed=False):
        from manim import DashedLine
        start, end = np.array([self.xs[i], y, 0]), np.array([self.xs[j], y, 0])
        a = Arrow(start, end, buff=0.05, color=color, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.08)
        if dashed:
            a = DashedLine(start, end, color=color, stroke_width=T.STROKE).add_tip(tip_length=0.2)
        g = VGroup(a)
        if text:
            g.add(label(text, size=size, color=color).next_to(a, UP, buff=0.06))
        g.arrow = a
        return g


class Table(VGroup):
    """A small data table: header row + rows of text. .cells[r][c] (r=0 is the header),
    .rows[r] is one full row (body rows start at 1), .highlight(r, color) returns an animation."""

    def __init__(self, headers, rows, col_w=1.6, row_h=0.5, size=22, color=T.NORMAL, **kwargs):
        from manim import Rectangle
        super().__init__(**kwargs)
        self.color = color
        all_rows = [headers] + [list(r) for r in rows]
        self.rows, self.cells = VGroup(), []
        widths = col_w if isinstance(col_w, (list, tuple)) else [col_w] * len(headers)
        for r, vals in enumerate(all_rows):
            row, cells = VGroup(), []
            x = 0
            for c, v in enumerate(vals):
                w = widths[c]
                box = Rectangle(width=w, height=row_h, stroke_color=color, stroke_width=1.5,
                                fill_color=color if r == 0 else T.PANEL, fill_opacity=0.35 if r == 0 else 1)
                box.move_to([x + w / 2, -r * row_h, 0])
                t = Text(str(v), font=T.FONT, font_size=size, color=T.FG, weight="BOLD" if r == 0 else "NORMAL")
                if t.width > w - 0.15:
                    t.scale_to_fit_width(w - 0.15)
                t.move_to(box)
                cell = VGroup(box, t)
                cell.box, cell.text = box, t
                row.add(cell)
                cells.append(cell)
                x += w
            self.rows.add(row)
            self.cells.append(cells)
        self.add(self.rows)
        self.center()

    def highlight(self, r, color=T.SUCCESS, opacity=0.35):
        """Animate the whole row (animating only the boxes would pull them in front of the text)."""
        from manim import MoveToTarget
        row = self.rows[r]
        row.generate_target()
        for c in row.target:
            c[0].set_fill(color, opacity=opacity).set_stroke(color)
        return MoveToTarget(row)


def big_text(text, color=T.FG, size=40):
    t = Text(text, font=T.FONT, font_size=size, color=color, weight="BOLD")
    if t.width > T.STAGE_W:
        t.scale_to_fit_width(T.STAGE_W)
    return t


def tag(text, color=T.NORMAL, size=26):
    """chip() that never overflows the stage width."""
    c = chip(text, color, size=size)
    if c.width > T.STAGE_W:
        c.scale_to_fit_width(T.STAGE_W)
    return c


def mono_tag(text, color=T.NORMAL, size=26):
    """A URL / path / short code fragment in monospace on a tinted tag (fits the stage)."""
    from manim import Text
    t = Text(text, font="DejaVu Sans Mono", font_size=size, color=T.FG)
    box = RoundedRectangle(width=t.width + 0.45, height=t.height + 0.3, corner_radius=0.1, stroke_color=color,
                           stroke_width=2, fill_color=color, fill_opacity=0.15)
    g = VGroup(box, t.move_to(box))
    if g.width > T.STAGE_W:
        g.scale_to_fit_width(T.STAGE_W)
    return g


def strike(m, color=T.FAILURE):
    """A red line through m (a rejected option). Create() it."""
    from manim import Line
    return Line(m.get_left() + LEFT * 0.08, m.get_right() + RIGHT * 0.08, color=color, stroke_width=5)
