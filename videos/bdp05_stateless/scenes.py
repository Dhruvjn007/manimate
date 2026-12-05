"""Backend Dev Playlist #05: Stateless vs stateful (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, Step, send, label, heading, bubble, text_panel
from common.reel import Reel, fan, person, varrow, big_text, tag

T.apply(vertical=True)


def widen(f, dx=1.1):
    """Spread a 2-server fan apart and re-aim its arrows."""
    f.servers[0].shift(LEFT * dx)
    f.servers[1].shift(RIGHT * dx)
    for a, s in zip(f.outs, f.servers):
        a.put_start_and_end_on(f.mid.body.get_bottom() + DOWN * 0.12, s.body.get_top() + UP * 0.12)
    return f


def mem(server, text, color=T.PROGRESS):
    return tag(text, color, 22).next_to(server, DOWN, buff=0.2)


class Hook(Reel):
    def construct(self):
        f = widen(fan(1, 2, server_names=["Server A", "Server B"]))
        seats = mem(f.servers[0], "seats F7, F8")
        with self.voiceover("h1"):
            self.play(FadeIn(f), run_time=0.7)
            self.until(0.3)
            self.play(send(f.ins[0], T.NORMAL, 0.7), run_time=0.7)
            self.play(send(f.outs[0], T.NORMAL, 0.7), run_time=0.7)
            self.play(FadeIn(seats, shift=UP * 0.2), run_time=0.5)
        who = mem(f.servers[1], "who are you?", T.FAILURE)
        gone = big_text("Seats gone", T.FAILURE, 36).move_to(DOWN * 1.6)
        with self.voiceover("h2"):
            self.play(send(f.ins[0], T.NORMAL, 0.7), run_time=0.7)
            self.until(0.3)
            self.play(send(f.outs[1], T.NORMAL, 0.8), run_time=0.8)
            self.play(FadeIn(who, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            self.play(Write(gone), run_time=0.7)
        self.clear()


class Analogy(Reel):
    def construct(self):
        lt = tag("Chai stall", T.PROGRESS, 28).move_to(UP * 4.1 + LEFT * 1.8)
        rt = tag("Canteen counter", T.NORMAL, 28).move_to(UP * 4.1 + RIGHT * 1.8)
        owner = person("owner", T.PROGRESS, hat=True, size=1.2).move_to(UP * 2.6 + LEFT * 1.8)
        usual = bubble("The usual?", T.PROGRESS, 24).next_to(owner, DOWN, buff=0.3)
        sf = label("stateful", size=30, color=T.PROGRESS).move_to(DOWN * 0.3 + LEFT * 1.8)
        with self.voiceover("a1"):
            self.play(FadeIn(lt), FadeIn(owner), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(usual, scale=0.9), run_time=0.5)
            self.until(0.55)
            self.play(Write(sf), run_time=0.5)
        staff = VGroup(*[person(None, T.NORMAL, hat=True, size=0.7) for _ in range(3)]).arrange(RIGHT, buff=0.25)
        staff.move_to(UP * 2.6 + RIGHT * 1.8)
        tok = tag("Token #42", T.SUCCESS, 24).next_to(staff, DOWN, buff=0.5)
        sl = label("stateless", size=30, color=T.SUCCESS).move_to(DOWN * 0.3 + RIGHT * 1.8)
        with self.voiceover("a2"):
            self.play(FadeIn(rt), FadeIn(staff), run_time=0.6)
            self.until(0.25)
            self.play(FadeIn(tok, scale=0.9), run_time=0.5)
            self.play(LaggedStart(*[Indicate(s.body, color=T.SUCCESS) for s in staff], lag_ratio=0.3), run_time=1.0)
            self.until(0.65)
            self.play(Write(sl), run_time=0.5)
        self.clear()


class Stateless(Reel):
    def construct(self):
        h = heading("HTTP is stateless")
        c = Client("Phone").move_to(UP * 3.3 + LEFT * 2.3)
        s = Server("Server").scale(0.8).move_to(UP * 3.3 + RIGHT * 2.3)
        s.shift(UP * (c.body.get_center()[1] - s.body.get_center()[1]))
        a = Arrow(c.body.get_right(), s.body.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.12)
        req = text_panel([("POST /book", T.NORMAL), ("Cookie: session=42", T.PROGRESS),
                          ('{"seats": ["F7","F8"]}', T.FG)], T.NORMAL, mono=True, size=24).move_to(UP * 1.6)
        everything = label("carries everything", size=24, color=T.MUTED).next_to(req, DOWN, buff=0.15)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(c), FadeIn(s), GrowArrow(a), run_time=0.7)
            self.until(0.3)
            self.play(FadeIn(req, shift=DOWN * 0.2), run_time=0.6)
            self.until(0.65)
            self.play(FadeIn(everything), run_time=0.4)
        box = RoundedRectangle(width=2.6, height=0.7, corner_radius=0.1, stroke_color=T.MUTED, stroke_width=2,
                               fill_color=T.PANEL, fill_opacity=1).move_to(DOWN * 0.75)
        bl = label("server memory", size=20, color=T.MUTED).next_to(box, UP, buff=0.08)
        fill = label("user 42, F7, F8", size=22, color=T.PROGRESS).move_to(box)
        forget = tag("answers... then forgets", T.FAILURE, 26).move_to(DOWN * 1.65)
        with self.voiceover("s2"):
            self.play(FadeIn(box), FadeIn(bl), send(a, T.NORMAL, 0.8), run_time=0.8)
            self.play(FadeIn(fill), run_time=0.4)
            self.play(send(a, T.SUCCESS, 0.8, reverse=True), run_time=0.8)
            self.play(FadeOut(fill, scale=0.5), Flash(box, color=T.FAILURE), run_time=0.6)
            self.play(FadeIn(forget, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Why(Reel):
    def construct(self):
        h = heading("Why forget?")
        f = fan(1, 3, y_users=3.8, y_mid=2.4, y_srv=0.6)
        chips = VGroup(tag("any server can answer", T.SUCCESS, 24), tag("crash: nothing lost", T.SUCCESS, 24),
                       tag("just add servers", T.SUCCESS, 24)).arrange(DOWN, buff=0.18).move_to(DOWN * 1.15)
        with self.voiceover("y1"):
            self.play(Write(h), FadeIn(f), run_time=0.7)
            for i in (0, 2, 1):
                self.play(send(f.ins[0], T.NORMAL, 0.5), run_time=0.5)
                self.play(send(f.outs[i], T.NORMAL, 0.5), run_time=0.5)
            self.play(FadeIn(chips[0], shift=UP * 0.2), run_time=0.4)
        with self.voiceover("y2"):
            self.play(f.servers[1].set_status(T.FAILURE), run_time=0.5)
            self.play(send(f.ins[0], T.NORMAL, 0.5), run_time=0.5)
            self.play(send(f.outs[2], T.SUCCESS, 0.5), FadeIn(chips[1], shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(f.servers[1].set_status(T.SUCCESS), FadeIn(chips[2], shift=UP * 0.2), run_time=0.6)
        self.clear()


class MoveState(Reel):
    def construct(self):
        h = heading("Move the state out")
        f = widen(fan(1, 2, y_users=3.9, y_mid=2.7, y_srv=1.2, server_names=["A", "B"]), 0.8)
        cookie = tag("cookie: user=42", T.PROGRESS, 22).next_to(f.users[0], LEFT, buff=0.3)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(f), run_time=0.7)
            self.until(0.55)
            self.play(FadeIn(cookie, shift=LEFT * 0.2), run_time=0.5)
        db = Database(None).scale(0.6).move_to(DOWN * 0.6)
        dl = label("Redis / DB", size=24).next_to(db, RIGHT, buff=0.25)
        links = VGroup(*[varrow(s, db, start=s.body.get_bottom() + DOWN * 0.35, end=db.body.get_top())
                         for s in f.servers])
        found = tag("B finds F7, F8", T.SUCCESS, 26).move_to(DOWN * 1.6)
        with self.voiceover("m2"):
            self.play(FadeIn(db), FadeIn(dl), *[GrowArrow(l) for l in links], run_time=0.7)
            self.until(0.5)
            self.play(send(f.ins[0], T.PROGRESS, 0.6), run_time=0.6)
            self.play(send(f.outs[1], T.PROGRESS, 0.6), run_time=0.6)
            self.play(send(links[1], T.PROGRESS, 0.6), run_time=0.6)
            self.play(Indicate(db.body, color=T.SUCCESS), FadeIn(found, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Sticky(Reel):
    def construct(self):
        h = heading("Sticky sessions")
        f = widen(fan(3, 2, server_names=["A", "B"]), 0.8)
        colors = [T.PROGRESS, T.PROGRESS, T.NORMAL]
        stick = tag("same user, same server", T.PROGRESS, 26).move_to(DOWN * 0.9)
        with self.voiceover("k1"):
            self.play(Write(h), FadeIn(f), run_time=0.7)
            self.play(*[u.body.animate.set_color(c) for u, c in zip(f.users, colors)], run_time=0.4)
            self.play(FadeIn(stick), run_time=0.4)
            for i, s in ((0, 0), (1, 0), (2, 1)):
                self.play(send(f.ins[i], colors[i], 0.5), run_time=0.5)
                self.play(send(f.outs[s], colors[i], 0.5), run_time=0.5)
        lost = tag("2 users lose everything", T.FAILURE, 26).move_to(DOWN * 0.9)
        stuck = tag("can't rebalance load", T.FAILURE, 26).move_to(DOWN * 1.6)
        with self.voiceover("k2"):
            self.play(f.servers[0].set_status(T.FAILURE), run_time=0.5)
            self.play(f.users[0].body.animate.set_color(T.FAILURE), f.users[1].body.animate.set_color(T.FAILURE),
                      ReplacementTransform(stick, lost), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(stuck, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Stateful by nature")
        items = VGroup(*[Step(t, width=3.4, height=0.85, size=26).move_to([-1.0, y, 0])
                         for t, y in (("WebSocket chat", 3.4), ("Game server", 2.2), ("Database", 1.0))])
        tags = VGroup(*[tag("stateful", T.PROGRESS, 22).next_to(i, RIGHT, buff=0.3) for i in items])
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.5)
            for i, (it, tg) in enumerate(zip(items, tags)):
                self.until(0.25 + 0.22 * i)
                self.play(FadeIn(it), FadeIn(tg), run_time=0.5)
        keep = tag("keep web servers forgetful", T.SUCCESS, 28).move_to(DOWN * 0.6)
        with self.voiceover("w2"):
            self.play(*[it.set_state(T.PROGRESS) for it in items], run_time=0.6)
            self.until(0.45)
            self.play(FadeIn(keep, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Servers forget", T.NORMAL), ("Request carries who you are", T.PROGRESS),
                          ("State in a shared store", T.SUCCESS)], "What makes an API RESTful", 6)
