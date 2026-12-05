"""Shared visuals for the AI/ML Playlist Reels (vertical 9:16, see common/reel.py for layout).

MLReel.outro() ends every video with recap -> a question for the comments -> next video.
"""
from manim import (DOWN, UP, LEFT, RIGHT, ORIGIN, VGroup, Circle, Dot, Line, RoundedRectangle, Text, Axes,
                   FadeIn, FadeOut, Write, Indicate, LaggedStart, Create)
import numpy as np

from common import theme as T
from common.components import label, chip, heading
from common.reel import Reel
from common.dsa import CodeBlock  # noqa: F401  (re-exported for code videos)

SERIES_TOTAL = 77


def _fit(m, w=T.STAGE_W):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m


def question_card(question, width=T.STAGE_W):
    """Green-bordered card: 'Comment below' + the question (\\n splits lines)."""
    head = Text("Comment below", font=T.FONT, font_size=36, color=T.SUCCESS, weight="BOLD")
    q = VGroup(*[label(s, size=30) for s in question.split("\n")]).arrange(DOWN, buff=0.15)
    body = _fit(VGroup(head, q).arrange(DOWN, buff=0.3), width - 0.6)
    frame = RoundedRectangle(width=width, height=body.height + 0.7, corner_radius=0.2, stroke_color=T.SUCCESS,
                             stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    card = VGroup(frame, body.move_to(frame))
    card.head, card.q = head, q
    return card


class MLReel(Reel):
    def outro(self, recap_id, recap_items, question_id, question, next_title=None, part=None):
        """Recap chips (segment recap_id), then the comment question (segment question_id)
        with 'Next: ...' and 'Follow for Part N' underneath. next_title=None ends the series."""
        h = heading("Quick recap")
        items = VGroup(*[chip(t, c, size=28) for t, c in recap_items]).arrange(DOWN, buff=0.25)
        items.move_to(UP * 2.9)
        with self.voiceover(recap_id):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(i, shift=UP * 0.2) for i in items], lag_ratio=0.3), run_time=1.4)
        card = question_card(question).move_to(UP * 2.9)
        with self.voiceover(question_id):
            self.play(FadeOut(h), FadeOut(items), run_time=0.4)
            self.play(FadeIn(card, shift=UP * 0.2), run_time=0.6)
            self.play(Indicate(card.head, color=T.SUCCESS), run_time=0.7)
            if next_title:
                self.until(0.75)
                nxt = VGroup(label("Next:", size=24, color=T.MUTED), label(next_title, size=26, color=T.PROGRESS))
                nxt.arrange(RIGHT, buff=0.15)
                _fit(nxt).next_to(card, DOWN, buff=0.6)
                follow = Text(f"Follow for Part {part}", font=T.FONT, font_size=40, color=T.SUCCESS,
                              weight="BOLD").next_to(nxt, DOWN, buff=0.4)
                self.play(FadeIn(nxt, shift=UP * 0.2), FadeIn(follow, scale=0.9), run_time=0.6)
        self.wait(0.6)


def series_badge(n):
    return label(f"AI/ML Playlist  ·  {n:02d} / {SERIES_TOTAL}", size=24, color=T.MUTED)


def plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=6.4, height=4.6, x_label=None, y_label=None,
              numbers=False):
    """Muted axes for scatter plots / curves. Returns Axes (with .labels VGroup added)."""
    ax = Axes(x_range=list(x_range), y_range=list(y_range), x_length=width, y_length=height, tips=False,
              axis_config={"color": T.MUTED, "stroke_width": 2, "include_numbers": False,
                           "include_ticks": numbers})
    labs = VGroup()
    if numbers:  # Text labels (axis numbers would need LaTeX, which this server lacks)
        def fmt(v):
            return f"{v:g}"
        x0, x1, dx = x_range
        y0, y1, dy = y_range
        for v in np.arange(x0, x1 + dx / 2, dx):
            labs.add(Text(fmt(round(v, 6)), font=T.FONT, font_size=18, color=T.MUTED)
                     .next_to(ax.c2p(v, y0), DOWN, buff=0.12))
        for v in np.arange(y0 + dy, y1 + dy / 2, dy):
            labs.add(Text(fmt(round(v, 6)), font=T.FONT, font_size=18, color=T.MUTED)
                     .next_to(ax.c2p(x0, v), LEFT, buff=0.12))
    pad = 0.45 if numbers else 0.15
    if x_label:
        labs.add(label(x_label, size=22, color=T.MUTED).next_to(ax.x_axis, DOWN, buff=pad))
    if y_label:
        labs.add(label(y_label, size=22, color=T.MUTED).rotate(np.pi / 2).next_to(ax.y_axis, LEFT, buff=pad + 0.1))
    ax.labels = labs
    ax.add(labs)
    return ax


def scatter(ax, pts, color=T.NORMAL, r=0.08):
    return VGroup(*[Dot(ax.c2p(x, y), radius=r, color=color) for x, y in pts])


def blobs(centers, n=10, spread=0.8, seed=1):
    """Clustered random 2-D points: list of lists, one per centre."""
    rnd = np.random.default_rng(seed)
    return [[(cx + rnd.normal(0, spread), cy + rnd.normal(0, spread)) for _ in range(n)] for cx, cy in centers]


class NeuralNet(VGroup):
    """Layered network diagram. .layers[i][j] is a node (Circle), .edges[i] the lines from layer i to i+1."""

    def __init__(self, sizes, width=5.6, height=3.6, r=0.2, colors=None, edge_opacity=0.5, **kwargs):
        super().__init__(**kwargs)
        colors = colors or [T.NORMAL] * len(sizes)
        self.layers = VGroup()
        xs = np.linspace(-width / 2, width / 2, len(sizes))
        for x, n, c in zip(xs, sizes, colors):
            ys = np.linspace(height / 2, -height / 2, n) if n > 1 else [0]
            self.layers.add(VGroup(*[Circle(radius=r, stroke_color=c, stroke_width=T.STROKE, fill_color=T.PANEL,
                                            fill_opacity=1).move_to([x, y, 0]) for y in ys]))
        self.edges = VGroup()
        for a, b in zip(self.layers[:-1], self.layers[1:]):
            self.edges.add(VGroup(*[Line(p.get_center(), q.get_center(), buff=r, color=T.MUTED, stroke_width=1.5,
                                         stroke_opacity=edge_opacity) for p in a for q in b]))
        self.add(self.edges, self.layers)


def grid_world(rows, cols, size=0.8, color=T.MUTED):
    """rows x cols squares; .cell(r, c) returns a square."""
    g = VGroup(*[RoundedRectangle(width=size, height=size, corner_radius=0.06, stroke_color=color, stroke_width=2,
                                  fill_color=T.PANEL, fill_opacity=1) for _ in range(rows * cols)])
    g.arrange_in_grid(rows=rows, cols=cols, buff=0.08)
    g.cell = lambda r, c: g[r * cols + c]
    return g


def tree_icon(color=T.SUCCESS, size=1.0, leaves=None):
    """A tiny 3-level binary tree glyph (7 nodes). leaves: optional 4 colors for the bottom nodes."""
    pos = [(0, 0.8), (-0.5, 0.25), (0.5, 0.25), (-0.75, -0.3), (-0.25, -0.3), (0.25, -0.3), (0.75, -0.3)]
    nodes = VGroup(*[Dot([x, y, 0], radius=0.09, color=color) for x, y in pos])
    if leaves:
        for n, c in zip(nodes[3:], leaves):
            n.set_color(c)
    edges = VGroup(*[Line(nodes[p].get_center(), nodes[c].get_center(), color=color, stroke_width=2.5)
                     for p, c in ((0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6))])
    g = VGroup(edges, nodes).scale(size)
    g.nodes = nodes
    return g
