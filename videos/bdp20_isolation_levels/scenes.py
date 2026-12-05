"""Backend Dev Playlist #20: Isolation levels and race conditions (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import CodeBlock, label, heading
from common.reel import Reel, Lifelines, Table, person, big_text, tag

T.apply(vertical=True)


def lanes():
    return Lifelines(["T1", "DB", "T2"], xs=[-2.6, 0, 2.6], top=4.1, bottom=0.2)


def show(scene, m, rt=0.45):
    anims = [GrowArrow(m.arrow)] + ([FadeIn(m[1])] if len(m) > 1 else [])
    scene.play(*anims, run_time=rt)


class Hook(Reel):
    def construct(self):
        seat = tag("Seats left: 1", T.PROGRESS, 32).move_to(UP * 3.7)
        a = person("Asha", T.NORMAL, size=1.0).move_to(UP * 1.8 + LEFT * 2.3)
        r = person("Ravi", T.NORMAL, size=1.0).move_to(UP * 1.8 + RIGHT * 2.3)
        aa = Arrow(a.body.get_top(), seat.get_left() + DOWN * 0.1, buff=0.15, color=T.MUTED, stroke_width=T.STROKE)
        ra = Arrow(r.body.get_top(), seat.get_right() + DOWN * 0.1, buff=0.15, color=T.MUTED, stroke_width=T.STROKE)
        with self.voiceover("h1"):
            self.play(FadeIn(seat), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(a), FadeIn(r), run_time=0.5)
            self.play(GrowArrow(aa), GrowArrow(ra), run_time=0.5)
        ba = tag("1 left!", T.SUCCESS, 24).next_to(a, DOWN, buff=0.2)
        br = tag("1 left!", T.SUCCESS, 24).next_to(r, DOWN, buff=0.2)
        twice = big_text("Sold twice", T.FAILURE, 40).move_to(DOWN * 0.9)
        with self.voiceover("h2"):
            self.play(FadeIn(ba), FadeIn(br), run_time=0.5)
            self.until(0.4)
            self.play(ba.animate.set_color(T.FAILURE), br.animate.set_color(T.FAILURE), seat.animate.set_color(T.FAILURE),
                      run_time=0.6)
            self.until(0.65)
            self.play(Write(twice), run_time=0.7)
        self.clear()


class Dirty(Reel):
    def construct(self):
        h = heading("1. Dirty read")
        ll = lanes()
        w = ll.msg(0, 1, 3.3, "set: booked", T.PROGRESS, size=20)
        unc = tag("not committed", T.PROGRESS, 20).move_to([0, 2.75, 0])
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(ll), run_time=0.6)
            self.until(0.5)
            show(self, w)
            self.until(0.75)
            self.play(FadeIn(unc), run_time=0.4)
        rq = ll.msg(2, 1, 2.2, "read", T.NORMAL, size=20)
        rs = ll.msg(1, 2, 1.7, "booked", T.PROGRESS, size=20)
        rb = ll.msg(0, 1, 1.1, "ROLLBACK", T.FAILURE, size=20)
        ghost = tag("T2 saw a ghost", T.FAILURE, 28).move_to(DOWN * 0.6)
        with self.voiceover("d2"):
            show(self, rq)
            show(self, rs)
            self.until(0.45)
            show(self, rb)
            self.play(FadeOut(unc), run_time=0.3)
            self.until(0.7)
            self.play(FadeIn(ghost, shift=UP * 0.2), run_time=0.5)
        self.clear()


class NonRepeat(Reel):
    def construct(self):
        h = heading("2. Non-repeatable read")
        ll = lanes()
        m1, m2 = ll.msg(2, 1, 3.3, "read price", T.NORMAL, size=20), ll.msg(1, 2, 2.85, "200", T.SUCCESS, size=22)
        m3 = ll.msg(0, 1, 2.25, "250, COMMIT", T.PROGRESS, size=20)
        with self.voiceover("n1"):
            self.play(Write(h), FadeIn(ll), run_time=0.6)
            self.until(0.15)
            show(self, m1)
            show(self, m2)
            self.until(0.55)
            show(self, m3)
        m4, m5 = ll.msg(2, 1, 1.6, "read price", T.NORMAL, size=20), ll.msg(1, 2, 1.15, "250", T.FAILURE, size=22)
        diff = tag("same query, different answer", T.FAILURE, 26).move_to(DOWN * 0.6)
        with self.voiceover("n2"):
            show(self, m4)
            show(self, m5)
            self.play(FadeIn(diff, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Phantom(Reel):
    def construct(self):
        h = heading("3. Phantom read")
        ll = lanes()
        m1, m2 = ll.msg(2, 1, 3.3, "count free", T.NORMAL, size=20), ll.msg(1, 2, 2.85, "5", T.SUCCESS, size=22)
        m3 = ll.msg(0, 1, 2.25, "INSERT row", T.PROGRESS, size=20)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(ll), run_time=0.6)
            self.until(0.1)
            show(self, m1)
            show(self, m2)
            self.until(0.6)
            show(self, m3)
        m4, m5 = ll.msg(2, 1, 1.6, "count free", T.NORMAL, size=20), ll.msg(1, 2, 1.15, "6", T.FAILURE, size=22)
        ph = tag("a row appeared", T.FAILURE, 28).move_to(DOWN * 0.6)
        with self.voiceover("p2"):
            show(self, m4)
            show(self, m5)
            self.play(FadeIn(ph, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Levels(Reel):
    def construct(self):
        h = heading("Isolation levels")
        t = Table(["Level", "dirty", "non-rep", "phantom"],
                  [("Read uncommitted", "-", "-", "-"), ("Read committed", "stops", "-", "-"),
                   ("Repeatable read", "stops", "stops", "-"), ("Serializable", "stops", "stops", "stops")],
                  col_w=[2.9, 1.35, 1.45, 1.5], row_h=0.7, size=22).move_to(UP * 2.3)
        dflt = tag("Postgres default", T.SUCCESS, 24).move_to(UP * 0.0)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(t.rows[0]), run_time=0.5)
            self.until(0.15)
            self.play(FadeIn(t.rows[1]), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(t.rows[2]), run_time=0.4)
            self.until(0.75)
            self.play(t.highlight(2, T.SUCCESS), FadeIn(dflt), run_time=0.5)
        with self.voiceover("l2"):
            self.play(FadeIn(t.rows[3]), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(t.rows[4]), run_time=0.4)
            self.play(t.highlight(4, T.NORMAL), run_time=0.5)
        self.clear()


class Fix(Reel):
    def construct(self):
        h = heading("Fixing the double booking")
        c1 = CodeBlock("BEGIN;\nSELECT seats_left FROM shows\n  WHERE id = 7 FOR UPDATE;\n-- check, then book\nCOMMIT;",
                       language="sql", filename="lock the row", size=24).move_to(UP * 3.0)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(c1), run_time=0.6)
            self.play(Create(c1.mark(2, color=T.SUCCESS)), run_time=0.5)
        c2 = CodeBlock("UPDATE shows\nSET seats_left = seats_left - 1\nWHERE id = 7 AND seats_left > 0;",
                       language="sql", filename="or: one atomic update", size=24).move_to(UP * 0.2)
        out = tag("0 rows changed = sold out", T.PROGRESS, 26).move_to(DOWN * 1.35)
        with self.voiceover("f2"):
            self.play(FadeIn(c2, shift=UP * 0.2), run_time=0.6)
            self.until(0.45)
            self.play(Create(c2.mark(2, color=T.SUCCESS)), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(out, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Not free")
        items = VGroup(tag("stronger = more waiting + retries", T.FAILURE, 26),
                       tag("money, inventory: go strong", T.SUCCESS, 26),
                       tag("elsewhere: keep the default", T.MUTED, 26)).arrange(DOWN, buff=0.45).move_to(UP * 2.4)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            for it, f in zip(items, (0.1, 0.5, 0.75)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Dirty, non-repeatable, phantom", T.FAILURE), ("Levels pick what to block", T.NORMAL),
                          ("Row locks fix check-then-act", T.SUCCESS)], "Normalization vs denormalization", 21)
