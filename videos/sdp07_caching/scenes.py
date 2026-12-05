"""System Design Playlist #07: Caching (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, Cache, Queue, send, label, heading
from common.reel import Reel, Meter, person, varrow, big_text, tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        phone = Client("Instagram").scale(1.5).move_to(UP * 3.3)
        phone.label_side(RIGHT)
        first = Meter("1st open", width=3.0, color=T.FAILURE, frac=0.0)
        second = Meter("2nd open", width=3.0, color=T.SUCCESS, frac=0.0)
        bars = VGroup(first, second).arrange(DOWN, buff=0.35, aligned_edge=RIGHT).move_to(UP * 0.9 + RIGHT * 0.4)
        t1 = label("2 s", size=26, color=T.FAILURE).next_to(first, RIGHT, buff=0.15)
        t2 = label("0.1 s", size=26, color=T.SUCCESS).next_to(second, RIGHT, buff=0.15)
        q = big_text("What changed?", T.PROGRESS, 40).move_to(DOWN * 1.1)
        with self.voiceover("h1"):
            self.play(FadeIn(phone), FadeIn(bars), run_time=0.6)
            self.play(first.set(0.95), run_time=2.0, rate_func=linear)
            self.play(FadeIn(t1), run_time=0.3)
            self.until(0.55)  # "open it again... instant"
            self.play(second.set(0.06), FadeIn(t2), run_time=0.3)
            self.play(Indicate(t2, color=T.SUCCESS), run_time=0.6)
            self.until(0.82)
            self.play(Write(q), run_time=0.7)
        self.clear()


class Counter(Reel):
    def construct(self):
        h = heading("Think: your kitchen")
        cook = person("You", T.NORMAL).move_to(UP * 3.0 + LEFT * 1.8)
        counter = VGroup(RoundedRectangle(width=2.6, height=0.5, corner_radius=0.08, stroke_color=T.SUCCESS,
                                          stroke_width=T.STROKE, fill_color=T.SUCCESS, fill_opacity=0.2),
                         label("Counter", size=24, color=T.SUCCESS)).move_to(UP * 3.0 + RIGHT * 1.6)
        counter[1].next_to(counter[0], DOWN, buff=0.1)
        items = VGroup(*[Dot(radius=0.12, color=c) for c in (T.FG, T.PROGRESS, T.FAILURE)]).arrange(RIGHT, buff=0.3)
        items.next_to(counter[0], UP, buff=0.05)
        store = VGroup(RoundedRectangle(width=5.0, height=1.4, corner_radius=0.12, stroke_color=T.MUTED,
                                        stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1),
                       label("Storeroom (downstairs)", size=24, color=T.MUTED)).move_to(DOWN * 0.9)
        store[1].move_to(store[0]).shift(UP * 0.3)
        boxes = VGroup(*[Square(0.3, stroke_color=T.MUTED, stroke_width=2) for _ in range(8)]).arrange(RIGHT, buff=0.15)
        boxes.move_to(store[0]).shift(DOWN * 0.25)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(cook), run_time=0.7)
            self.play(FadeIn(counter), FadeIn(items), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(store), FadeIn(boxes), run_time=0.6)

        with self.voiceover("a2"):
            fast = tag("1 second", T.SUCCESS, 24).move_to(UP * 1.6 + RIGHT * 1.6)
            self.play(Indicate(items[0], color=T.SUCCESS, scale_factor=1.6), FadeIn(fast), run_time=0.8)
            self.until(0.45)
            path = Line(cook.body.get_bottom(), store[0].get_top() + LEFT * 1.8, color=T.FAILURE, stroke_width=3)
            dot = Dot(radius=0.1, color=T.FAILURE).move_to(path.get_start())
            slow = tag("Minutes", T.FAILURE, 24).move_to(UP * 1.3 + LEFT * 0.5)
            self.play(Create(path), FadeIn(dot), run_time=0.5)
            self.play(MoveAlongPath(dot, path), FadeIn(slow), run_time=1.6)
        self.clear()


class HitMiss(Reel):
    def construct(self):
        user = Client("User").scale(0.8).move_to(UP * 4.2)
        user.label_side(RIGHT)
        server = Server("Server").scale(0.9).move_to(UP * 2.3)
        server.label_side(RIGHT)
        cache = Cache("Cache").scale(1.2).move_to(UP * 0.0 + LEFT * 1.8)
        db = Database("Database").scale(0.8).move_to(UP * 0.0 + RIGHT * 1.8)
        u_s = varrow(user, server)
        s_c = varrow(server, cache, start=server.body.get_bottom() + LEFT * 0.2, end=cache.body.get_top())
        s_d = varrow(server, db, start=server.body.get_bottom() + RIGHT * 0.2, end=db.body.get_top())
        with self.voiceover("r1"):
            self.play(FadeIn(user), FadeIn(server), GrowArrow(u_s), run_time=0.7)
            self.until(0.2)
            self.play(FadeIn(cache), GrowArrow(s_c), run_time=0.6)
            self.play(Indicate(cache.body, color=T.SUCCESS), run_time=0.6)

        hit = tag("HIT  ~1 ms", T.SUCCESS, 30).move_to(DOWN * 1.4)
        with self.voiceover("r2"):
            self.play(FadeIn(db), GrowArrow(s_d), run_time=0.5)
            self.play(send(u_s, T.NORMAL, run_time=0.6))
            self.play(send(s_c, T.NORMAL, run_time=0.6))
            self.until(0.4)  # "found it?"
            self.play(cache.flash(True), FadeIn(hit, scale=0.9), run_time=0.6)
            self.play(send(s_c, T.SUCCESS, run_time=0.5, reverse=True))
            self.play(send(u_s, T.SUCCESS, run_time=0.5, reverse=True))

        miss = tag("MISS  ~50 ms", T.FAILURE, 30).move_to(DOWN * 1.4)
        with self.voiceover("r3"):
            self.play(send(s_c, T.NORMAL, run_time=0.5))
            self.play(cache.flash(False), ReplacementTransform(hit, miss), run_time=0.6)
            self.until(0.3)  # "goes to the slower database"
            self.play(send(s_d, T.NORMAL, run_time=1.2))
            self.play(send(s_d, T.PROGRESS, run_time=1.2, reverse=True))
            self.until(0.7)  # "keeps a copy"
            copy = tag("Copy saved for next time", T.SUCCESS, 26).move_to(DOWN * 1.4)
            self.play(send(s_c, T.PROGRESS, run_time=0.6), ReplacementTransform(miss, copy))
        self.clear()


class Where(Reel):
    def construct(self):
        h = heading("Caches are everywhere")
        layers = VGroup(*[tag(t, c, 30) for t, c in (("Browser", T.NORMAL), ("Your phone", T.NORMAL),
                                                    ("CDN servers", T.PROGRESS), ("Redis, next to the DB", T.SUCCESS))])
        layers.arrange(DOWN, buff=0.45).move_to(UP * 1.8)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.1, 0.25, 0.4, 0.65)):
                self.until(frac)
                self.play(FadeIn(layers[i], shift=UP * 0.2), run_time=0.5)
        self.clear()


class Stale(Reel):
    def construct(self):
        h = heading("Stale data")
        db = Database("Database").move_to(UP * 2.8 + RIGHT * 1.8)
        cache = Cache("Cache").scale(1.2).move_to(UP * 2.8 + LEFT * 1.8)
        p_db = tag("Price: 999", T.NORMAL, 26).next_to(db, DOWN, buff=0.25)
        p_c = tag("Price: 999", T.NORMAL, 26).next_to(cache, DOWN, buff=0.25)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(db), FadeIn(cache), FadeIn(p_db), FadeIn(p_c), run_time=0.8)
            self.until(0.25)  # "the price changes"
            new = tag("Price: 799", T.SUCCESS, 26).move_to(p_db)
            self.play(ReplacementTransform(p_db, new), run_time=0.6)
            self.until(0.5)
            self.play(p_c.animate.set_color(T.FAILURE), Wiggle(p_c), run_time=0.8)
            lie = tag("Old price shown!", T.FAILURE, 26).move_to(DOWN * 0.3)
            self.play(FadeIn(lie, shift=UP * 0.2), run_time=0.5)

        fixes = VGroup(tag("Expire after 5 min", T.PROGRESS, 26), tag("Delete on change", T.SUCCESS, 26))
        fixes.arrange(DOWN, buff=0.25).move_to(DOWN * 0.8)
        with self.voiceover("s2"):
            self.play(FadeOut(lie), FadeIn(fixes[0], shift=UP * 0.2), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(fixes[1], shift=UP * 0.2), run_time=0.5)
            fixed = tag("Price: 799", T.SUCCESS, 26).move_to(p_c)
            self.play(ReplacementTransform(p_c, fixed), cache.flash(True), run_time=0.7)
        self.clear()


class LRU(Reel):
    def construct(self):
        h = heading("Full? Evict the oldest")
        q = Queue(5, None).scale(1.6).move_to(UP * 2.4)
        names = ["A", "B", "C", "D", "E"]
        letters = VGroup(*[label(n, size=30).move_to(c) for n, c in zip(names, q.cells)])
        old = label("least recent", size=22, color=T.FAILURE).next_to(q.cells[0], DOWN, buff=0.2)
        new_l = label("most recent", size=22, color=T.SUCCESS).next_to(q.cells[-1], DOWN, buff=0.2)
        with self.voiceover("s3"):
            self.play(Write(h), FadeIn(q), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(l) for l in letters], lag_ratio=0.15),
                      *[c.animate.set_fill(T.NORMAL, opacity=0.35) for c in q.cells], run_time=0.9)
            self.play(FadeIn(old), FadeIn(new_l), run_time=0.4)
            self.until(0.35)  # "throws out whatever was used least recently"
            f = label("F", size=30, color=T.SUCCESS).next_to(q, RIGHT, buff=0.3)
            self.play(FadeIn(f, shift=LEFT * 0.2), run_time=0.4)
            self.play(letters[0].animate.set_color(T.FAILURE), run_time=0.3)
            self.play(FadeOut(letters[0], shift=DOWN * 0.6), run_time=0.5)
            targets = [c.get_center() for c in q.cells]
            self.play(*[letters[i].animate.move_to(targets[i - 1]) for i in range(1, 5)],
                      f.animate.move_to(targets[4]), run_time=0.7)
            lru = tag("LRU: least recently used", T.PROGRESS, 28).move_to(UP * 0.4)
            self.play(FadeIn(lru, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("When NOT to cache")
        items = VGroup(tag("Balance during payment", T.FAILURE, 28), tag("Data read only once", T.FAILURE, 28))
        items.arrange(DOWN, buff=0.5).move_to(UP * 2.4)
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.25)
            self.play(FadeIn(items[0], shift=UP * 0.2), run_time=0.5)
            self.play(Create(Line(items[0].get_left(), items[0].get_right(), color=T.FAILURE, stroke_width=4)),
                      run_time=0.4)
            self.until(0.72)
            self.play(FadeIn(items[1], shift=UP * 0.2), run_time=0.5)
            self.play(Create(Line(items[1].get_left(), items[1].get_right(), color=T.FAILURE, stroke_width=4)),
                      run_time=0.4)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Hot data kept close", T.NORMAL), ("Hit: fast · Miss: database", T.SUCCESS),
                          ("Watch out: stale data", T.FAILURE)],
                   "CDNs: how Hotstar streams to crores", 8)
