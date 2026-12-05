"""System Design Playlist #11: Replication (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, Document, send, label, heading, bubble
from common.reel import Reel, Meter, varrow, big_text, tag

T.apply(vertical=True)


def db(name, color=T.NORMAL, scale=0.8):
    d = Database(None, color=color).scale(scale)
    d.name_label = label(name, size=24, color=color).next_to(d.body, DOWN, buff=0.12)
    d.add(d.name_label)
    return d


def recolor(d, color):
    """Animation: recolor a database outline and label (whole component, keeps layering)."""
    d.generate_target()
    d.target.body.set_stroke(color)
    d.target.name_label.set_color(color)
    return MoveToTarget(d)


class Hook(Reel):
    def construct(self):
        d = db("Your only database", scale=1.4).move_to(UP * 2.4)
        with self.voiceover("h1"):
            self.play(FadeIn(d), run_time=0.6)
            self.until(0.45)  # "its disk dies"
            self.play(recolor(d, T.FAILURE), Wiggle(d), run_time=0.8)
            x = Cross(d.body, stroke_color=T.FAILURE, stroke_width=8)
            self.play(Create(x), run_time=0.5)
            self.until(0.7)
            lost = big_text("Everything gone", T.FAILURE, 38).move_to(DOWN * 0.6)
            self.play(FadeIn(lost, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Copies(Reel):
    def construct(self):
        h = heading("Think: photocopies")
        orig = Document("Original").scale(1.4).move_to(UP * 2.6)
        c1 = Document("At home").scale(1.0).move_to(UP * 0.2 + LEFT * 1.8)
        c2 = Document("With parents").scale(1.0).move_to(UP * 0.2 + RIGHT * 1.8)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(orig), run_time=0.7)
            self.until(0.45)
            self.play(TransformFromCopy(orig.body, c1.body), FadeIn(c1.name_label), run_time=0.7)
            self.play(TransformFromCopy(orig.body, c2.body), FadeIn(c2.name_label), run_time=0.7)
        self.clear()


class Leader(Reel):
    def construct(self):
        app = Server("App").scale(0.7).move_to(UP * 4.2)
        app.label_side(RIGHT)
        leader = db("Leader", T.PROGRESS, 0.9).move_to(UP * 2.3)
        leader.name_label.next_to(leader.body, RIGHT, buff=0.2)
        fols = VGroup(*[db(f"Follower {i + 1}", T.NORMAL, 0.75) for i in range(3)]).arrange(RIGHT, buff=0.55)
        fols.move_to(DOWN * 0.1)
        with self.voiceover("r1"):
            self.play(FadeIn(leader), run_time=0.5)
            self.until(0.4)
            self.play(LaggedStart(*[TransformFromCopy(leader.body, f.body) for f in fols], lag_ratio=0.2),
                      FadeIn(VGroup(*[f.name_label for f in fols])), run_time=1.2)

        w = varrow(app, leader)
        reps = VGroup(*[varrow(leader, f, start=leader.body.get_bottom(), end=f.body.get_top()) for f in fols])
        wtag = label("writes", size=22, color=T.PROGRESS).next_to(w, LEFT, buff=0.1)
        with self.voiceover("r2"):
            self.play(FadeIn(app), GrowArrow(w), FadeIn(wtag), run_time=0.6)
            self.until(0.25)
            self.play(send(w, T.PROGRESS, run_time=0.8))
            self.until(0.55)  # "sends every change to the followers"
            self.play(*[GrowArrow(r) for r in reps], run_time=0.5)
            self.play(*[send(r, T.PROGRESS, run_time=0.9) for r in reps])

        r_l = Arrow(app.body.get_left(), fols[0].body.get_top() + UP * 0.05, buff=0.1, color=T.SUCCESS,
                    stroke_width=T.STROKE, path_arc=1.0)
        r_r = Arrow(app.body.get_right() + DOWN * 0.3, fols[2].body.get_top() + UP * 0.05, buff=0.1, color=T.SUCCESS,
                    stroke_width=T.STROKE, path_arc=-1.0)
        rtag = label("reads", size=22, color=T.SUCCESS).next_to(r_l, LEFT, buff=0.05).shift(DOWN * 0.3)
        with self.voiceover("r3"):
            self.play(Create(r_l), Create(r_r), FadeIn(rtag), run_time=0.7)
            for _ in range(2):
                self.play(send(r_l, T.SUCCESS, run_time=0.7, reverse=True),
                          send(r_r, T.SUCCESS, run_time=0.7, reverse=True))
            self.until(0.6)
            many = tag("Reads ≫ writes", T.SUCCESS, 26).move_to(DOWN * 1.55)
            self.play(FadeIn(many), run_time=0.5)

        with self.voiceover("r4"):
            self.play(recolor(leader, T.FAILURE), w.animate.set_color(T.FAILURE),
                      reps.animate.set_opacity(0.2), run_time=0.6)
            self.play(Create(Cross(leader.body, stroke_color=T.FAILURE, stroke_width=6)), run_time=0.4)
            self.until(0.35)  # "a follower is promoted"
            promo = db("New leader", T.PROGRESS, 0.75).move_to(fols[1])
            self.play(ReplacementTransform(fols[1], promo), FadeOut(many), run_time=0.7)
            w2 = Arrow(app.body.get_bottom() + RIGHT * 0.15, promo.body.get_top(), buff=0.1, color=T.PROGRESS,
                       stroke_width=T.STROKE, path_arc=-0.5)
            self.play(Create(w2), run_time=0.5)
            self.play(send(w2, T.PROGRESS, run_time=0.8))
            ok = tag("App keeps running", T.SUCCESS, 26).move_to(DOWN * 1.55)
            self.play(FadeIn(ok), run_time=0.4)
        self.clear()


class SyncAsync(Reel):
    def construct(self):
        def lane(name, y, color):
            app = Server(None).scale(0.5).move_to(UP * y + LEFT * 2.6)
            lead = Database(None, color=T.PROGRESS).scale(0.55).move_to(UP * y)
            fol = Database(None).scale(0.55).move_to(UP * y + RIGHT * 2.6)
            a1 = Arrow(app.body.get_right(), lead.body.get_left(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE)
            a2 = Arrow(lead.body.get_right(), fol.body.get_left(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE)
            name_t = tag(name, color, 26).move_to(UP * (y + 0.95))
            g = VGroup(name_t, app, lead, fol, a1, a2)
            g.a1, g.a2, g.app = a1, a2, app
            return g

        sync = lane("Synchronous", 3.4, T.SUCCESS)
        asyn = lane("Asynchronous", 0.6, T.PROGRESS)
        with self.voiceover("s1"):
            self.play(FadeIn(sync), run_time=0.6)
            self.until(0.25)
            self.play(send(sync.a1, T.NORMAL, run_time=0.6))
            self.play(send(sync.a2, T.NORMAL, run_time=0.6))
            self.play(send(sync.a2, T.SUCCESS, run_time=0.5, reverse=True, scale=0.6))
            self.play(send(sync.a1, T.SUCCESS, run_time=0.5, reverse=True, scale=0.6))
            t1 = label("safe, slower", size=24, color=T.SUCCESS).next_to(sync, DOWN, buff=0.15)
            self.play(FadeIn(t1), run_time=0.4)

        with self.voiceover("s2"):
            self.play(FadeIn(asyn), run_time=0.6)
            self.play(send(asyn.a1, T.NORMAL, run_time=0.6))
            self.play(send(asyn.a1, T.SUCCESS, run_time=0.4, reverse=True, scale=0.6))
            done = label("done!", size=24, color=T.SUCCESS).next_to(asyn.app, DOWN, buff=0.1)
            self.play(FadeIn(done), run_time=0.3)
            self.until(0.55)  # "copies a moment later"
            self.play(send(asyn.a2, T.PROGRESS, run_time=1.5))
            t2 = label("fast, followers may lag", size=24, color=T.PROGRESS).next_to(asyn, DOWN, buff=0.15)
            self.play(FadeIn(t2), run_time=0.4)
        self.clear()


class Lag(Reel):
    def construct(self):
        h = heading("The lag bug")
        phone = Client("You").scale(0.9).move_to(UP * 3.5)
        phone.label_side(LEFT)
        lead = db("Leader", T.PROGRESS, 0.7).move_to(UP * 1.2 + LEFT * 1.8)
        fol = db("Follower", T.NORMAL, 0.7).move_to(UP * 1.2 + RIGHT * 1.8)
        post = varrow(phone, lead, start=phone.body.get_bottom() + LEFT * 0.2, end=lead.body.get_top())
        read = varrow(phone, fol, start=phone.body.get_bottom() + RIGHT * 0.2, end=fol.body.get_top())
        c_l = tag("“Nice pic!”", T.SUCCESS, 22).next_to(lead, DOWN, buff=0.15)
        c_f = tag("(nothing yet)", T.FAILURE, 22).next_to(fol, DOWN, buff=0.15)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(phone), FadeIn(lead), FadeIn(fol), run_time=0.7)
            self.until(0.2)  # "you post a comment"
            self.play(GrowArrow(post), run_time=0.3)
            self.play(send(post, T.SUCCESS, run_time=0.7), FadeIn(c_l))
            self.until(0.4)  # "refresh"
            self.play(GrowArrow(read), run_time=0.3)
            self.play(send(read, T.NORMAL, run_time=0.6))
            self.play(send(read, T.FAILURE, run_time=0.6, reverse=True), FadeIn(c_f))
            self.until(0.7)
            miss = tag("Where's my comment?", T.FAILURE, 26).move_to(DOWN * 1.4)
            self.play(FadeIn(miss, shift=UP * 0.2), Wiggle(phone), run_time=0.8)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Copies on many machines", T.NORMAL), ("Leader: writes · Followers: reads", T.PROGRESS),
                          ("Catch: replication lag", T.FAILURE)],
                   "Sharding: splitting a huge database", 12)
