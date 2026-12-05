"""Backend Dev Playlist #18: How indexes work, B-trees (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import CodeBlock, Request, label, heading, text_panel
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)
CW, CH = 0.42, 0.48


def node(keys, color=T.NORMAL):
    cells = VGroup()
    for k in keys:
        b = Rectangle(width=CW, height=CH, stroke_color=color, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
        cells.add(VGroup(b, Text(k, font="DejaVu Sans Mono", font_size=24, color=T.FG).move_to(b)))
    cells.arrange(RIGHT, buff=0)
    cells.keys = list(keys)
    return cells


def btree():
    root = node(["M"]).move_to(UP * 3.6)
    left = node(["D", "H"]).move_to(UP * 2.3 + LEFT * 1.9)
    right = node(["R", "W"]).move_to(UP * 2.3 + RIGHT * 1.9)
    leaf_keys = [["A", "C"], ["E", "G"], ["J", "L"], ["N", "P"], ["S", "T"], ["X", "Z"]]
    leaves = VGroup(*[node(k, T.SUCCESS) for k in leaf_keys]).arrange(RIGHT, buff=0.24).move_to(UP * 0.9)
    edges = VGroup(Line(root.get_bottom(), left.get_top()), Line(root.get_bottom(), right.get_top()),
                   *[Line(left.get_bottom(), l.get_top()) for l in leaves[:3]],
                   *[Line(right.get_bottom(), l.get_top()) for l in leaves[3:]]).set_stroke(T.MUTED, 2)
    g = VGroup(edges, root, left, right, leaves)
    g.root, g.left, g.right, g.leaves, g.edges = root, left, right, leaves, edges
    return g


def hl(cell, color=T.PROGRESS):
    return cell[0].animate.set_fill(color, opacity=0.5)


class Hook(Reel):
    def construct(self):
        q = mono_tag("WHERE phone = '98290...'", T.NORMAL, 26).move_to(UP * 4.0)
        rows = VGroup(*[RoundedRectangle(width=3.0, height=0.2, corner_radius=0.04, stroke_width=0, fill_color=T.MUTED,
                                         fill_opacity=0.35) for _ in range(14)]).arrange(DOWN, buff=0.06).move_to(UP * 1.6)
        t = tag("4 seconds", T.FAILURE, 30).move_to(UP * 1.9 + RIGHT * 2.6)
        with self.voiceover("h1"):
            self.play(FadeIn(q, shift=DOWN * 0.2), FadeIn(rows), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(t, scale=0.8), run_time=0.5)
        scan = tag("full table scan", T.FAILURE, 28).move_to(DOWN * 0.6)
        with self.voiceover("h2"):
            self.play(LaggedStart(*[Indicate(r, color=T.FAILURE, scale_factor=1.03) for r in rows], lag_ratio=0.15),
                      run_time=2.4)
            self.play(FadeIn(scan, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Book(Reel):
    def construct(self):
        h = heading("Think: a textbook index")
        page = RoundedRectangle(width=4.0, height=3.0, corner_radius=0.12, stroke_color=T.MUTED, stroke_width=2,
                                fill_color=T.PANEL, fill_opacity=1).move_to(UP * 2.4)
        lines = VGroup(*[Text(t, font="DejaVu Sans Mono", font_size=24, color=c) for t, c in
                         (("Index", T.MUTED), ("Docker ...... 288", T.FG), ("Kafka ....... 312", T.PROGRESS),
                          ("Kubernetes .. 340", T.FG))]).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to(page)
        p = tag("page 312", T.SUCCESS, 30).move_to(DOWN * 0.1)
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(page), FadeIn(lines), run_time=0.7)
            self.until(0.5)
            self.play(Indicate(lines[2], color=T.PROGRESS), run_time=0.7)
            self.play(FadeIn(p, shift=DOWN * 0.2), run_time=0.5)
        self.clear()


class BTree(Reel):
    def construct(self):
        h = heading("A B-tree")
        t = btree()
        with self.voiceover("t1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(t.root), run_time=0.4)
            self.play(Create(t.edges[:2]), FadeIn(t.left), FadeIn(t.right), run_time=0.6)
            self.play(Create(t.edges[2:]), LaggedStart(*[FadeIn(l) for l in t.leaves], lag_ratio=0.15), run_time=1.0)
        lt = label("< M", size=24, color=T.MUTED).next_to(t.edges[0], LEFT, buff=0.05)
        gt = label("> M", size=24, color=T.MUTED).next_to(t.edges[1], RIGHT, buff=0.05)
        with self.voiceover("t2"):
            self.play(hl(t.root[0], T.NORMAL), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(lt), FadeIn(gt), run_time=0.5)
        find = tag("find P", T.PROGRESS, 28).move_to(DOWN * 0.4)
        dot = Request(T.PROGRESS).move_to(t.root.get_top() + UP * 0.35)
        with self.voiceover("t3"):
            self.play(FadeIn(find), FadeIn(dot), run_time=0.4)
            self.until(0.15)
            self.play(hl(t.root[0]), run_time=0.4)
            self.play(dot.animate.move_to(t.right.get_top() + UP * 0.3), run_time=0.6)
            self.until(0.45)
            self.play(hl(t.right[0]), run_time=0.4)
            self.play(dot.animate.move_to(t.leaves[3].get_top() + UP * 0.3), run_time=0.6)
            self.until(0.75)
            self.play(hl(t.leaves[3][1], T.SUCCESS), run_time=0.4)
            self.play(Flash(t.leaves[3][1], color=T.SUCCESS), run_time=0.6)
        hops = tag("50 lakh rows: 3-4 hops", T.SUCCESS, 28).move_to(DOWN * 1.3)
        with self.voiceover("t4"):
            self.play(FadeIn(hops, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Explain(Reel):
    def construct(self):
        h = heading("EXPLAIN ANALYZE")
        q = CodeBlock("EXPLAIN ANALYZE SELECT * FROM users\nWHERE phone = '9829012345';", language="sql", size=24
                      ).move_to(UP * 3.6)
        before = text_panel([("Seq Scan on users", T.FAILURE), ("  rows scanned: 5,000,000", T.FG),
                             ("Execution: 4012 ms", T.FAILURE)], T.FAILURE, mono=True, size=24).move_to(UP * 1.95)
        with self.voiceover("e1"):
            self.play(Write(h), FadeIn(q), run_time=0.6)
            self.until(0.45)
            self.play(FadeIn(before, shift=UP * 0.2), run_time=0.6)
        ci = CodeBlock("CREATE INDEX idx_phone ON users (phone);", language="sql", size=24).move_to(UP * 0.45)
        after = text_panel([("Index Scan using idx_phone", T.SUCCESS), ("Execution: 0.8 ms", T.SUCCESS)], T.SUCCESS,
                           mono=True, size=24).move_to(DOWN * 0.95)
        with self.voiceover("e2"):
            self.play(FadeIn(ci, shift=UP * 0.2), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(after, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Leaves(Reel):
    def construct(self):
        h = heading("Ranges: walk the leaves")
        t = btree()
        links = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.02, color=T.SUCCESS, stroke_width=3,
                               max_tip_length_to_length_ratio=0.5) for a, b in zip(t.leaves[:-1], t.leaves[1:])])
        rng = tag("BETWEEN 'E' AND 'P'", T.PROGRESS, 26).move_to(DOWN * 0.4)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(t), run_time=0.6)
            self.play(LaggedStart(*[GrowArrow(l) for l in links], lag_ratio=0.15), run_time=0.9)
            self.until(0.45)
            self.play(FadeIn(rng), run_time=0.4)
            for leaf in t.leaves[1:4]:
                self.play(*[hl(c, T.PROGRESS) for c in leaf], run_time=0.4)
        self.clear()


class Cost(Reel):
    def construct(self):
        h = heading("Why not index everything?")
        ins = mono_tag("INSERT INTO users ...", T.NORMAL, 26).move_to(UP * 3.8)
        idx = VGroup(*[tag(n, T.PROGRESS, 24) for n in ("idx_phone", "idx_email", "idx_city")]).arrange(RIGHT, buff=0.25)
        idx.move_to(UP * 2.4)
        arrows = VGroup(*[Arrow(ins.get_bottom(), i.get_top(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.25) for i in idx])
        costs = VGroup(tag("slower writes", T.FAILURE, 26), tag("more disk", T.FAILURE, 26)).arrange(RIGHT, buff=0.4)
        costs.move_to(UP * 1.1)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(ins), run_time=0.5)
            self.until(0.2)
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(i)) for a, i in zip(arrows, idx)],
                                  lag_ratio=0.3), run_time=1.2)
            self.until(0.55)
            self.play(FadeIn(costs, shift=UP * 0.2), run_time=0.5)
        flag = mono_tag("is_veg: yes / no", T.MUTED, 26).move_to(DOWN * 0.1)
        x = label("barely helps", size=26, color=T.FAILURE).next_to(flag, DOWN, buff=0.15)
        good = tag("index what you search + filter by", T.SUCCESS, 26).move_to(DOWN * 1.5)
        with self.voiceover("c2"):
            self.play(FadeIn(flag), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(x), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(good, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Index = sorted B-tree", T.NORMAL), ("Few hops, not a full scan", T.SUCCESS),
                          ("Each index slows writes", T.FAILURE)], "Transactions and ACID", 19)
