"""System Design Playlist #31: Design IRCTC Tatkal booking (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Queue, Step, send, label, heading
from common.reel import Reel, Meter, crowd, varrow, big_text, tag

T.apply(vertical=True)


def seats(n=24, cols=6, booked=()):
    g = VGroup(*[Square(0.5, stroke_color=T.NORMAL, stroke_width=2,
                        fill_color=T.FAILURE if i in booked else T.PANEL, fill_opacity=0.6 if i in booked else 1)
                 for i in range(n)]).arrange_in_grid(cols=cols, buff=0.1)
    return g


class Hook(Reel):
    def construct(self):
        clock = tag("10:00 AM · TATKAL OPENS", T.PROGRESS, 30).move_to(UP * 4.3)
        mob = crowd(96, 16, T.NORMAL, r=0.06, buff=0.1).move_to(UP * 3.2)
        st = seats(18, 6).move_to(UP * 1.4)
        few = label("a few hundred seats", size=24, color=T.MUTED).next_to(st, DOWN, buff=0.15)
        with self.voiceover("h1"):
            self.play(FadeIn(clock), run_time=0.4)
            self.play(FadeIn(mob, lag_ratio=0.01), run_time=0.8)
            self.until(0.25)
            self.play(FadeIn(st), FadeIn(few), run_time=0.6)
            self.until(0.6)
            self.play(Wiggle(st), mob.animate.set_color(T.FAILURE), run_time=0.8)
            q = big_text("Design one that doesn't melt", T.SUCCESS, 30).move_to(DOWN * 1.0)
            self.play(Write(q), run_time=0.7)
        self.clear()


class Problem(Reel):
    def construct(self):
        h = heading("The real problem")
        rules = VGroup(tag("One seat → one person", T.NORMAL, 28), tag("No paying for ghost seats", T.NORMAL, 28))
        rules.arrange(DOWN, buff=0.25).move_to(UP * 3.4)
        with self.voiceover("q1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(rules[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(rules[1], shift=UP * 0.2), run_time=0.5)

        def user(n, x):
            c = Client(None).scale(0.8).move_to(UP * 1.6 + RIGHT * x)
            c.add(label(n, size=28).next_to(c.body, UP, buff=0.1))
            return c
        a, b = user("A", -2.3), user("B", 2.3)
        seat = VGroup(Square(0.9, stroke_color=T.SUCCESS, stroke_width=3, fill_color=T.PANEL, fill_opacity=1),
                      label("42", size=30))
        seat[1].move_to(seat[0])
        seat.move_to(UP * 1.6)
        with self.voiceover("q2"):
            self.play(FadeIn(a), FadeIn(b), FadeIn(seat), run_time=0.5)
            ra = label("free?  yes", size=24, color=T.SUCCESS).next_to(a, DOWN, buff=0.1)
            rb = label("free?  yes", size=24, color=T.SUCCESS).next_to(b, DOWN, buff=0.1)
            self.play(FadeIn(ra), FadeIn(rb), run_time=0.5)
            self.until(0.35)
            ba = label("booked!", size=24, color=T.FAILURE).next_to(ra, DOWN, buff=0.08)
            bb = label("booked!", size=24, color=T.FAILURE).next_to(rb, DOWN, buff=0.08)
            self.play(FadeIn(ba), FadeIn(bb), seat[0].animate.set_stroke(T.FAILURE), run_time=0.6)
            self.until(0.65)
            race = tag("Sold twice: race condition", T.FAILURE, 28).move_to(DOWN * 0.8)
            self.play(FadeIn(race), Wiggle(seat), run_time=0.8)
        self.clear()


class Queue(Reel):  # noqa: F811
    def construct(self):
        from common.components import Queue as Q
        h = heading("1. Virtual waiting room")
        mob = crowd(48, 12, T.NORMAL, r=0.07, buff=0.12).move_to(UP * 3.9)
        room = Q(8, None).scale(1.2).move_to(UP * 2.4)
        room_l = label("waiting room", size=22, color=T.MUTED).next_to(room, RIGHT, buff=0.15)
        if room_l.get_right()[0] > 3.6:
            room_l.next_to(room, DOWN, buff=0.1)
        srv = Server("Booking servers").scale(0.8).move_to(UP * 0.4)
        srv.label_side(RIGHT)
        a = varrow(room, srv, start=room.get_bottom() + DOWN * 0.3, end=srv.body.get_top())
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(mob), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(room), FadeIn(room_l), run_time=0.5)
            self.play(Succession(*[room.push(T.NORMAL) for _ in range(8)]), run_time=1.2)
            self.until(0.6)  # "let in at a steady rate"
            self.play(FadeIn(srv), GrowArrow(a), run_time=0.5)
            for _ in range(3):
                self.play(send(a, T.SUCCESS, run_time=0.5), room.pop(), run_time=0.6)
                self.play(room.push(T.NORMAL), run_time=0.2)
            srv.set_status(T.SUCCESS)
        with self.voiceover("w2"):
            guards = VGroup(*[tag(t, T.PROGRESS, 22) for t in ("Rate limits", "Login", "Captcha")]).arrange(RIGHT, buff=0.2)
            guards.move_to(DOWN * 1.2)
            self.play(LaggedStart(*[FadeIn(g, shift=UP * 0.2) for g in guards], lag_ratio=0.3), run_time=0.9)
        self.clear()


class Lock(Reel):
    def construct(self):
        h = heading("2. Hold the seat")
        st = seats(24, 6, booked=(0, 3, 7, 10, 15)).move_to(UP * 3.1)
        target = st[8]
        you = tag("You", T.SUCCESS, 24).next_to(st, LEFT, buff=0.2)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(st), run_time=0.7)
            self.until(0.2)  # "you pick seat 42"
            self.play(Indicate(target, color=T.SUCCESS), run_time=0.5)
            self.until(0.35)
            self.play(target.animate.set_fill(T.PROGRESS, opacity=0.7).set_stroke(T.PROGRESS), run_time=0.5)
            hold = tag("held for you: 10:00", T.PROGRESS, 24).move_to(UP * 1.1)
            self.play(FadeIn(hold), run_time=0.4)
            self.until(0.7)  # "atomic operation"
            atom = tag("atomic: only one request wins", T.SUCCESS, 22).move_to(UP * 0.35)
            self.play(FadeIn(atom), run_time=0.5)
        timer = Meter("hold", width=2.8, frac=1.0, color=T.PROGRESS).move_to(DOWN * 0.6 + RIGHT * 0.3)
        with self.voiceover("l2"):
            other = tag("Others: taken", T.FAILURE, 22).move_to(DOWN * 1.4 + LEFT * 1.6)
            self.play(FadeIn(other), FadeIn(timer), run_time=0.5)
            self.until(0.35)
            self.play(timer.set(0.0), run_time=1.6, rate_func=linear)
            self.play(target.animate.set_fill(T.PANEL, opacity=1).set_stroke(T.NORMAL), run_time=0.5)
            back = tag("unpaid → seat goes back", T.NORMAL, 22).move_to(DOWN * 1.4 + RIGHT * 1.6)
            self.play(FadeIn(back), run_time=0.4)
        self.clear()


class Pay(Reel):
    def construct(self):
        h = heading("3. Pay, then confirm")
        steps = VGroup(Step("Seat held", width=2.2, height=0.7, size=24, color=T.PROGRESS),
                       Step("Payment + key", width=2.6, height=0.7, size=24),
                       Step("Ticket confirmed", width=2.8, height=0.7, size=24, color=T.SUCCESS))
        steps.arrange(DOWN, buff=0.5).move_to(UP * 2.7)
        arrows = VGroup(*[varrow(steps[i], steps[i + 1], start=steps[i].get_bottom(), end=steps[i + 1].get_top())
                          for i in range(2)])
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(steps[0]), run_time=0.6)
            self.play(GrowArrow(arrows[0]), FadeIn(steps[1]), run_time=0.5)
            idem = label("retry never charges twice", size=22, color=T.MUTED).next_to(steps[1], RIGHT, buff=0.15)
            if idem.get_right()[0] > 3.6:
                idem.next_to(steps[1], DOWN, buff=0.05).shift(RIGHT * 1.6)
            self.play(FadeIn(idem), run_time=0.4)
            self.until(0.6)
            self.play(GrowArrow(arrows[1]), FadeIn(steps[2]), run_time=0.5)
            self.play(steps[2].set_state(T.SUCCESS), run_time=0.4)
        sold = tag("Sold out → waiting list, instantly", T.FAILURE, 24).move_to(DOWN * 0.5)
        with self.voiceover("p2"):
            self.play(FadeIn(sold), run_time=0.5)
            self.until(0.55)
            saved = label("no doomed requests clog the servers", size=22, color=T.SUCCESS).next_to(sold, DOWN, buff=0.15)
            self.play(FadeIn(saved), run_time=0.4)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Waiting room for the flood", T.NORMAL), ("Atomic seat holds", T.PROGRESS),
                          ("Timeouts free unpaid seats", T.MUTED), ("Safe payments", T.SUCCESS)],
                   "Uber / Ola ride matching", 32)
