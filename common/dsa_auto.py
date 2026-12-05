"""Data-driven DSA Reels. A video is just script.json:

  "dsa": {"no": 2, "lc": 217, "title": "...", "topic": "...", "diff": "Easy",
          "hook": "short tag under the title", "follow": "line 1\\nline 2", "hint": "...",
          "next": "Valid Anagram (LeetCode 242)"}
  segments: Intro (2 segments) and FollowUp (2 segments) are drawn automatically.
            Every other segment has "do": [actions], played inside its voiceover.

scenes.py is three lines:  from common.dsa_auto import make_scenes; globals().update(make_scenes(__name__, __file__))

Actions (one verb key each; optional "at": 0-1 fraction of the line to wait for, "rt": run time):
  {"heading": "text"}
  {"new": kind, "id": name, "y": .., "x": .., ...}   kinds below
  {"hl": id, "i": idx, "c": color, "o": opacity}    {"reset": id, "i": idx (omit = all)}
  {"set": id, "i": idx, "v": value}                {"move": ptr_id, "i": idx}
  {"push": id, "v": value, "c": color}             {"pop": id}    (stack / queue / bag)
  {"put": map_id, "k": key, "v": value}            {"flash": map_id, "k": key, "c": color}
  {"focus": code_id, "i": line or [lines]}         {"unfocus": code_id}
  {"edge": id, "e": key, "c": color}  (tree: child index, graph: "A-B", list: node index)
  {"arrow": list_id, "i": k, "to": j | null, "c": color}   re-point node k's next arrow
  {"update": text_id, "text": "...", "c": color}   {"cross": id}   {"indicate": id, "i": idx}
  {"fill": bars_id, "i": k, "level": L, "c": color} water above bar k up to height L
  {"water": bars_id, "i": a, "j": b, "level": L}  fill bars a..b    {"unfill": bars_id}
  {"out": id | [ids]}    {"wait": s}    {"par": [actions]}  (play together)

Kinds for "new" (all take "id", "y" (stage y), optional "x", "scale"):
  array   values, size=.85, index=true, name, fs
  grid    rows (2D), size, rlabels, clabels
  list    values, null=true, cycle_to=k
  tree    heap-ordered values (None = empty), w=6.4, lh=1.1
  graph   nodes {name: [x, y]} (relative), edges [[a, b(, w)]], directed
  stack   values (bottom first), name, w=1.8    queue values, name
  bag     values, name, w            map  title, headers=[k, v], cw=1.2
  code    code, size=24              bars values, unit=.45, w=.55, labels
  intervals  values [[s, e]], lo, hi, w=6.6
  text / eq / tag   text, c, size     complexity  time, space
  ptr     on, i, name, c, side ("up"/"down")
"""
import inspect
import json
import math
import sys
from pathlib import Path

import numpy as np
from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading, chip
from common.reel import Reel, big_text, tag
from common.dsa import (ArrayRow, Pointer, HashMapPanel, CodeBlock, complexity, intro_card, followup_card,
                        MONO)

COLORS = {"green": T.SUCCESS, "red": T.FAILURE, "yellow": T.PROGRESS, "blue": T.NORMAL, "muted": T.MUTED,
          "fg": T.FG, "purple": "#B07CFF", "orange": "#FF9F43", "panel": T.PANEL}


def C(c, default=T.FG):
    if c is None:
        return default
    return COLORS.get(c, c)


def _txt(v, size, color=T.FG, mono=False, bold=True):
    blank = v is None or str(v) == ""
    return Text("0" if blank else str(v), font=MONO if mono else T.FONT, font_size=size, color=color,
                weight="BOLD" if bold else "NORMAL", fill_opacity=0 if blank else 1)


def _fit(m, w):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m


def _box(w, h, color, fill=T.PANEL, op=1.0, r=0.08):
    return RoundedRectangle(width=w, height=h, corner_radius=r, stroke_color=color, stroke_width=T.STROKE,
                            fill_color=fill, fill_opacity=op)


def _body(item):
    """The shape to recolour. Never use `a or b` on mobjects: an empty one is falsy (len 0)."""
    for attr in ("box", "body"):
        b = getattr(item, attr, None)
        if b is not None:
            return b
    return item[0] if len(item.submobjects) else item


def _item(body, text):
    g = VGroup(body, text.move_to(body))
    g.box, g.text = body, text
    return g


# ---------------------------------------------------------------- elements

class Grid(VGroup):
    def __init__(self, rows, size=None, rlabels=None, clabels=None, fs=None, color=T.NORMAL, maxw=6.8, maxh=5.2):
        super().__init__()
        nr, nc = len(rows), max(len(r) for r in rows)
        extra_c = 1 if rlabels else 0
        extra_r = 1 if clabels else 0
        size = size or min(0.85, maxw / (nc + extra_c), maxh / (nr + extra_r))
        fs = fs or int(34 * size / 0.85)
        self.base_color, self.cells = color, {}
        allc = VGroup()
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                sq = Square(side_length=size, stroke_color=color, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
                sq.move_to([c * size, -r * size, 0])
                t = _fit(_txt(v, fs), size - 0.1)
                cell = _item(sq, t)
                self.cells[(r, c)] = cell
                allc.add(cell)
        self.add(allc)
        self.grid = allc
        if rlabels:
            for r, l in enumerate(rlabels):
                self.add(_txt(l, fs, T.MUTED).move_to([-size, -r * size, 0]))
        if clabels:
            for c, l in enumerate(clabels):
                self.add(_txt(l, fs, T.MUTED).move_to([c * size, size, 0]))

    def get(self, i):
        return self.cells[tuple(i)]


class LinkedList(VGroup):
    def __init__(self, values, null=True, cycle_to=None, gap=0.55, w=0.8, fs=32, color=T.NORMAL):
        super().__init__()
        self.nodes = VGroup()
        for v in values:
            self.nodes.add(_item(_box(w, w, color, r=0.15), _fit(_txt(v, fs), w - 0.12)))
        self.nodes.arrange(RIGHT, buff=gap)
        self.add(self.nodes)
        self.arrows = {}
        self.base_color = color
        for k in range(len(values) - 1):
            self.arrows[k] = self._arrow(k, k + 1)
            self.add(self.arrows[k])
        self.null = VGroup()
        if null and values:
            self.null = Text("null", font=MONO, font_size=22, color=T.MUTED).next_to(self.nodes[-1], RIGHT, buff=gap)
            self.arrows[len(values) - 1] = self._arrow(len(values) - 1, None)
            self.add(self.arrows[len(values) - 1], self.null)
        if cycle_to is not None:
            self.arrows[len(values) - 1] = self._arrow(len(values) - 1, cycle_to)
            self.add(self.arrows[len(values) - 1])

    def _arrow(self, k, j, color=T.MUTED):
        a = self.nodes[k]
        if j is None:
            end = (self.null.get_left() if len(self.null) else a.get_right() + RIGHT * 0.5)
            return Arrow(a.get_right(), end, buff=0.06, color=color, stroke_width=3, max_tip_length_to_length_ratio=0.45)
        b = self.nodes[j]
        if j == k + 1:
            return Arrow(a.get_right(), b.get_left(), buff=0.06, color=color, stroke_width=3,
                         max_tip_length_to_length_ratio=0.45)
        if j == k - 1:
            return Arrow(a.get_left(), b.get_right(), buff=0.06, color=color, stroke_width=3,
                         max_tip_length_to_length_ratio=0.45)
        up = j > k
        s = a.get_top() if up else a.get_bottom()
        e = b.get_top() if up else b.get_bottom()
        return CurvedArrow(s, e, angle=-1.2 if up else -1.2, color=color, stroke_width=3, tip_length=0.18)

    def get(self, i):
        return self.nodes[i]


class Tree(VGroup):
    def __init__(self, values, w=6.4, lh=1.1, r=0.34, fs=30, color=T.NORMAL):
        super().__init__()
        self.nodes, self.edges, self.base_color = {}, {}, color
        pos = {}
        for p, v in enumerate(values):
            if v is None:
                continue
            d = int(math.floor(math.log2(p + 1)))
            k = p - (2 ** d - 1)
            pos[p] = np.array([-w / 2 + (k + 0.5) * w / 2 ** d, -d * lh, 0])
        edges = VGroup()
        for p in pos:
            if p > 0 and (p - 1) // 2 in pos:
                e = Line(pos[(p - 1) // 2], pos[p], buff=r, color=T.MUTED, stroke_width=3)
                self.edges[p] = e
                edges.add(e)
        nodes = VGroup()
        for p, v in enumerate(values):
            if v is None:
                continue
            c = Circle(radius=r, stroke_color=color, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
            n = _item(c.move_to(pos[p]), _fit(_txt(v, fs), 2 * r - 0.1))
            self.nodes[p] = n
            nodes.add(n)
        self.add(edges, nodes)

    def get(self, i):
        return self.nodes[i]


class Graph(VGroup):
    def __init__(self, nodes, edges, directed=False, r=0.34, fs=28, color=T.NORMAL, labels=None):
        labels = labels or {}
        super().__init__()
        self.nodes, self.edges, self.base_color = {}, {}, color
        pos = {k: np.array([v[0], v[1], 0]) for k, v in nodes.items()}
        eg = VGroup()
        for e in edges:
            a, b = str(e[0]), str(e[1])
            if directed:
                ln = Arrow(pos[a], pos[b], buff=r, color=T.MUTED, stroke_width=3, max_tip_length_to_length_ratio=0.2)
            else:
                ln = Line(pos[a], pos[b], buff=r, color=T.MUTED, stroke_width=3)
            g = VGroup(ln)
            if len(e) > 2:
                mid = (pos[a] + pos[b]) / 2
                d = pos[b] - pos[a]

                nrm = np.array([-d[1], d[0], 0]) / (np.linalg.norm(d) + 1e-9)
                g.add(Text(str(e[2]), font=MONO, font_size=22, color=T.PROGRESS).move_to(mid + nrm * 0.25))
            self.edges[f"{a}-{b}"] = g
            eg.add(g)
        ng = VGroup()
        for k, p in pos.items():
            c = Circle(radius=r, stroke_color=color, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
            n = _item(c.move_to(p), _fit(_txt(labels.get(k, k), fs), 2 * r - 0.1))
            self.nodes[k] = n
            ng.add(n)
        self.add(eg, ng)

    def get(self, i):
        return self.nodes[str(i)]


class Stack(VGroup):
    """Vertical stack growing up from a fixed base (items[0] is the bottom)."""

    def __init__(self, values, name=None, w=1.8, h=0.55, fs=26, color=T.NORMAL, horizontal=False):
        super().__init__()
        self.w, self.h, self.fs, self.base_color, self.horizontal = w, h, fs, color, horizontal
        self.base = Line(LEFT * (w / 2 + 0.15), RIGHT * (w / 2 + 0.15), color=T.MUTED, stroke_width=4)
        if horizontal:
            self.base = Line(UP * (h / 2 + 0.12), DOWN * (h / 2 + 0.12), color=T.MUTED, stroke_width=4)
        self.add(self.base)
        self.items = []
        self.name = VGroup()
        if name:
            self.name = label(name, size=24, color=T.MUTED)
            self.name.next_to(self.base, DOWN if not horizontal else LEFT, buff=0.15)
            self.add(self.name)
        for v in values:
            it = self.make(v)
            self.items.append(it)
            self.add(it)

    def slot(self, k):
        if self.horizontal:
            return self.base.get_center() + RIGHT * (0.12 + self.w / 2 + k * (self.w + 0.06))
        return self.base.get_center() + UP * (0.08 + self.h / 2 + k * (self.h + 0.05))

    def make(self, v, color=None):
        it = _item(_box(self.w, self.h, color or self.base_color, r=0.06), _fit(_txt(v, self.fs), self.w - 0.15))
        return it.move_to(self.slot(len(self.items)))

    def get(self, i):
        return self.items[i]


class Bag(VGroup):
    """A titled box of chips (a hash set). Chips flow left to right, wrapping."""

    def __init__(self, values, name="set", w=6.4, h=1.5, fs=26, color=T.PROGRESS):
        super().__init__()
        self.w, self.fs, self.base_color = w, fs, color
        self.frame = _box(w, h, color, op=0.6, r=0.15)
        self.title = Text(name, font=MONO, font_size=24, color=color, weight="BOLD").next_to(self.frame, UP, buff=0.08).align_to(self.frame, LEFT)
        self.add(self.frame, self.title)
        self.items = {}
        self.order = []
        for v in values:
            c = self.make(v)
            self.add(c)

    def make(self, v, color=None):
        c = chip(str(v), color or T.NORMAL, size=self.fs)
        c.box, c.text = c[0], c[1]
        if not hasattr(self, "cur"):
            self.cur = [0.15, 0]          # x offset from the frame's left edge, row
        if self.cur[0] + c.width > self.w - 0.1 and self.cur[0] > 0.2:
            self.cur = [0.15, self.cur[1] + 1]
        left = self.frame.get_left()[0]
        top = self.frame.get_top()[1] - 0.12 - self.cur[1] * (c.height + 0.12)
        c.move_to([left + self.cur[0] + c.width / 2, top - c.height / 2, 0])
        self.cur[0] += c.width + 0.15
        self.items[str(v)] = c
        self.order.append(str(v))
        return c

    def get(self, i):
        return self.items[str(i)]

    def reflow(self):
        """Re-pack the remaining chips left to right; returns move animations."""
        chips = [self.items[k] for k in self.order if k in self.items]
        self.cur = [0.15, 0]
        out = []
        for c in chips:
            if self.cur[0] + c.width > self.w - 0.1 and self.cur[0] > 0.2:
                self.cur = [0.15, self.cur[1] + 1]
            left = self.frame.get_left()[0]
            top = self.frame.get_top()[1] - 0.12 - self.cur[1] * (c.height + 0.12)
            tgt = np.array([left + self.cur[0] + c.width / 2, top - c.height / 2, 0])
            if np.linalg.norm(tgt - c.get_center()) > 0.01:
                out.append(c.animate.move_to(tgt))
            self.cur[0] += c.width + 0.15
        return out


class Bars(VGroup):
    def __init__(self, values, unit=0.45, w=0.55, gap=0.08, labels=True, color=T.NORMAL, fs=22):
        super().__init__()
        self.unit, self.w, self.base_color = unit, w, color
        self.bars = VGroup()
        for k, v in enumerate(values):
            b = Rectangle(width=w, height=max(v * unit, 0.02), stroke_color=color, stroke_width=2,
                          fill_color=color, fill_opacity=0.35)
            b.move_to([k * (w + gap), 0, 0], aligned_edge=DOWN)
            self.bars.add(b)
        self.add(self.bars)
        self.base_y = 0
        self.labels = VGroup()
        if labels:
            for k, v in enumerate(values):
                self.labels.add(Text(str(v), font=MONO, font_size=fs, color=T.MUTED).next_to(self.bars[k], DOWN, buff=0.1).set_y(-0.2))
            self.add(self.labels)

    def get(self, i):
        return self.bars[i]


class Intervals(VGroup):
    def __init__(self, values, lo=0, hi=10, w=6.6, rh=0.5, fs=22, color=T.NORMAL):
        super().__init__()
        self.lo, self.hi, self.w, self.rh, self.fs, self.base_color = lo, hi, w, rh, fs, color
        self.axis = NumberLine(x_range=[lo, hi, 1], length=w, include_numbers=False, color=T.MUTED, stroke_width=2,
                               tick_size=0.06)
        self.nums = VGroup(*[Text(str(t), font=MONO, font_size=18, color=T.MUTED).next_to(self.axis.n2p(t), DOWN, buff=0.1)
                             for t in range(lo, hi + 1, max(1, (hi - lo) // 10))])
        self.add(self.axis, self.nums)
        self.rows = []
        for k, (s, e) in enumerate(values):
            r = self.make(s, e)
            self.rows.append(r)
            self.add(r)

    def make(self, s, e, color=None, row=None):
        row = len(self.rows) if row is None else row
        x0, x1 = self.axis.n2p(s)[0], self.axis.n2p(e)[0]
        b = RoundedRectangle(width=max(x1 - x0, 0.12), height=self.rh * 0.7, corner_radius=0.08,
                             stroke_color=color or self.base_color, stroke_width=2, fill_color=color or self.base_color,
                             fill_opacity=0.35)
        b.move_to([(x0 + x1) / 2, self.axis.get_y() + 0.45 + row * self.rh, 0])
        t = Text(f"[{s},{e}]", font=MONO, font_size=self.fs, color=T.FG)
        if t.width <= b.width - 0.05:
            t.move_to(b)
        elif b.get_right()[0] + 0.08 + t.width <= self.axis.get_right()[0] + 0.1:
            t.next_to(b, RIGHT, buff=0.08)
        else:                                   # no room on the right: label goes on the left
            t.next_to(b, LEFT, buff=0.08)
        g = VGroup(b, t)
        g.box, g.text = b, t
        return g

    def get(self, i):
        return self.rows[i]


# ---------------------------------------------------------------- scene engine

def _pos(a, default_y=0.0):
    return np.array([a.get("x", 0.0), a.get("y", default_y), 0])


class AutoScene(Reel):
    SCENE = None
    VIDEO_DIR = None

    def setup(self):
        self.video_dir = self.VIDEO_DIR
        self.script = json.loads((self.video_dir / "script.json").read_text())
        self.segments = {s["id"]: s for s in self.script["segments"]}
        self.timings = []
        self.el = {}
        self.kind = {}
        self.meta = {}

    # ---- helpers
    def warn(self, msg):
        print(f"LAYOUT WARNING [{self.SCENE}] {msg}", file=sys.stderr)

    def check(self, eid, m):
        l, r = m.get_left()[0], m.get_right()[0]
        b, t = m.get_bottom()[1], m.get_top()[1]
        if l < -3.75 or r > 3.75 or b < T.STAGE_BOTTOM - 0.05 or t > T.STAGE_TOP + 0.05:
            self.warn(f"'{eid}' outside stage: x[{l:.2f},{r:.2f}] y[{b:.2f},{t:.2f}]")
        for oid, o in self.el.items():
            if oid == eid or self.kind.get(oid) in ("ptr",) or self.kind.get(eid) in ("ptr",) or o not in self.mobjects:
                continue
            ox = min(r, o.get_right()[0]) - max(l, o.get_left()[0])
            oy = min(t, o.get_top()[1]) - max(b, o.get_bottom()[1])
            if ox > 0.08 and oy > 0.08:
                self.warn(f"'{eid}' overlaps '{oid}' by {ox:.2f} x {oy:.2f}")

    def idxs(self, eid, i):
        k = self.kind[eid]
        if i is None:
            return []
        if k == "grid":
            return [tuple(x) for x in i] if isinstance(i[0], list) else [tuple(i)]
        return list(i) if isinstance(i, list) else [i]

    def sub(self, m, eid, i):
        k = self.kind[eid]
        if k == "array":
            return m.arr.cells[i]
        if k in ("grid", "list", "tree", "graph", "stack", "queue", "bag", "bars", "intervals"):
            return m.get(i)
        if k == "map":
            return m.rows[str(i)]
        if k == "code":
            return m.lines[i]
        return m

    def paint(self, item, color, op):
        body = _body(item)
        if isinstance(item, VGroup) and getattr(item, "box", None) is None and self._is_row(item):
            for c in item:
                c[0].set_fill(color, opacity=op).set_stroke(color)
            return
        body.set_fill(color, opacity=op).set_stroke(color)

    def unpaint(self, item, base, k):
        if k == "bars":
            item.set_fill(base, opacity=0.35).set_stroke(base)
        elif self._is_row(item):
            for c in item:
                c[0].set_fill(T.PANEL, opacity=1).set_stroke(base)
        else:
            body = _body(item)
            body.set_fill(T.PANEL, opacity=1).set_stroke(base)

    @staticmethod
    def _is_row(item):
        return len(item) > 0 and all(isinstance(c, VGroup) and len(c) == 2 for c in item)

    def whole(self, eid):
        """The mobject to animate as a unit (lesson 11)."""
        return self.el[eid]

    # ---- builders
    def build(self, a):
        k = a["new"]
        eid = a.get("id", k)
        c = C(a.get("c"), T.NORMAL)
        if k == "array":
            arr = ArrayRow(a["values"], size=a.get("size", 0.85), font_size=a.get("fs", 34),
                           show_index=a.get("index", True), color=c)
            _fit(arr, T.STAGE_W - (1.3 if a.get("name") else 0))
            arr.move_to(_pos(a))
            m = VGroup(arr)
            m.arr = arr
            if a.get("name"):
                nm = Text(a["name"], font=MONO, font_size=24, color=T.MUTED).next_to(arr.cells, LEFT, buff=0.2)
                m.add(nm)
                if nm.get_left()[0] < -3.6:
                    m.shift(RIGHT * (-3.6 - nm.get_left()[0]))
        elif k == "grid":
            m = Grid(a["rows"], size=a.get("size"), rlabels=a.get("rlabels"), clabels=a.get("clabels"),
                     fs=a.get("fs"), color=c, maxh=a.get("maxh", 5.2))
            _fit(m, T.STAGE_W)
            m.move_to(_pos(a))
        elif k == "list":
            m = LinkedList(a["values"], null=a.get("null", True), cycle_to=a.get("cycle_to"), color=c,
                           gap=a.get("gap", 0.55), w=a.get("w", 0.8))
            _fit(m, T.STAGE_W)
            m.move_to(_pos(a))
        elif k == "tree":
            m = Tree(a["values"], w=a.get("w", 6.4), lh=a.get("lh", 1.1), color=c, r=a.get("r", 0.34))
            m.move_to(_pos(a))
        elif k == "graph":
            m = Graph(a["nodes"], a.get("edges", []), directed=a.get("directed", False), color=c,
                      labels=a.get("labels"), r=a.get("r", 0.34))
            m.shift(_pos(a))
        elif k in ("stack", "queue"):
            m = Stack(a.get("values", []), name=a.get("name"), w=a.get("w", 1.8 if k == "stack" else 0.8),
                      h=a.get("h", 0.55 if k == "stack" else 0.8), color=c, horizontal=(k == "queue"),
                      fs=a.get("fs", 26))
            m.shift(_pos(a) - m.base.get_center())
        elif k == "bag":
            m = Bag(a.get("values", []), name=a.get("name", "set"), w=a.get("w", 6.4), h=a.get("h", 1.5),
                    color=C(a.get("c"), T.PROGRESS))
            m.move_to(_pos(a))
        elif k == "map":
            m = HashMapPanel(a.get("title", "map"), tuple(a.get("headers", ["key", "val"])), col_w=a.get("cw", 1.2),
                             color=C(a.get("c"), T.PROGRESS))
            m.move_to(_pos(a) + DOWN * m.height / 2)   # y is the TOP of the panel
            for kv in a.get("values", []):
                row, _ = m.put(str(kv[0]), kv[1])
                m.add(row)
        elif k == "code":
            m = CodeBlock(a["code"], size=a.get("size", 24))
            maxh = a.get("maxh", 4.6)
            if m.height > maxh:
                m.scale_to_fit_height(maxh)
            m.move_to(_pos(a))
            if m.get_top()[1] > 4.5:              # keep clear of the heading
                m.shift(DOWN * (m.get_top()[1] - 4.5))
        elif k == "bars":
            m = Bars(a["values"], unit=a.get("unit", 0.45), w=a.get("w", 0.55), labels=a.get("labels", True), color=c)
            if m.width > T.STAGE_W:
                m.unit *= T.STAGE_W / m.width
            _fit(m, T.STAGE_W)
            m.move_to(_pos(a), aligned_edge=DOWN)
            top_max = a.get("top", 4.45)
            if m.get_top()[1] > top_max:          # shrink about the bottom edge, below the heading
                f = (top_max - m.get_bottom()[1]) / m.height
                m.scale(f, about_edge=DOWN)
                m.unit *= f
        elif k == "intervals":
            m = Intervals(a["values"], lo=a.get("lo", 0), hi=a.get("hi", 10), w=a.get("w", 6.6), color=c)
            m.shift(_pos(a) - m.axis.get_center())
        elif k == "text":
            m = _fit(label(a["text"], size=a.get("size", 30), color=C(a.get("c"), T.FG)), T.STAGE_W).move_to(_pos(a))
        elif k == "eq":
            m = _fit(Text(a["text"], font=MONO, font_size=a.get("size", 40), color=C(a.get("c"), T.FG), weight="BOLD"),
                     T.STAGE_W).move_to(_pos(a))
        elif k == "big":
            m = big_text(a["text"], C(a.get("c"), T.FG), a.get("size", 44)).move_to(_pos(a))
        elif k == "tag":
            m = tag(a["text"], C(a.get("c"), T.NORMAL), a.get("size", 28)).move_to(_pos(a))
        elif k == "complexity":
            m = _fit(complexity(a["time"], a["space"]), T.STAGE_W).move_to(_pos(a))
        elif k == "ptr":
            side = DOWN if a.get("side", "up") == "down" else UP
            m = Pointer(a.get("name", eid), C(a.get("c"), T.PROGRESS), side=side, size=a.get("size", 28))
            self.meta[eid] = {"on": a["on"], "side": side}
            m.at(self.sub(self.el[a["on"]], a["on"], self._norm(a["on"], a["i"])), buff=self._pbuff(a["on"], side))
        else:
            raise ValueError(f"unknown kind {k}")
        if "scale" in a:
            m.scale(a["scale"])
        self.el[eid] = m
        self.kind[eid] = k
        self.check(eid, m)
        return m

    def _norm(self, eid, i):
        return tuple(i) if self.kind[eid] == "grid" else (str(i) if self.kind[eid] in ("graph", "map", "bag") else i)

    def _pbuff(self, on, side):
        if self.kind[on] == "array" and side is DOWN and self.el[on].arr.indices:
            return 0.5
        if self.kind[on] == "bars" and side is DOWN and len(self.el[on].labels):
            return 0.45
        return 0.1

    # ---- actions -> animations
    def anims(self, a):
        if "par" in a:
            out = []
            for b in a["par"]:
                out += self.anims(b)
            return out
        if "heading" in a:
            h = heading(a["heading"])
            self.el["_heading"] = h
            self.kind["_heading"] = "text"
            return [Write(h)]
        if "new" in a:
            m = self.build(a)
            k = a["new"]
            if k in ("array",):
                return [LaggedStart(*[FadeIn(x, shift=DOWN * 0.15) for x in m], lag_ratio=0.1)]
            if k == "code":
                return [FadeIn(m.frame), LaggedStart(*[FadeIn(l) for l in m.lines], lag_ratio=0.15)]
            if k in ("eq",):
                return [Write(m)]
            if k == "ptr":
                return [FadeIn(m, shift=-m.side * 0.2)]
            return [FadeIn(m, shift=UP * 0.15)]
        if "hl" in a or "reset" in a:
            eid = a.get("hl", a.get("reset"))
            m = self.el[eid]
            k = self.kind[eid]
            reset = "reset" in a
            color = C(a.get("c"), T.SUCCESS)
            op = a.get("o", 0.35)
            base = getattr(m, "base_color", T.NORMAL)
            if k == "array":
                base = m.arr.color
            elif k == "map":
                base = m.color
            m.generate_target()
            ii = self.idxs(eid, a.get("i"))
            if reset and not ii:
                ii = self._all(eid)
            for i in ii:
                item = self.sub(m.target, eid, self._norm(eid, i))
                if reset:
                    self.unpaint(item, base, k)
                else:
                    self.paint(item, color, op if k != "bars" else 0.8)
            return [MoveToTarget(m)]
        if "set" in a:
            eid = a["set"]
            item = self.sub(self.el[eid], eid, self._norm(eid, a["i"]))
            t = item.text
            nt = _txt(a["v"], 34 if self.kind[eid] != "map" else 24, C(a.get("c"), T.FG), mono=self.kind[eid] == "map")
            _fit(nt, item.box.width - 0.14)
            if nt.height > item.box.height * 0.55:
                nt.scale_to_fit_height(item.box.height * 0.5)
            nt.move_to(item.box)
            return [Transform(t, nt)]
        if "move" in a:
            pid = a["move"]
            p = self.el[pid]
            on = a.get("on", self.meta[pid]["on"])
            self.meta[pid]["on"] = on
            tgt = self.sub(self.el[on], on, self._norm(on, a["i"]))
            return [p.to(tgt, buff=self._pbuff(on, self.meta[pid]["side"]))]
        if "push" in a:
            eid = a["push"]
            m = self.el[eid]
            k = self.kind[eid]
            if k == "bag":
                c = m.make(a["v"], C(a.get("c"), T.NORMAL))
                m.add(c)
                self.check(eid, m)
                return [FadeIn(c, scale=0.7)]
            it = m.make(a["v"], C(a.get("c"), None))
            m.items.append(it)
            m.add(it)
            self.check(eid, m)
            return [FadeIn(it, shift=(DOWN if k == "stack" else LEFT) * 0.3)]
        if "pop" in a:
            eid = a["pop"]
            m = self.el[eid]
            k = self.kind[eid]
            if k == "bag":
                c = m.items.pop(str(a["v"]))
                m.order = [o for o in m.order if o != str(a["v"])]
                m.remove(c)
                return [FadeOut(c, scale=0.7)] + m.reflow()
            if k == "stack":
                it = m.items.pop()
                m.remove(it)
                return [FadeOut(it, shift=UP * 0.3)]
            it = m.items.pop(0)
            m.remove(it)
            out = [FadeOut(it, shift=LEFT * 0.3)]
            for j, rest in enumerate(m.items):
                out.append(rest.animate.move_to(m.slot(j)))
            return out
        if "put" in a:
            eid = a["put"]
            m = self.el[eid]
            key = str(a["k"])
            if key in m.rows:
                row = m.rows[key]
                t = row[1][1]
                nt = Text(str(a["v"]), font=MONO, font_size=m.size, color=T.FG).move_to(row[1][0])
                _fit(nt, m.col_w - 0.1)
                return [Transform(t, nt)]
            row, anim = m.put(key, a["v"])
            m.add(row)
            self.check(eid, m)
            return [anim]
        if "flash" in a:
            eid = a["flash"]
            m = self.el[eid]
            if self.kind[eid] == "bag":
                return [Indicate(m.items[str(a["k"])], color=C(a.get("c"), T.SUCCESS))]
            return [m.flash(str(a["k"]), C(a.get("c"), T.SUCCESS))]
        if "focus" in a:
            return [self.el[a["focus"]].focus(a["i"], C(a.get("c"), T.PROGRESS))]
        if "unfocus" in a:
            return [self.el[a["unfocus"]].unfocus()]
        if "edge" in a:
            eid = a["edge"]
            m = self.el[eid]
            key = a["e"] if self.kind[eid] != "tree" else int(a["e"])
            if self.kind[eid] == "list":
                key = int(a["e"])
                e = m.arrows[key]
            else:
                e = m.edges[key]
            return [e.animate.set_color(C(a.get("c"), T.SUCCESS)).set_stroke(width=6 if self.kind[eid] != "list" else 4)]
        if "arrow" in a:
            eid = a["arrow"]
            m = self.el[eid]
            k = int(a["i"])
            old = m.arrows.get(k)
            if a.get("to", "x") is None and a.get("null_hide", False):
                if old is None:
                    return []
                m.remove(old)
                m.arrows.pop(k, None)
                return [FadeOut(old)]
            new = m._arrow(k, a.get("to") if a.get("to") != "null" else None, C(a.get("c"), T.MUTED))
            if old is None:
                m.arrows[k] = new
                m.add(new)
                return [Create(new)]
            return [Transform(old, new)]          # old stays in the list, reshaped
        if "update" in a:
            eid = a["update"]
            old = self.el[eid]
            k = self.kind[eid]
            spec = dict(a)
            spec.update({"new": k, "id": eid, "text": a["text"], "x": old.get_center()[0], "y": old.get_center()[1]})
            if "c" not in a:
                spec["c"] = None
            del self.el[eid]
            new = self.build(spec)
            self.remove(old)
            return [FadeTransform(old, new)]
        if "cross" in a:
            m = self.el[a["cross"]]
            ln = Line(m.get_left() + LEFT * 0.05, m.get_right() + RIGHT * 0.05, color=T.FAILURE, stroke_width=5)
            self.el[a["cross"] + "_x"] = ln
            self.kind[a["cross"] + "_x"] = "ptr"
            return [Create(ln)]
        if "indicate" in a:
            eid = a["indicate"]
            m = self.el[eid]
            tgt = m if a.get("i") is None else self.sub(m, eid, self._norm(eid, a["i"]))
            return [Indicate(tgt, color=C(a.get("c"), T.PROGRESS))]
        if "fill" in a:
            eid = a["fill"]
            m = self.el[eid]
            b = m.bars[a["i"]]
            h = (a["level"] * m.unit) - b.height
            if h <= 0.01:
                return []
            r = Rectangle(width=b.width, height=h, stroke_width=0, fill_color=C(a.get("c"), "#4FC3F7"), fill_opacity=0.55)
            r.next_to(b, UP, buff=0)
            m.add(r)
            m.fills = getattr(m, "fills", []) + [r]
            return [FadeIn(r, shift=DOWN * 0.1)]
        if "unfill" in a:
            m = self.el[a["unfill"]]
            fl = getattr(m, "fills", [])
            m.fills = []
            for r in fl:
                m.remove(r)
            return [FadeOut(r) for r in fl]
        if "water" in a:
            # fill every bar strictly between i and j up to `level` (container / trapped water)
            m = self.el[a["water"]]
            out = []
            lo, hi = a["i"], a["j"]
            for k in range(lo, hi + 1):
                out += self.anims({"fill": a["water"], "i": k, "level": a["level"], "c": a.get("c")})
            return out
        if "out" in a:
            ids = a["out"] if isinstance(a["out"], list) else [a["out"]]
            out = []
            for eid in ids:
                m = self.el.pop(eid)
                self.kind.pop(eid, None)
                out.append(FadeOut(m))
            return out
        if "wait" in a:
            return []
        raise ValueError(f"bad action {a}")

    def _all(self, eid):
        k, m = self.kind[eid], self.el[eid]
        if k == "array":
            return list(range(len(m.arr.cells)))
        if k == "grid":
            return [list(x) for x in m.cells]
        if k in ("list",):
            return list(range(len(m.nodes)))
        if k in ("tree", "graph"):
            return list(m.nodes.keys())
        if k == "bars":
            return list(range(len(m.bars)))
        if k in ("stack", "queue"):
            return list(range(len(m.items)))
        if k == "intervals":
            return list(range(len(m.rows)))
        if k == "bag":
            return list(m.items.keys())
        return []

    def run(self, a):
        if "at" in a:
            self.until(a["at"])
        if "wait" in a:
            self.wait(a["wait"])
            return
        an = self.anims(a)
        if an:
            self.play(*an, run_time=a.get("rt", 0.5 if "new" not in a else 0.7))

    def construct(self):
        for seg in self.script["segments"]:
            if seg["scene"] != self.SCENE:
                continue
            with self.voiceover(seg["id"]):
                for a in seg.get("do", []):
                    self.run(a)
        self.clear()


class AutoIntro(AutoScene):
    def construct(self):
        d = self.script["dsa"]
        segs = [s for s in self.script["segments"] if s["scene"] == "Intro"]
        card = intro_card(d["lc"], d["title"], d["topic"], d["diff"], source=d.get("source", "LeetCode"),
                          series_no=d["no"], series_total=78)
        card.move_to(UP * 2.4)
        with self.voiceover(segs[0]["id"]):
            self.play(FadeIn(card.series), FadeIn(card.badge, scale=0.8), run_time=0.6)
            self.play(Write(card.title), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in card.tags], lag_ratio=0.3), run_time=0.7)
        for s in segs[1:]:
            with self.voiceover(s["id"]):
                if d.get("hook"):
                    hook = tag(d["hook"], T.SUCCESS, 30).move_to(DOWN * 0.4)
                    self.play(FadeIn(hook, shift=UP * 0.2), run_time=0.6)
                    self.until(0.6)
                    self.play(Indicate(card.title, color=T.PROGRESS), run_time=0.9)
        self.clear()


class AutoFollowUp(AutoScene):
    def construct(self):
        d = self.script["dsa"]
        segs = [s for s in self.script["segments"] if s["scene"] == "FollowUp"]
        card = followup_card(d["follow"], d.get("hint"))
        card.move_to(UP * 3.0)
        if card.get_bottom()[1] < 1.2:
            card.shift(UP * (1.2 - card.get_bottom()[1]))
            if card.get_top()[1] > T.STAGE_TOP:
                card.scale_to_fit_height(T.STAGE_TOP - 1.2).move_to(UP * (T.STAGE_TOP + 1.2) / 2)
        with self.voiceover(segs[0]["id"]):
            self.play(FadeIn(card[0]), FadeIn(card.head), run_time=0.5)
            n = len(card.q)
            for j, line in enumerate(card.q):
                self.until(0.25 + 0.4 * j / max(n, 1))
                self.play(FadeIn(line, shift=UP * 0.2), run_time=0.5)
        cm = _fit(Text("Comment your answer ↓", font=T.FONT, font_size=40, color=T.SUCCESS, weight="BOLD"), T.STAGE_W)
        cm.move_to(UP * 0.4)
        nxt = VGroup(label("Next:" if d.get("next") else "", size=26, color=T.MUTED) if d.get("next") else VGroup(),
                     _fit(label(d.get("next") or "That's the full playlist!", size=30, color=T.PROGRESS), T.STAGE_W))
        nxt.arrange(DOWN, buff=0.12).move_to(DOWN * 1.0)
        with self.voiceover(segs[1]["id"]):
            if len(card.hint):
                self.play(FadeIn(card.hint), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(cm, scale=0.9), run_time=0.5)
            self.play(Indicate(cm, color=T.SUCCESS), run_time=0.7)
            self.until(0.72)
            self.play(FadeIn(nxt, shift=UP * 0.2), run_time=0.5)
        for s in segs[2:]:
            with self.voiceover(s["id"]):
                pass
        self.wait(0.6)


def make_scenes(module_name, scenes_file):
    """Return {SceneName: class} for every scene in script.json (in order)."""
    T.apply(vertical=True)
    vdir = Path(scenes_file).resolve().parent
    script = json.loads((vdir / "script.json").read_text())
    order = []
    for s in script["segments"]:
        if s["scene"] not in order:
            order.append(s["scene"])
    out = {}
    for name in order:
        base = AutoIntro if name == "Intro" else AutoFollowUp if name == "FollowUp" else AutoScene
        cls = type(name, (base,), {"SCENE": name, "VIDEO_DIR": vdir, "__module__": module_name})
        out[name] = cls
    return out
