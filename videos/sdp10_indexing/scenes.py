"""System Design Playlist #10: Database indexing (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, label, heading
from common.reel import Reel, Meter, Table, big_text, tag

T.apply(vertical=True)


def rows_column(n=28, w=3.0, h=0.12):
    return VGroup(*[Rectangle(width=w, height=h, stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.35)
                    for _ in range(n)]).arrange(DOWN, buff=0.05)


class Hook(Reel):
    def construct(self):
        col = rows_column().move_to(UP * 1.9 + LEFT * 0.9)
        cap = label("10 crore rows", size=24, color=T.MUTED).next_to(col, UP, buff=0.15)
        target = col[22]
        counter = tag("checked: 0", T.PROGRESS, 24).move_to(UP * 3.0 + RIGHT * 2.3)
        with self.voiceover("h1"):
            self.play(FadeIn(col, lag_ratio=0.02), FadeIn(cap), run_time=0.8)
            self.until(0.55)  # "checks every row"
            self.add(counter)
            for i, r in enumerate(col[:23]):
                new = tag(f"checked: {(i + 1) * 4} lakh", T.PROGRESS, 24).move_to(counter)
                self.play(r.animate.set_fill(T.PROGRESS, opacity=0.9), Transform(counter, new), run_time=0.12)
            self.play(target.animate.set_fill(T.SUCCESS, opacity=1), run_time=0.3)
        slow = big_text("Full table scan: 3 s", T.FAILURE, 34).move_to(DOWN * 1.2)
        with self.voiceover("h2"):
            self.play(FadeIn(slow, shift=UP * 0.2), run_time=0.6)
            self.play(Wiggle(slow), run_time=0.8)
        self.clear()


class Book(Reel):
    def construct(self):
        h = heading("Think: a textbook index")
        page = RoundedRectangle(width=4.6, height=3.6, corner_radius=0.12, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                                fill_color=T.PANEL, fill_opacity=1).move_to(UP * 2.4)
        title_ = label("Index", size=30, color=T.FG).next_to(page.get_top(), DOWN, buff=0.25)
        entries = VGroup(*[label(t, size=26, color=c) for t, c in
                           (("Atoms ........ 14", T.MUTED), ("Cells ......... 98", T.MUTED),
                            ("Photosynthesis .. 212", T.FG), ("Volcanoes .... 305", T.MUTED))])
        entries.arrange(DOWN, buff=0.22, aligned_edge=LEFT).next_to(title_, DOWN, buff=0.3)
        p212 = tag("Page 212", T.SUCCESS, 30).move_to(DOWN * 0.9)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(page), FadeIn(title_), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(e) for e in entries], lag_ratio=0.15), run_time=0.8)
            self.until(0.55)  # "check the index"
            hl = SurroundingRectangle(entries[2], color=T.SUCCESS, buff=0.08)
            self.play(Create(hl), entries[2].animate.set_color(T.SUCCESS), run_time=0.5)
            self.until(0.8)  # "jump straight to page two twelve"
            arr = Arrow(page.get_bottom(), p212.get_top(), buff=0.1, color=T.SUCCESS, stroke_width=T.STROKE)
            self.play(GrowArrow(arr), FadeIn(p212, shift=DOWN * 0.2), run_time=0.6)
        self.clear()


class Index(Reel):
    def construct(self):
        idx = Table(["phone", "row"], [["70145", "#8"], ["81200", "#2"], ["98290", "#5"], ["99011", "#1"]],
                    col_w=[1.4, 0.9], size=24).move_to(UP * 2.7 + LEFT * 2.0)
        idx_l = label("Index (sorted)", size=24, color=T.SUCCESS).next_to(idx, UP, buff=0.15)
        data = Table(["#", "name", "phone"], [["1", "Ravi", "99011"], ["2", "Asha", "81200"], ["5", "Meera", "98290"],
                                            ["8", "Kabir", "70145"]], col_w=[0.6, 1.1, 1.2], size=24)
        data.move_to(UP * 2.7 + RIGHT * 1.65)
        data_l = label("Table", size=24, color=T.MUTED).next_to(data, UP, buff=0.15)
        with self.voiceover("r1"):
            self.play(FadeIn(data), FadeIn(data_l), run_time=0.6)
            self.until(0.3)  # "a separate, sorted list"
            self.play(FadeIn(idx), FadeIn(idx_l), run_time=0.7)
            self.until(0.6)  # "maps a value ... to where its row lives"
            self.play(idx.highlight(3, T.SUCCESS), run_time=0.4)
            arr = Arrow(idx.rows[3].get_right(), data.rows[3].get_left(), buff=0.1, color=T.SUCCESS, stroke_width=T.STROKE,
                        max_tip_length_to_length_ratio=0.3)
            self.play(GrowArrow(arr), data.highlight(3, T.SUCCESS), run_time=0.6)
            q = tag("find phone 98290", T.PROGRESS, 26).move_to(DOWN * 0.4)
            self.play(FadeIn(q), run_time=0.4)
        self.clear()


class Search(Reel):
    def construct(self):
        h = heading("Jump to the middle")
        vals = [3, 8, 12, 19, 24, 31, 37, 42, 50, 56, 63, 71, 77, 84, 90, 96]
        cells = VGroup(*[VGroup(Square(0.42, stroke_color=T.NORMAL, stroke_width=1.5, fill_color=T.PANEL, fill_opacity=1),
                                label(str(v), size=18)) for v in vals]).arrange(RIGHT, buff=0)
        for c in cells:
            c[1].move_to(c[0])
        cells.move_to(UP * 2.7)
        goal = tag("find 71", T.PROGRESS, 26).move_to(UP * 3.8)
        steps = tag("steps: 0", T.NORMAL, 26).move_to(UP * 1.4)
        with self.voiceover("r2"):
            self.play(Write(h), FadeIn(cells), FadeIn(goal), FadeIn(steps), run_time=0.8)
            lo, hi = 0, len(vals) - 1
            n = 0
            while lo <= hi:
                mid = (lo + hi) // 2
                n += 1
                mark = SurroundingRectangle(cells[mid], color=T.PROGRESS, buff=0.02, stroke_width=4)
                self.play(Create(mark), Transform(steps, tag(f"steps: {n}", T.NORMAL, 26).move_to(steps)), run_time=0.4)
                if vals[mid] == 71:
                    self.play(cells[mid][0].animate.set_fill(T.SUCCESS, opacity=0.6), run_time=0.4)
                    break
                drop = range(lo, mid + 1) if vals[mid] < 71 else range(mid, hi + 1)
                self.play(*[cells[i].animate.set_opacity(0.25) for i in drop], FadeOut(mark), run_time=0.5)
                lo, hi = (mid + 1, hi) if vals[mid] < 71 else (lo, mid - 1)
        cmp = VGroup(tag("Scan: 10 crore steps", T.FAILURE, 28), tag("Index: ~27 steps", T.SUCCESS, 28))
        cmp.arrange(DOWN, buff=0.25).move_to(DOWN * 0.3)
        with self.voiceover("r3"):
            self.play(FadeIn(cmp[1], shift=UP * 0.2), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(cmp[0], shift=UP * 0.2), run_time=0.6)
        self.clear()


class BTree(Reel):
    def construct(self):
        h = heading("B-tree")

        def node(keys, color=T.NORMAL):
            boxes = VGroup(*[VGroup(Rectangle(width=0.7, height=0.5, stroke_color=color, stroke_width=2,
                                              fill_color=T.PANEL, fill_opacity=1), label(str(k), size=20))
                             for k in keys]).arrange(RIGHT, buff=0)
            for b in boxes:
                b[1].move_to(b[0])
            return boxes

        root = node([40, 80]).move_to(UP * 3.6)
        mids = VGroup(node([10, 25]), node([55, 70]), node([90, 95])).arrange(RIGHT, buff=0.4).move_to(UP * 2.0)
        leaves = VGroup(*[node([k, k + 3]).scale(0.8) for k in (60, 71, 75)]).arrange(RIGHT, buff=0.3).move_to(UP * 0.4)
        e1 = VGroup(*[Line(root.get_bottom(), m.get_top(), color=T.MUTED, stroke_width=2) for m in mids])
        e2 = VGroup(*[Line(mids[1].get_bottom(), l.get_top(), color=T.MUTED, stroke_width=2) for l in leaves])
        with self.voiceover("r4"):
            self.play(Write(h), FadeIn(root), run_time=0.6)
            self.play(Create(e1), FadeIn(mids), run_time=0.6)
            self.play(Create(e2), FadeIn(leaves), run_time=0.6)
            self.until(0.55)  # "each level narrows down"
            self.play(*[b[0].animate.set_fill(T.PROGRESS, opacity=0.4) for b in root], run_time=0.4)
            self.play(e1[1].animate.set_color(T.PROGRESS), *[b[0].animate.set_fill(T.PROGRESS, opacity=0.4)
                                                             for b in mids[1]], run_time=0.4)
            self.play(e2[1].animate.set_color(T.SUCCESS), leaves[1][0][0].animate.set_fill(T.SUCCESS, opacity=0.6),
                      run_time=0.4)
            found = tag("71: found in 3 hops", T.SUCCESS, 26).move_to(DOWN * 0.9)
            self.play(FadeIn(found), run_time=0.4)
        self.clear()


class Cost(Reel):
    def construct(self):
        h = heading("Indexes aren't free")
        table = Database("Table").move_to(UP * 3.2)
        table.label_side(RIGHT)
        idxs = VGroup(*[tag(f"Index: {c}", T.NORMAL, 22) for c in ("email", "phone", "city", "age")])
        idxs.arrange_in_grid(rows=2, cols=2, buff=(0.3, 0.25)).move_to(UP * 1.2)
        write = tag("INSERT new user", T.PROGRESS, 24).move_to(UP * 3.2 + LEFT * 2.2)
        speed = Meter("Write speed", width=2.6, frac=0.9, color=T.SUCCESS).move_to(DOWN * 0.3 + RIGHT * 0.6)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(table), run_time=0.6)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(i) for i in idxs], lag_ratio=0.15), FadeIn(speed), run_time=0.8)
            self.until(0.55)  # "every insert"
            self.play(FadeIn(write), Indicate(table.body, color=T.PROGRESS), run_time=0.5)
            self.play(LaggedStart(*[Indicate(i, color=T.PROGRESS) for i in idxs], lag_ratio=0.2), speed.set(0.45),
                      run_time=1.4)
        disk = tag("+ extra disk space", T.FAILURE, 26).move_to(DOWN * 1.3)
        with self.voiceover("c2"):
            self.play(FadeIn(disk, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Rule(Reel):
    def construct(self):
        h = heading("Rule of thumb")
        yes = VGroup(tag("Index what you search", T.SUCCESS, 30),
                     tag("email · phone · order date", T.MUTED, 24)).arrange(DOWN, buff=0.15).move_to(UP * 3.0)
        no = tag("Skip rarely queried columns", T.FAILURE, 28).move_to(UP * 1.0)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.5)
            self.play(FadeIn(yes[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(yes[1]), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(no, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Index: sorted shortcut to rows", T.NORMAL), ("Reads: much faster", T.SUCCESS),
                          ("Writes: a bit slower", T.FAILURE)],
                   "Replication: copies of your data", 11)
