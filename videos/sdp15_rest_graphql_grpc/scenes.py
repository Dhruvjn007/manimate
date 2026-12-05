"""System Design Playlist #15: REST vs GraphQL vs gRPC (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, ToolCard, send, label, heading, text_panel
from common.reel import Reel, varrow, big_text, tag

T.apply(vertical=True)


def app_server(y_app=4.0, y_srv=0.9, app_name="App", srv_name="Server"):
    app = Client(app_name).scale(0.9).move_to(UP * y_app + LEFT * 1.8)
    app.label_side(LEFT)
    srv = Server(srv_name).scale(0.85).move_to(UP * y_srv + LEFT * 1.8)
    srv.label_side(LEFT)
    return app, srv


class Hook(Reel):
    def construct(self):
        app = Client("App").scale(1.0).move_to(UP * 3.9)
        app.label_side(LEFT)
        srv = Server("Server").scale(0.9).move_to(UP * 1.3)
        srv.label_side(LEFT)
        api = tag("API", T.PROGRESS, 28).move_to(UP * 2.6 + RIGHT * 1.2)
        a = varrow(app, srv)
        styles = VGroup(tag("REST", T.NORMAL, 30), tag("GraphQL", "#E535AB", 30), tag("gRPC", T.SUCCESS, 30))
        styles.arrange(RIGHT, buff=0.35).move_to(DOWN * 0.8)
        with self.voiceover("h1"):
            self.play(FadeIn(app), FadeIn(srv), GrowArrow(a), run_time=0.7)
            self.play(FadeIn(api), send(a, T.PROGRESS, run_time=0.9))
            self.until(0.6)
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in styles], lag_ratio=0.3), run_time=1.0)
        self.clear()


class Rest(Reel):
    def construct(self):
        h = heading("REST")
        routes = text_panel([("GET    /users/42", T.SUCCESS), ("POST   /orders", T.PROGRESS),
                             ("DELETE /posts/7", T.FAILURE)], mono=True, size=26, width=6.0).move_to(UP * 3.0)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(routes[0]), run_time=0.6)
            self.until(0.4)
            for row in routes[1]:
                self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.45)
        pros = VGroup(tag("Simple", T.SUCCESS, 26), tag("Works everywhere", T.SUCCESS, 26), tag("Easy to cache", T.SUCCESS, 26))
        pros.arrange(DOWN, buff=0.18).move_to(UP * 0.6)
        with self.voiceover("r2"):
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in pros], lag_ratio=0.3), run_time=1.2)

        app = Client("Profile screen").scale(0.8).move_to(UP * 3.9 + LEFT * 2.0)
        app.label_side(DOWN, buff=0.1)
        srv = Server(None).scale(0.8).move_to(UP * 0.9 + LEFT * 2.0)
        calls = VGroup(*[tag(t, T.NORMAL, 22) for t in ("GET /users/42", "GET /users/42/posts", "GET /users/42/followers")])
        calls.arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to(UP * 2.4 + RIGHT * 1.3)
        a = varrow(app, srv, start=app.name_label.get_bottom(), end=srv.body.get_top())
        with self.voiceover("r3"):
            self.play(FadeOut(routes), FadeOut(pros), FadeIn(app), FadeIn(srv), GrowArrow(a), run_time=0.7)
            for c in calls:
                self.play(FadeIn(c, shift=LEFT * 0.2), send(a, T.NORMAL, run_time=0.6), run_time=0.6)
            self.until(0.65)  # "fields you never use"
            extra = text_panel([("name, photo,", T.FG), ("address, dob, gst...", T.FAILURE)], size=22, width=4.0)
            extra.move_to(DOWN * 0.9)
            self.play(FadeIn(extra), run_time=0.5)
            self.play(Indicate(extra[1][1], color=T.FAILURE), run_time=0.6)
        self.clear()


class GraphQL(Reel):
    def construct(self):
        h = heading("GraphQL")
        q = text_panel([("query {", T.FG), ("  user(id: 42) {", T.FG), ("    name", "#E535AB"),
                        ("    posts { title }", "#E535AB"), ("  }", T.FG), ("}", T.FG)], mono=True, size=24, width=5.0)
        q.move_to(UP * 2.7)
        one = tag("One endpoint: /graphql", T.PROGRESS, 26).move_to(UP * 0.4)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(one), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(q), run_time=0.7)
            self.until(0.65)  # "exactly the fields it wants"
            self.play(Indicate(q[1][2], color="#E535AB"), Indicate(q[1][3], color="#E535AB"), run_time=0.8)

        pro = tag("Great for many screens", T.SUCCESS, 26).move_to(DOWN * 0.5)
        cons = VGroup(tag("Harder to cache", T.FAILURE, 24), tag("Heavy queries possible", T.FAILURE, 24))
        cons.arrange(RIGHT, buff=0.2).move_to(DOWN * 1.35)
        if cons.width > T.STAGE_W:
            cons.scale_to_fit_width(T.STAGE_W)
        with self.voiceover("g2"):
            self.play(FadeIn(pro, shift=UP * 0.2), run_time=0.5)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cons], lag_ratio=0.4), run_time=0.9)
        self.clear()


class Grpc(Reel):
    def construct(self):
        h = heading("gRPC")
        s1 = Server("Orders").scale(0.85).move_to(UP * 3.0 + LEFT * 2.0)
        s2 = Server("Payments").scale(0.85).move_to(UP * 3.0 + RIGHT * 2.0)
        link = Arrow(s1.body.get_right(), s2.body.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE)
        code = text_panel([("payments.Charge(order)", T.SUCCESS)], mono=True, size=24, width=5.6).move_to(UP * 1.0)
        bits = Text("0110 1001", font="DejaVu Sans Mono", font_size=22, color=T.MUTED).next_to(link, UP, buff=0.15)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(s1), FadeIn(s2), GrowArrow(link), run_time=0.8)
            self.until(0.3)  # "compact binary messages"
            self.play(FadeIn(bits), send(link, T.SUCCESS, run_time=0.6))
            self.until(0.65)  # "calling a function"
            self.play(FadeIn(code), run_time=0.6)

        with self.voiceover("p2"):
            self.play(LaggedStart(*[send(link, T.SUCCESS, run_time=0.4) for _ in range(6)], lag_ratio=0.15))
            fast = tag("Very fast · streaming", T.SUCCESS, 26).move_to(DOWN * 0.3)
            self.play(FadeIn(fast), run_time=0.4)
            self.until(0.5)
            cons = tag("Browsers struggle · not readable", T.FAILURE, 24).move_to(DOWN * 1.2)
            self.play(FadeIn(cons), run_time=0.5)
        self.clear()


class Pick(Reel):
    def construct(self):
        h = heading("Which one?")
        rows = VGroup(
            VGroup(tag("REST", T.NORMAL, 30), label("public APIs, simple apps", size=26)),
            VGroup(tag("GraphQL", "#E535AB", 30), label("many screens, varied data", size=26)),
            VGroup(tag("gRPC", T.SUCCESS, 30), label("service to service", size=26)),
        )
        for r in rows:
            r.arrange(DOWN, buff=0.15)
        rows.arrange(DOWN, buff=0.45).move_to(UP * 2.2)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.0, 0.3, 0.68)):
                self.until(frac)
                self.play(FadeIn(rows[i], shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("REST: simple", T.NORMAL), ("GraphQL: flexible", "#E535AB"), ("gRPC: fast", T.SUCCESS)],
                   "Polling vs WebSockets vs SSE", 16)
