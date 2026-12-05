"""System Design Playlist #02: Client-server model (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, send, label, heading, bubble, text_panel
from common.reel import Reel, person, varrow, big_text, tag

T.apply(vertical=True)


def phone(scale=1.0):
    """A tall phone outline (vertical rounded rectangle with a notch)."""
    body = RoundedRectangle(width=1.5, height=2.7, corner_radius=0.22, stroke_color=T.NORMAL,
                            stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    notch = RoundedRectangle(width=0.45, height=0.1, corner_radius=0.05, stroke_width=0,
                             fill_color=T.MUTED, fill_opacity=1).next_to(body.get_top(), DOWN, buff=0.15)
    g = VGroup(body, notch).scale(scale)
    g.body = body
    return g


def rows(n, width=1.1, color=T.NORMAL):
    """Placeholder list rows (restaurant cards) for the phone screen."""
    return VGroup(*[VGroup(RoundedRectangle(width=width, height=0.28, corner_radius=0.05, stroke_width=0,
                                            fill_color=color, fill_opacity=0.45))
                    for _ in range(n)]).arrange(DOWN, buff=0.12)


class Hook(Reel):
    def construct(self):
        p = phone(1.2).move_to(UP * 2.3)
        icon = VGroup(RoundedRectangle(width=0.7, height=0.7, corner_radius=0.15, stroke_width=0,
                                       fill_color=T.FAILURE, fill_opacity=1),
                      label("Z", size=34, color=T.FG))
        icon[1].move_to(icon[0])
        icon.move_to(p.body)
        list_ = rows(5).move_to(p.body)
        with self.voiceover("h1"):
            self.play(FadeIn(p), FadeIn(icon), run_time=0.6)
            self.play(Indicate(icon, scale_factor=0.85), run_time=0.5)
            self.play(FadeOut(icon), LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in list_], lag_ratio=0.15),
                      run_time=1.0)
        q = big_text("Where did it come from?", T.PROGRESS, size=38).move_to(DOWN * 0.6)
        with self.voiceover("h2"):
            self.play(Indicate(list_, color=T.PROGRESS), run_time=0.8)
            self.until(0.45)
            self.play(Write(q), run_time=0.8)
        self.clear()


class Roles(Reel):
    def construct(self):
        h = heading("Think: a restaurant")
        cust = person("Customer", T.NORMAL).move_to(UP * 3.0)
        cust[1].next_to(cust.body, UP, buff=0.12)
        kitchen = person("Kitchen", T.PROGRESS, hat=True).move_to(UP * 0.2)
        down = varrow(cust, kitchen, start=cust.body.get_bottom() + LEFT * 0.35,
                      end=kitchen.body.get_top() + LEFT * 0.35 + UP * 0.35)
        order = label("Order", size=24, color=T.NORMAL).next_to(down, LEFT, buff=0.15)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(cust), run_time=0.7)
            self.play(GrowArrow(down), FadeIn(order), FadeIn(kitchen), run_time=0.8)
            self.play(send(down, T.NORMAL, run_time=1.0))
            self.until(0.6)
            up = varrow(kitchen, cust, start=kitchen.body.get_top() + RIGHT * 0.35 + UP * 0.35,
                        end=cust.body.get_bottom() + RIGHT * 0.35)
            food = label("Food", size=24, color=T.SUCCESS).next_to(up, RIGHT, buff=0.15)
            self.play(GrowArrow(up), FadeIn(food), run_time=0.5)
            self.play(send(up, T.SUCCESS, run_time=1.0))

        client = Client("Client: asks").scale(1.4).move_to(UP * 3.0 + LEFT * 1.3)
        client.label_side(RIGHT)
        server = Server("Server: answers").scale(1.2).move_to(UP * 0.2 + LEFT * 1.3)
        server.label_side(RIGHT)
        with self.voiceover("r2"):
            self.play(FadeOut(VGroup(h, down, up, order, food)), ReplacementTransform(cust, client), run_time=0.8)
            self.play(Indicate(client.body), run_time=0.6)
        with self.voiceover("r3"):
            self.play(ReplacementTransform(kitchen, server), run_time=0.8)
            dc = label("Data centre, always on", size=24, color=T.MUTED).next_to(server, DOWN, buff=0.3)
            self.play(FadeIn(dc), server.set_status(T.SUCCESS), run_time=0.6)
            a = varrow(client, server)
            self.play(GrowArrow(a), run_time=0.4)
            self.play(send(a, T.NORMAL, run_time=0.9))
            self.play(send(a, T.SUCCESS, run_time=0.9, reverse=True))
        self.clear()


class Journey(Reel):
    def construct(self):
        client = Client("Your phone").scale(1.1).move_to(UP * 4.0 + LEFT * 1.6)
        server = Server("Server").move_to(UP * 0.9 + LEFT * 1.6)
        db = Database("Database").scale(0.75).move_to(UP * 0.9 + RIGHT * 2.0)
        client.label_side(RIGHT)
        server.label_side(LEFT)
        server.name_label.next_to(server.body, DOWN, buff=0.15)
        net = varrow(client, server)
        net_l = label("Internet", size=22, color=T.MUTED).next_to(net, LEFT, buff=0.15)
        to_db = varrow(server, db)

        step = VGroup()
        with self.voiceover("j1"):
            self.play(FadeIn(client), run_time=0.5)
            self.until(0.4)  # "finds the server's address"
            addr = tag("Find address: DNS", T.MUTED, size=24).move_to(UP * 2.6 + RIGHT * 1.5)
            self.play(FadeIn(addr, shift=LEFT * 0.2), run_time=0.5)
            self.play(FadeIn(server), GrowArrow(net), FadeIn(net_l), run_time=0.7)
            self.play(addr.animate.set_opacity(0.35), run_time=0.3)

        req = text_panel([("GET /restaurants", T.PROGRESS), ("near: Jaipur", T.FG)], mono=True, size=22,
                         width=4.6).move_to(DOWN * 1.15)
        with self.voiceover("j2"):
            self.play(FadeIn(req, shift=UP * 0.2), run_time=0.5)
            self.play(send(net, T.PROGRESS, run_time=1.4))
        with self.voiceover("j3"):
            self.play(FadeIn(db), GrowArrow(to_db), run_time=0.5)
            self.play(send(to_db, T.PROGRESS, run_time=0.8))
            self.play(send(to_db, T.SUCCESS, run_time=0.8, reverse=True))
        res = text_panel([("200 OK", T.SUCCESS), ("Spice Hut  4.3  25 min", T.FG), ("Dosa Plaza 4.5  30 min", T.FG)],
                         mono=True, size=20, width=4.6).move_to(DOWN * 1.15)
        with self.voiceover("j4"):
            self.play(ReplacementTransform(req, res), run_time=0.6)
            self.play(send(net, T.SUCCESS, run_time=1.4, reverse=True))
        screen = rows(3, width=0.9, color=T.SUCCESS).scale(0.8).move_to(client.body)
        with self.voiceover("j5"):
            self.play(FadeIn(screen), Indicate(client.body, color=T.SUCCESS), run_time=0.8)
            self.until(0.55)
            ms = tag("~ 300 ms", T.SUCCESS, size=30).move_to(UP * 2.6 + RIGHT * 1.6)
            self.play(FadeOut(addr), FadeIn(ms, scale=0.9), run_time=0.6)
        self.clear()


class Why(Reel):
    def construct(self):
        h = heading("Why split it?")
        server = Server("Server").scale(1.1).move_to(UP * 2.2)
        server.label_side(RIGHT)
        phones = VGroup(*[Client(None) for _ in range(4)]).scale(0.6).arrange(RIGHT, buff=0.45).move_to(DOWN * 0.3)
        lines = VGroup(*[varrow(server, p, start=server.body.get_bottom(), end=p.body.get_top()) for p in phones])
        pts = [tag("1. Holds all the data", T.NORMAL), tag("2. Update once, all see it", T.SUCCESS),
               tag("3. Rules stay safe", T.PROGRESS)]
        for p in pts:
            p.move_to(DOWN * 1.5)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(server), FadeIn(phones), run_time=0.8)
            db = Database(None).scale(0.5).next_to(server.body, LEFT, buff=0.4)
            self.play(FadeIn(db), FadeIn(pts[0], shift=UP * 0.2), run_time=0.6)
            self.play(Indicate(db, color=T.NORMAL), run_time=0.6)
        with self.voiceover("w2"):
            self.play(FadeOut(pts[0]), FadeIn(pts[1], shift=UP * 0.2), *[GrowArrow(l) for l in lines], run_time=0.7)
            self.until(0.4)
            self.play(LaggedStart(*[send(l, T.SUCCESS, run_time=0.8) for l in lines], lag_ratio=0.15))
        with self.voiceover("w3"):
            self.play(FadeOut(pts[1]), FadeIn(pts[2], shift=UP * 0.2), run_time=0.5)
            lock = VGroup(RoundedRectangle(width=0.6, height=0.45, corner_radius=0.06, stroke_color=T.PROGRESS,
                                           stroke_width=T.STROKE, fill_color=T.PROGRESS, fill_opacity=0.25),
                          Arc(radius=0.2, start_angle=0, angle=PI, stroke_color=T.PROGRESS, stroke_width=T.STROKE))
            lock[1].next_to(lock[0], UP, buff=0)
            lock.next_to(server.body, RIGHT, buff=0.25).shift(DOWN * 0.1)
            self.play(server.name_label.animate.set_opacity(0), FadeIn(lock, scale=0.8), run_time=0.6)
            self.until(0.6)
            self.play(Indicate(lock, color=T.PROGRESS), run_time=0.7)
        self.clear()


class Failure(Reel):
    def construct(self):
        server = Server("Server down").scale(1.1).move_to(UP * 3.3)
        server.label_side(RIGHT)
        phones = VGroup(*[phone(0.45) for _ in range(3)]).arrange(RIGHT, buff=0.5).move_to(UP * 0.5)
        spinners = VGroup(*[Arc(radius=0.2, angle=1.5 * PI, stroke_color=T.MUTED, stroke_width=4).move_to(p.body)
                            for p in phones])
        lines = VGroup(*[varrow(server, p, start=server.body.get_bottom(), end=p.body.get_top()) for p in phones])
        with self.voiceover("f1"):
            self.play(FadeIn(server), FadeIn(phones), *[GrowArrow(l) for l in lines], run_time=0.8)
            self.until(0.4)  # "if the server is down"
            self.play(server.set_status(T.FAILURE), lines.animate.set_color(T.FAILURE), run_time=0.6)
            self.add(spinners)
            self.play(*[Rotate(s, -2 * PI, about_point=s.get_arc_center()) for s in spinners], run_time=1.6,
                      rate_func=linear)
            self.play(*[Rotate(s, -2 * PI, about_point=s.get_arc_center()) for s in spinners], run_time=1.6,
                      rate_func=linear)

        a = phone(0.6).move_to(UP * 1.5 + LEFT * 2.0)
        b = phone(0.6).move_to(UP * 1.5 + RIGHT * 2.0)
        link = DashedLine(a.body.get_right(), b.body.get_left(), buff=0.15, color=T.SUCCESS, stroke_width=T.STROKE)
        p2p = tag("Peer to peer: no server", T.SUCCESS, size=28).move_to(DOWN * 0.8)
        with self.voiceover("f2"):
            self.play(FadeOut(VGroup(server, phones, lines, spinners)), run_time=0.5)
            self.play(FadeIn(a), FadeIn(b), run_time=0.5)
            self.until(0.35)  # "over Bluetooth"
            self.play(Create(link), run_time=0.6)
            for _ in range(2):
                self.play(send(link, T.SUCCESS, run_time=0.8))
            self.until(0.7)
            self.play(FadeIn(p2p, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Client asks", T.NORMAL), ("Server answers", T.SUCCESS),
                          ("Internet carries messages", T.MUTED)],
                   "Vertical vs horizontal scaling", 3)
