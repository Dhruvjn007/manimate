"""Backend Dev Playlist #34: Cache invalidation strategies (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Cache, Step, Request, label, heading
from common.reel import Reel, Lifelines, Meter, big_text, tag, mono_tag, strike

T.apply(vertical=True)


def show(scene, m, rt=0.45):
    scene.play(GrowArrow(m.arrow), *([FadeIn(m[1])] if len(m) > 1 else []), run_time=rt)


def arr(a, b, color=T.MUTED):
    return Arrow(a.get_right(), b.get_left(), buff=0.12, color=color, stroke_width=T.STROKE,
                 max_tip_length_to_length_ratio=0.25)


class Hook(Reel):
    def construct(self):
        q = VGroup(label("Two hard things in CS:", size=30, color=T.MUTED), label("1. naming things", size=30),
                   label("2. cache invalidation", size=30, color=T.PROGRESS)).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        q.move_to(UP * 3.3)
        with self.voiceover("h1"):
            self.play(FadeIn(q[0]), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(q[1]), run_time=0.4)
            self.until(0.75)
            self.play(FadeIn(q[2]), run_time=0.4)
        a = VGroup(label("database", size=24, color=T.MUTED), tag("Rs 799", T.SUCCESS, 30)).arrange(DOWN, buff=0.15)
        b = VGroup(label("cache", size=24, color=T.MUTED), tag("Rs 999", T.FAILURE, 30)).arrange(DOWN, buff=0.15)
        VGroup(a, b).arrange(RIGHT, buff=1.4).move_to(UP * 0.9)
        forget = big_text("How does it forget?", T.PROGRESS, 34).move_to(DOWN * 0.7)
        with self.voiceover("h2"):
            self.play(FadeIn(a), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(b), run_time=0.4)
            self.until(0.7)
            self.play(Write(forget), run_time=0.6)
        self.clear()


class TTL(Reel):
    def construct(self):
        h = heading("1. Time to live (TTL)")
        c = Cache("cache").move_to(UP * 3.1 + LEFT * 2.2)
        entry = mono_tag("product:42 = 999", T.PROGRESS, 24).move_to(UP * 3.3 + RIGHT * 1.0)
        ttl = Meter("TTL", width=3.0, frac=1.0, color=T.PROGRESS).move_to(UP * 2.4 + RIGHT * 1.2)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(c), FadeIn(entry), FadeIn(ttl), run_time=0.6)
            self.until(0.25)
            self.play(ttl.set(0.0), run_time=2.5, rate_func=linear)
            self.play(FadeOut(entry), c.flash(False), run_time=0.6)
        short = tag("short TTL: more DB load", T.PROGRESS, 24).move_to(UP * 0.9)
        long_ = tag("long TTL: staler data", T.FAILURE, 24).move_to(UP * 0.1)
        with self.voiceover("t2"):
            self.play(FadeIn(short, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(long_, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Delete(Reel):
    def construct(self):
        h = heading("2. Delete on write")
        w = Step("price -> 799", width=2.4, height=0.8, size=24, color=T.PROGRESS).move_to(UP * 3.5 + LEFT * 2.0)
        db = Database("DB").scale(0.6).move_to(UP * 3.5 + RIGHT * 2.2)
        c = Cache("cache").move_to(UP * 1.6 + RIGHT * 2.2)
        entry = mono_tag("product:42 = 999", T.PROGRESS, 22).next_to(c, LEFT, buff=0.4)
        a1 = arr(w, db.body)
        dl = mono_tag("DEL product:42", T.FAILURE, 22).move_to(UP * 2.5 + LEFT * 1.4)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(w), FadeIn(db), FadeIn(c), FadeIn(entry), run_time=0.6)
            self.until(0.4)
            self.play(GrowArrow(a1), run_time=0.4)
            self.play(Indicate(db.body, color=T.SUCCESS), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(dl), run_time=0.3)
            self.play(Create(strike(entry)), entry.animate.set_opacity(0.3), run_time=0.5)
        fresh = mono_tag("product:42 = 799", T.SUCCESS, 22).move_to(entry).shift(DOWN * 1.0)
        safer = tag("delete > update the cache", T.SUCCESS, 26).move_to(DOWN * 0.5)
        with self.voiceover("d2"):
            self.play(c.flash(False), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(fresh, shift=UP * 0.2), c.flash(True), run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(safer, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Race(Reel):
    def construct(self):
        h = heading("The race")
        ll = Lifelines(["Reader", "Cache", "DB", "Writer"], xs=[-2.7, -0.9, 0.9, 2.7], top=4.1, bottom=0.6, size=22)
        m1 = ll.msg(0, 2, 3.3, "read", T.NORMAL, size=20)
        m2 = ll.msg(2, 0, 2.9, "999 (old)", T.PROGRESS, size=20)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(ll), run_time=0.6)
            self.until(0.3)
            show(self, m1)
            show(self, m2)
        m3 = ll.msg(3, 2, 2.4, "799", T.SUCCESS, size=20)
        m4 = ll.msg(3, 1, 1.95, "DEL", T.FAILURE, size=20)
        m5 = ll.msg(0, 1, 1.35, "SET 999", T.FAILURE, size=20)
        stale = tag("stale again, no expiry", T.FAILURE, 26).move_to(DOWN * 0.1)
        with self.voiceover("r2"):
            show(self, m3)
            show(self, m4)
            self.until(0.5)
            show(self, m5)
            self.play(FadeIn(stale, shift=UP * 0.2), run_time=0.5)
        fixes = VGroup(tag("TTL as a safety net", T.SUCCESS, 24), tag("delete again after a delay", T.SUCCESS, 24),
                       tag("versioned keys", T.SUCCESS, 24)).arrange(DOWN, buff=0.2).move_to(DOWN * 1.1)
        with self.voiceover("r3"):
            self.play(FadeOut(stale), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.2) for f in fixes], lag_ratio=0.5), run_time=2.0)
        self.clear()


class WriteThrough(Reel):
    def construct(self):
        h = heading("3. Write-through / behind")
        w = Step("write", width=1.6, height=0.7, size=24).move_to(UP * 3.4 + LEFT * 2.4)
        c = Cache(None).scale(0.8).move_to(UP * 3.9 + RIGHT * 1.6)
        db = Database(None).scale(0.5).move_to(UP * 2.9 + RIGHT * 1.6)
        a1 = Arrow(w.get_right(), c.body.get_left(), buff=0.12, color=T.SUCCESS, stroke_width=T.STROKE)
        a2 = Arrow(w.get_right(), db.body.get_left(), buff=0.12, color=T.SUCCESS, stroke_width=T.STROKE)
        wt = tag("both together: fresh, slower writes", T.SUCCESS, 22).move_to(UP * 2.0)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(w), FadeIn(c), FadeIn(db), run_time=0.6)
            self.until(0.25)
            self.play(GrowArrow(a1), GrowArrow(a2), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(wt, shift=UP * 0.2), run_time=0.5)
        w2 = Step("write", width=1.6, height=0.7, size=24).move_to(UP * 0.6 + LEFT * 2.4)
        c2 = Cache(None).scale(0.8).move_to(UP * 0.6)
        db2 = Database(None).scale(0.5).move_to(UP * 0.6 + RIGHT * 2.4)
        b1 = arr(w2, c2.body, T.SUCCESS)
        b2 = DashedLine(c2.body.get_right(), db2.body.get_left(), color=T.MUTED, buff=0.12)
        later = label("later", size=20, color=T.MUTED).next_to(b2, UP, buff=0.08)
        x = Cross(c2.body, stroke_color=T.FAILURE, stroke_width=6)
        lost = tag("cache crashes first: data lost", T.FAILURE, 24).move_to(DOWN * 0.6)
        with self.voiceover("w2"):
            self.play(FadeIn(w2), FadeIn(c2), FadeIn(db2), GrowArrow(b1), run_time=0.6)
            self.play(Create(b2), FadeIn(later), run_time=0.5)
            self.until(0.6)
            self.play(Create(x), FadeIn(lost), run_time=0.6)
        self.clear()


class Events(Reel):
    def construct(self):
        h = heading("Many caches: send an event")
        pub = Step("price service", width=2.6, height=0.8, size=24, color=T.PROGRESS).move_to(UP * 3.6)
        topic = mono_tag("price_changed", T.PROGRESS, 26).move_to(UP * 2.4)
        subs = VGroup(*[VGroup(Step(n, width=1.9, height=0.65, size=20), Cache(None).scale(0.45)).arrange(DOWN, buff=0.12)
                        for n in ("search", "cart", "app")]).arrange(RIGHT, buff=0.35).move_to(UP * 0.9)
        lines = VGroup(Arrow(pub.get_bottom(), topic.get_top(), buff=0.08, color=T.MUTED, stroke_width=T.STROKE),
                       *[Arrow(topic.get_bottom(), s[0].get_top(), buff=0.08, color=T.MUTED, stroke_width=2) for s in subs])
        purge = mono_tag("CDN: purge /product/42", T.NORMAL, 22).move_to(DOWN * 0.7)
        with self.voiceover("e1"):
            self.play(Write(h), FadeIn(pub), run_time=0.5)
            self.until(0.15)
            self.play(Create(lines[0]), FadeIn(topic), run_time=0.5)
            self.play(Create(lines[1:]), FadeIn(subs), run_time=0.7)
            self.play(*[s[1].flash(False) for s in subs], run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(purge, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Choose(Reel):
    def construct(self):
        h = heading("Which one?")
        a = VGroup(label("a few seconds stale is OK", size=26), tag("TTL", T.PROGRESS, 28)).arrange(DOWN, buff=0.2)
        b = VGroup(label("money or stock", size=26), tag("delete on write + short TTL", T.SUCCESS, 28)).arrange(DOWN, buff=0.2)
        a.move_to(UP * 3.0)
        b.move_to(UP * 1.2)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("TTL bounds staleness", T.PROGRESS), ("Delete on write", T.SUCCESS),
                          ("Safety net for races", T.FAILURE), ("Events spread the news", T.NORMAL)],
                   "Load balancing algorithms", 35)
