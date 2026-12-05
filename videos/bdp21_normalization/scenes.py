"""Backend Dev Playlist #21: Normalization vs denormalization (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Step, label, heading
from common.reel import Reel, Table, big_text, tag, mono_tag, strike

T.apply(vertical=True)


def set_cell(t, r, c, text, color=T.FG):
    old = t.cells[r][c].text
    new = Text(text, font=T.FONT, font_size=22, color=color).move_to(old)
    if new.width > old.width * 1.4 and new.width > 2.4:
        new.scale_to_fit_width(2.4)
    return Transform(old, new)


class Hook(Reel):
    def construct(self):
        t = Table(["id", "restaurant", "address"], [(str(71 + i), "Meghana's", "Koramangala") for i in range(5)],
                  col_w=[0.9, 2.3, 2.9], row_h=0.58, size=22).move_to(UP * 2.6)
        n = label("orders: 10,000 copies", size=24, color=T.MUTED).next_to(t, UP, buff=0.15)
        with self.voiceover("h1"):
            self.play(FadeIn(t.rows[0]), FadeIn(n), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(r) for r in t.rows[1:]], lag_ratio=0.2), run_time=1.2)
            self.until(0.6)
            self.play(*[Indicate(t.cells[i][2].text, color=T.PROGRESS) for i in range(1, 6)], run_time=0.8)
        q = big_text("Which one is true?", T.FAILURE, 38).move_to(DOWN * 0.6)
        with self.voiceover("h2"):
            self.until(0.2)
            self.play(*[set_cell(t, i, 2, "Indiranagar", T.SUCCESS) for i in (1, 2)], run_time=0.7)
            self.play(*[t.cells[i][2].text.animate.set_color(T.FAILURE) for i in (3, 4, 5)], run_time=0.5)
            self.until(0.7)
            self.play(Write(q), run_time=0.7)
        self.clear()


class Normalize(Reel):
    def construct(self):
        h = heading("Normalize: each fact once")
        rest = Table(["id", "name", "address"], [("9", "Meghana's", "Koramangala")], col_w=[0.8, 2.2, 2.8],
                     row_h=0.6, size=22).move_to(UP * 3.5)
        rl = label("restaurants", size=22, color=T.MUTED).next_to(rest, UP, buff=0.1)
        orders = Table(["id", "restaurant_id"], [("71", "9"), ("72", "9"), ("73", "9")], col_w=[1.0, 2.4],
                       row_h=0.58, size=22).move_to(UP * 1.1 + LEFT * 1.0)
        ol = label("orders", size=22, color=T.MUTED).next_to(orders, UP, buff=0.1)
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(rest), FadeIn(rl), run_time=0.6)
        link = CurvedArrow(orders.cells[1][1].get_right(), rest.cells[1][0].get_bottom(), angle=PI / 3,
                           color=T.PROGRESS, stroke_width=T.STROKE)
        once = tag("change it once", T.SUCCESS, 28).move_to(DOWN * 0.9)
        with self.voiceover("n2"):
            self.play(FadeIn(orders), FadeIn(ol), run_time=0.6)
            self.play(Create(link), run_time=0.6)
            self.until(0.55)
            self.play(set_cell(rest, 1, 2, "Indiranagar", T.SUCCESS), run_time=0.6)
            self.play(FadeIn(once, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Rules(Reel):
    def construct(self):
        h = heading("Normal forms, plainly")
        bad1 = mono_tag('items: "biryani, coke, naan"', T.FAILURE, 24).move_to(UP * 3.5)
        good1 = tag("one value per cell", T.SUCCESS, 28).move_to(UP * 2.5)
        with self.voiceover("r1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.35)
            self.play(FadeIn(bad1), run_time=0.4)
            self.play(Create(strike(bad1)), run_time=0.4)
            self.play(FadeIn(good1, shift=UP * 0.2), run_time=0.5)
        bad2 = mono_tag("orders.restaurant_address", T.FAILURE, 24).move_to(UP * 1.2)
        good2 = tag("columns describe the row's key", T.SUCCESS, 28).move_to(UP * 0.2)
        with self.voiceover("r2"):
            self.play(FadeIn(good2, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(bad2), run_time=0.4)
            self.play(Create(strike(bad2)), run_time=0.4)
        self.clear()


class Cost(Reel):
    def construct(self):
        h = heading("The cost: joins")
        page = Client("restaurant page").move_to(UP * 0.6)
        tables = VGroup(*[Step(n, width=2.2, height=0.7, size=22) for n in ("restaurants", "menu", "reviews", "orders")])
        tables.arrange_in_grid(rows=2, cols=2, buff=(0.8, 0.5)).move_to(UP * 3.1)
        lines = VGroup(*[Line(t.get_bottom(), page.body.get_top(), color=T.MUTED, stroke_width=2) for t in tables])
        j = tag("4 JOINs", T.PROGRESS, 28).move_to(DOWN * 0.7)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(page), run_time=0.5)
            self.until(0.3)
            self.play(LaggedStart(*[AnimationGroup(FadeIn(t), Create(l)) for t, l in zip(tables, lines)],
                                  lag_ratio=0.3), run_time=1.6)
            self.play(FadeIn(j), run_time=0.4)
        slow = tag("slow at millions of rows", T.FAILURE, 28).move_to(DOWN * 1.5)
        with self.voiceover("c2"):
            self.play(FadeIn(slow, shift=UP * 0.2), *[l.animate.set_color(T.FAILURE) for l in lines], run_time=0.7)
        self.clear()


class Denorm(Reel):
    def construct(self):
        h = heading("Denormalize: copy on purpose")
        rest = Table(["name", "rating", "orders"], [("Meghana's", "4.5", "12k")], col_w=[2.4, 1.6, 1.6], row_h=0.65,
                     size=24).move_to(UP * 3.3)
        copied = label("copied values", size=24, color=T.PROGRESS).next_to(rest, DOWN, buff=0.2).shift(RIGHT * 1.2)
        one = tag("page reads 1 row", T.SUCCESS, 28).move_to(UP * 1.6)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(rest), run_time=0.6)
            self.until(0.5)
            self.play(*[rest.cells[1][c][0].animate.set_fill(T.PROGRESS, opacity=0.4) for c in (1, 2)], FadeIn(copied),
                      run_time=0.6)
            self.play(FadeIn(one, shift=UP * 0.2), run_time=0.5)
        rev = mono_tag("new review: 3 stars", T.NORMAL, 24).move_to(UP * 0.2)
        a = Arrow(rev.get_top(), rest.cells[1][1].get_bottom() + DOWN * 0.3, buff=0.1, color=T.PROGRESS,
                  stroke_width=T.STROKE)
        more = tag("writes do more work", T.PROGRESS, 26).move_to(DOWN * 1.0)
        with self.voiceover("d2"):
            self.play(FadeOut(one), FadeIn(rev), run_time=0.5)
            self.until(0.4)
            self.play(GrowArrow(a), set_cell(rest, 1, 1, "4.4", T.PROGRESS), run_time=0.7)
            self.play(FadeIn(more, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Copies drift")
        a = VGroup(label("restaurant card", size=24, color=T.MUTED), tag("4.5", T.FAILURE, 40)).arrange(DOWN, buff=0.2)
        b = VGroup(label("reviews page", size=24, color=T.MUTED), tag("4.1", T.FAILURE, 40)).arrange(DOWN, buff=0.2)
        VGroup(a, b).arrange(RIGHT, buff=1.2).move_to(UP * 2.9)
        fix = tag("sync job or trigger", T.SUCCESS, 28).move_to(UP * 1.0)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(a), run_time=0.4)
            self.play(FadeIn(b), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(fix, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Which by default?")
        items = VGroup(tag("normalize by default", T.SUCCESS, 28), tag("denormalize measured hot reads", T.PROGRESS, 28),
                       tag("own the extra write logic", T.MUTED, 28)).arrange(DOWN, buff=0.45).move_to(UP * 2.4)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            for it, f in zip(items, (0.05, 0.35, 0.7)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Normalize: each fact once", T.SUCCESS), ("Denormalize: fast hot reads", T.PROGRESS),
                          ("Copies need syncing", T.FAILURE)], "The N+1 query problem", 22)
