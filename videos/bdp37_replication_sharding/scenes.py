"""Backend Dev Playlist #37: Database replication and sharding (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Database, Request, send, label, heading
from common.reel import Reel, Lifelines, Meter, big_text, tag, mono_tag

T.apply(vertical=True)


def show(scene, m, rt=0.45):
    scene.play(GrowArrow(m.arrow), *([FadeIn(m[1])] if len(m) > 1 else []), run_time=rt)


def replica_set(y_p=3.4, y_r=1.3):
    p = Database("primary").scale(0.7).move_to(UP * y_p)
    p.label_side(RIGHT)
    rs = VGroup(*[Database(None).scale(0.55) for _ in range(3)]).arrange(RIGHT, buff=1.0).move_to(UP * y_r)
    links = VGroup(*[DashedLine(p.body.get_bottom(), r.body.get_top(), color=T.SUCCESS, stroke_width=2) for r in rs])
    return p, rs, links


class Hook(Reel):
    def construct(self):
        apps = VGroup(*[Server(None).scale(0.35) for _ in range(12)]).arrange_in_grid(rows=2, cols=6, buff=0.25)
        apps.move_to(UP * 3.6)
        db = Database("one DB").scale(0.8).move_to(UP * 1.3)
        lines = VGroup(*[Line(a.body.get_bottom(), db.body.get_top(), color=T.MUTED, stroke_width=1) for a in apps])
        lines.set_z_index(-1)
        cpu = Meter("DB CPU", width=3.0).move_to(DOWN * 0.3 + RIGHT * 0.4)
        with self.voiceover("h1"):
            self.play(FadeIn(apps), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(db), Create(lines), FadeIn(cpu), run_time=0.7)
            self.play(cpu.set(1.0), Wiggle(db.body), run_time=1.2)
        self.clear()


class Replicas(Reel):
    def construct(self):
        h = heading("Read replicas")
        p, rs, links = replica_set()
        w = tag("all writes", T.PROGRESS, 24).next_to(p, LEFT, buff=0.4)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(p), FadeIn(w), run_time=0.6)
            self.until(0.55)
            self.play(LaggedStart(*[FadeIn(r) for r in rs], lag_ratio=0.3), Create(links), run_time=1.0)
        reads = VGroup(*[tag("reads", T.SUCCESS, 22).next_to(r, DOWN, buff=0.2) for r in rs])
        with self.voiceover("r2"):
            self.play(*[send(l, T.SUCCESS, 0.8) for l in links], run_time=0.8)
            self.play(*[send(l, T.SUCCESS, 0.8) for l in links], run_time=0.8)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in reads], lag_ratio=0.2), run_time=0.8)
        self.clear()


class Lag(Reel):
    def construct(self):
        h = heading("Replication lag")
        ll = Lifelines(["User", "Primary", "Replica"], xs=[-2.6, 0, 2.6], top=4.1, bottom=0.6)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(ll), run_time=0.6)
        m1 = ll.msg(0, 1, 3.3, "new address", T.PROGRESS, size=20)
        m2 = ll.msg(0, 2, 2.6, "read", T.NORMAL, size=20)
        m3 = ll.msg(2, 0, 2.15, "OLD address", T.FAILURE, size=20)
        m4 = ll.msg(1, 2, 1.3, "arrives 2 s later", T.SUCCESS, size=20, dashed=True)
        fix = tag("read your own writes from the primary", T.SUCCESS, 22).move_to(DOWN * 0.1)
        with self.voiceover("l2"):
            show(self, m1)
            self.until(0.2)
            show(self, m2)
            show(self, m3)
            self.play(Create(m4[0]), FadeIn(m4[1]), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(fix, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failover(Reel):
    def construct(self):
        h = heading("Failover")
        p, rs, links = replica_set()
        self.add(h, p, rs, links)
        x = Cross(p.body, stroke_color=T.FAILURE, stroke_width=6)
        newp = tag("new primary", T.SUCCESS, 24).next_to(rs[1], DOWN, buff=0.2)
        lost = tag("async: last few writes lost", T.FAILURE, 24).move_to(DOWN * 0.4)
        with self.voiceover("f1"):
            self.play(Create(x), FadeOut(links), run_time=0.6)
            self.until(0.3)
            self.play(rs[1].body.animate.set_stroke(T.SUCCESS, width=6), FadeIn(newp), run_time=0.6)
            self.until(0.65)
            self.play(FadeIn(lost, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Sharding(Reel):
    def construct(self):
        h = heading("Sharding")
        big = tag("too many writes / too much data", T.PROGRESS, 24).move_to(UP * 3.8)
        shards = VGroup(*[VGroup(Database(None).scale(0.55), label(f"shard {i}", size=20, color=T.MUTED)).arrange(DOWN, buff=0.1)
                          for i in range(4)]).arrange(RIGHT, buff=0.55).move_to(UP * 1.5)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(big), run_time=0.5)
            self.until(0.55)
            self.play(LaggedStart(*[FadeIn(s) for s in shards], lag_ratio=0.2), run_time=1.0)
        key = mono_tag("shard = user_id % 4", T.NORMAL, 26).move_to(UP * 2.9)
        u42 = mono_tag("user 42 -> 2", T.SUCCESS, 22).next_to(shards[2], DOWN, buff=0.25)
        u7 = mono_tag("user 7 -> 3", T.SUCCESS, 22).move_to(DOWN * 0.3)
        with self.voiceover("s2"):
            self.play(FadeOut(big), FadeIn(key), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(u42), Indicate(shards[2][0].body, color=T.SUCCESS), run_time=0.7)
            self.play(FadeIn(u7.next_to(shards[3], DOWN, buff=0.25).shift(DOWN * 0.6)), Indicate(shards[3][0].body,
                                                                                               color=T.SUCCESS), run_time=0.7)
        self.clear()


class Pain(Reel):
    def construct(self):
        h = heading("The pain")
        items = VGroup(tag("all-users query: ask every shard", T.FAILURE, 24), tag("joins across shards: hard", T.FAILURE, 24),
                       tag("hot shard: one huge seller", T.FAILURE, 24), tag("resharding: move data live", T.PROGRESS, 24))
        items.arrange(DOWN, buff=0.35).move_to(UP * 2.2)
        with self.voiceover("p1"):
            self.play(Write(h), run_time=0.4)
            for it, f in zip(items[:3], (0.05, 0.4, 0.65)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.45)
        with self.voiceover("p2"):
            self.play(FadeIn(items[3], shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("In order")
        a = tag("1. read replicas: cheap, simple", T.SUCCESS, 26).move_to(UP * 3.0)
        b = tag("2. shard only when you must", T.PROGRESS, 26).move_to(UP * 1.9)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Replicas spread reads", T.SUCCESS), ("Lag is the trade-off", T.PROGRESS),
                          ("Shards spread writes, at a cost", T.FAILURE)], "Message queues", 38)
