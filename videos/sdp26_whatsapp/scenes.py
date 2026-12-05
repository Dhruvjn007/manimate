"""System Design Playlist #26: Design WhatsApp (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, Cache, send, label, heading, bubble
from common.reel import Reel, varrow, big_text, tag

T.apply(vertical=True)

BLUE_TICK = "#34B7F1"


def tick(color=T.MUTED, double=False, s=0.22):
    one = VMobject(stroke_color=color, stroke_width=4).set_points_as_corners(
        [np.array([0, 0, 0]), np.array([s * 0.4, -s * 0.4, 0]), np.array([s, s * 0.5, 0])])
    g = VGroup(one)
    if double:
        g.add(one.copy().shift(RIGHT * s * 0.45))
    return g


def phone(name, pos, color=T.NORMAL):
    c = Client(None, color=color).scale(0.9).move_to(pos)
    c.name_label = label(name, size=26, color=color).next_to(c.body, UP, buff=0.12)
    c.add(c.name_label)
    return c


class Hook(Reel):
    def construct(self):
        you = phone("You", UP * 3.2 + LEFT * 2.0)
        friend = phone("Priya", UP * 3.2 + RIGHT * 2.0, T.SUCCESS)
        msg = bubble("hi!", T.SUCCESS, size=30).next_to(you.body, DOWN, buff=0.3)
        count = tag("100 billion messages / day", T.PROGRESS, 26).move_to(UP * 0.8)
        with self.voiceover("h1"):
            self.play(FadeIn(you), FadeIn(friend), FadeIn(count), run_time=0.7)
            self.until(0.4)  # "you hit send"
            self.play(FadeIn(msg), run_time=0.3)
            self.play(msg.animate.next_to(friend.body, DOWN, buff=0.3), run_time=0.8)
            sec = tag("< 1 second", T.SUCCESS, 26).move_to(DOWN * 0.3)
            self.play(FadeIn(sec), run_time=0.4)
            self.until(0.85)
            q = big_text("How?", T.PROGRESS, 44).move_to(DOWN * 1.4)
            self.play(Write(q), run_time=0.5)
        self.clear()


class Reqs(Reel):
    def construct(self):
        h = heading("Requirements")
        reqs = VGroup(*[tag(t, c, 26) for t, c in (("1:1 and group chats", T.NORMAL), ("Instant delivery", T.NORMAL),
                                                  ("Sent · delivered · read ticks", T.NORMAL),
                                                  ("Works when friend is offline", T.PROGRESS),
                                                  ("End-to-end encrypted", T.SUCCESS))])
        reqs.arrange(DOWN, buff=0.2).move_to(UP * 2.4)
        with self.voiceover("q1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.05, 0.25, 0.4, 0.6, 0.82)):
                self.until(frac)
                self.play(FadeIn(reqs[i], shift=UP * 0.2), run_time=0.4)
        self.clear()


def layout():
    you = phone("You", UP * 4.2 + LEFT * 2.2)
    pri = phone("Priya", UP * 4.2 + RIGHT * 2.2, T.SUCCESS)

    def srv(name, x):
        sv = Server(None).scale(0.95).move_to(UP * 2.0 + RIGHT * x)
        sv.name_label = label(name, size=24).next_to(sv.body, DOWN, buff=0.1)
        sv.add(sv.name_label)
        return sv

    s1, s2 = srv("Chat server 1", -2.2), srv("Chat server 2", 2.2)
    ws1 = Line(you.body.get_bottom(), s1.body.get_top(), buff=0.1, color=T.SUCCESS, stroke_width=5)
    ws2 = Line(pri.body.get_bottom(), s2.body.get_top(), buff=0.1, color=T.SUCCESS, stroke_width=5)
    directory = Cache(None).scale(1.2).move_to(DOWN * 0.2)
    directory.name_label = label("Directory", size=24).next_to(directory.body, RIGHT, buff=0.15)
    directory.add(directory.name_label)
    store = Database(None).scale(0.6).move_to(UP * 0.4 + LEFT * 2.2)
    g = VGroup(you, pri, s1, s2, ws1, ws2, directory, store)
    g.you, g.pri, g.s1, g.s2, g.ws1, g.ws2, g.dir, g.store = you, pri, s1, s2, ws1, ws2, directory, store
    return g


class Connect(Reel):
    def construct(self):
        g = layout()
        with self.voiceover("c1"):
            self.play(FadeIn(g.you), FadeIn(g.pri), FadeIn(g.s1), FadeIn(g.s2), run_time=0.7)
            self.until(0.3)  # "keeps a WebSocket open"
            self.play(Create(g.ws1), Create(g.ws2), run_time=0.7)
            wl = label("always-open\nWebSocket", size=20, color=T.SUCCESS).next_to(g.ws1, RIGHT, buff=0.1)
            self.play(FadeIn(wl), run_time=0.4)
            self.play(send(g.ws1, T.SUCCESS, run_time=0.6), send(g.ws2, T.SUCCESS, run_time=0.6, reverse=True))
        with self.voiceover("c2"):
            self.play(FadeOut(wl), run_time=0.3)
            self.until(0.45)  # "a fast directory"
            self.play(FadeIn(g.dir), run_time=0.5)
            rows = VGroup(label("You → server 1", size=22), label("Priya → server 2", size=22)).arrange(DOWN, buff=0.1)
            rows.move_to(DOWN * 1.45)
            self.play(FadeIn(rows), run_time=0.5)
        self.wait(0.2)


class Flow(Reel):
    def construct(self):
        g = layout()
        self.add(g.you, g.pri, g.s1, g.s2, g.ws1, g.ws2, g.dir)
        status = VGroup()
        with self.voiceover("f1"):
            msg = bubble("hi", T.SUCCESS, size=26).next_to(g.you.body, RIGHT, buff=0.2)
            self.play(FadeIn(msg), run_time=0.3)
            self.play(send(g.ws1, T.SUCCESS, run_time=0.7))
            self.play(FadeIn(g.store), run_time=0.4)
            t1 = tick(T.MUTED).next_to(msg, DOWN, buff=0.08)
            self.until(0.6)
            self.play(Create(t1), run_time=0.4)
            sent = label("sent", size=22, color=T.MUTED).next_to(t1, RIGHT, buff=0.1)
            self.play(FadeIn(sent), run_time=0.3)

        look = Arrow(g.s1.name_label.get_right(), g.dir.body.get_left(), buff=0.12, color=T.PROGRESS, stroke_width=3)
        fwd = Arrow(g.s1.body.get_right() + DOWN * 0.3, g.s2.body.get_left() + DOWN * 0.3, buff=0.15, color=T.SUCCESS,
                    stroke_width=T.STROKE)
        with self.voiceover("f2"):
            self.play(GrowArrow(look), run_time=0.4)
            self.play(Indicate(g.dir.body, color=T.PROGRESS), run_time=0.5)
            self.play(GrowArrow(fwd), run_time=0.3)
            self.play(send(fwd, T.SUCCESS, run_time=0.7))
            self.play(send(g.ws2, T.SUCCESS, run_time=0.6, reverse=True))
            self.until(0.6)  # "her phone acknowledges"
            self.play(send(g.ws2, T.MUTED, run_time=0.4, scale=0.6), run_time=0.4)
            self.play(send(fwd, T.MUTED, run_time=0.4, scale=0.6, reverse=True), run_time=0.4)
            t2 = tick(T.MUTED, double=True).move_to(t1, aligned_edge=LEFT)
            delivered = label("delivered", size=22, color=T.MUTED).next_to(t2, RIGHT, buff=0.1)
            self.play(ReplacementTransform(t1, t2), ReplacementTransform(sent, delivered), run_time=0.4)

        with self.voiceover("f3"):
            self.until(0.3)
            self.play(send(g.ws2, BLUE_TICK, run_time=0.4, scale=0.6), send(fwd, BLUE_TICK, run_time=0.4, scale=0.6,
                                                                          reverse=True))
            t3 = tick(BLUE_TICK, double=True).move_to(t2, aligned_edge=LEFT)
            read = label("read", size=22, color=BLUE_TICK).next_to(t3, RIGHT, buff=0.1)
            self.play(ReplacementTransform(t2, t3), ReplacementTransform(delivered, read), run_time=0.5)
        self.clear()


class Offline(Reel):
    def construct(self):
        g = layout()
        g.pri.set_opacity(0.3)
        g.ws2.set_opacity(0)
        self.add(g.you, g.pri, g.s1, g.s2, g.ws1, g.store)
        with self.voiceover("o1"):
            off = label("offline", size=22, color=T.FAILURE).next_to(g.pri.body, DOWN, buff=0.1)
            self.play(FadeIn(off), run_time=0.4)
            self.play(send(g.ws1, T.SUCCESS, run_time=0.6))
            waits = label("waits here", size=22, color=T.PROGRESS).next_to(g.store, RIGHT, buff=0.15)
            self.play(Indicate(g.store.body, color=T.PROGRESS), FadeIn(waits), run_time=0.6)
            self.until(0.4)  # "push notification"
            push = tag("Push: 1 new message", T.PROGRESS, 22).move_to(UP * 0.5 + RIGHT * 1.6)
            self.play(FadeIn(push), run_time=0.4)
            self.until(0.7)  # "when she reconnects"
            self.play(g.pri.animate.set_opacity(1), FadeOut(off), g.ws2.animate.set_opacity(1), run_time=0.5)
            fwd = Arrow(g.s1.body.get_right() + DOWN * 0.3, g.s2.body.get_left() + DOWN * 0.3, buff=0.15,
                        color=T.SUCCESS, stroke_width=T.STROKE)
            self.play(GrowArrow(fwd), run_time=0.3)
            self.play(send(fwd, T.SUCCESS, run_time=0.5))
            self.play(send(g.ws2, T.SUCCESS, run_time=0.5, reverse=True))

        self.clear(run_time=0.4)
        grp = Server("Chat server").scale(0.8).move_to(UP * 3.6)
        grp.label_side(RIGHT)
        members = VGroup(*[Client(None).scale(0.5) for _ in range(5)]).arrange(RIGHT, buff=0.35).move_to(UP * 1.4)
        fan = VGroup(*[varrow(grp, m, start=grp.body.get_bottom(), end=m.body.get_top()) for m in members])
        with self.voiceover("g1"):
            self.play(FadeIn(grp), FadeIn(members), *[GrowArrow(f) for f in fan], run_time=0.7)
            self.play(*[send(f, T.SUCCESS, run_time=0.8) for f in fan])
            cap = tag("one copy per member", T.PROGRESS, 24).move_to(DOWN * 0.2)
            self.play(FadeIn(cap), run_time=0.4)

        self.clear(run_time=0.4)
        lock = VGroup(RoundedRectangle(width=1.0, height=0.8, corner_radius=0.1, stroke_color=T.SUCCESS, stroke_width=T.STROKE,
                                       fill_color=T.SUCCESS, fill_opacity=0.25),
                      Arc(radius=0.32, start_angle=0, angle=PI, stroke_color=T.SUCCESS, stroke_width=T.STROKE))
        lock[1].next_to(lock[0], UP, buff=0)
        you = phone("You", UP * 3.4 + LEFT * 2.4)
        pri = phone("Priya", UP * 3.4 + RIGHT * 2.4, T.SUCCESS)
        srv = Server(None).scale(0.6).move_to(UP * 3.2)
        a = Arrow(you.body.get_right(), srv.body.get_left(), buff=0.1, color=T.MUTED, stroke_width=3)
        b = Arrow(srv.body.get_right(), pri.body.get_left(), buff=0.1, color=T.MUTED, stroke_width=3)
        env = lock.copy().scale(0.45)
        with self.voiceover("e1"):
            self.play(FadeIn(you), FadeIn(pri), FadeIn(srv), GrowArrow(a), GrowArrow(b), run_time=0.7)
            env.move_to(you.body)
            self.play(FadeIn(env, scale=0.5), run_time=0.4)
            self.play(env.animate.move_to(srv.body), run_time=0.8)
            sealed = label("server sees: sealed", size=22, color=T.MUTED).next_to(srv, DOWN, buff=0.15)
            self.play(FadeIn(sealed), run_time=0.3)
            self.play(env.animate.move_to(pri.body), run_time=0.8)
            e2e = tag("End-to-end encrypted", T.SUCCESS, 28).move_to(UP * 1.0)
            self.play(FadeIn(e2e), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("z1", [("Open WebSockets", T.SUCCESS), ("Directory: who's where", T.PROGRESS),
                          ("Store for offline users", T.NORMAL), ("Acks → ticks · fan-out for groups", T.MUTED)],
                   "Design the Instagram feed", 27)
