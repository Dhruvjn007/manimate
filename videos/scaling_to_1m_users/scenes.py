"""Scaling a system from 1 to 1 million users (~6 min).

Audio:    python -m common.tts videos/scaling_to_1m_users
Preview:  python -m common.build videos/scaling_to_1m_users
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

from manim import *  # noqa: F403

from common import theme as T
from common.components import (Client, Server, Database, Cache, Step, CDN, UserCounter,
                               LoadBalancer as LBox, Queue as QBox,
                               connect, send, label, heading, bubble, chip)
from common.narration import NarratedScene

T.apply()


# ---------- helpers ----------

def tint(component, color):
    """Animation: recolor a component's outline (animates the whole component to keep layering)."""
    component.generate_target()
    component.target.body.set_stroke(color)
    return MoveToTarget(component)


def counter(value):
    return UserCounter(value).to_corner(UR, buff=0.4)


def server_column(n, x, scale=0.55, buff=0.4):
    return VGroup(*[Server(None) for _ in range(n)]).scale(scale).arrange(DOWN, buff=buff).move_to(RIGHT * x)


def moral(text, color=T.SUCCESS, size=30):
    return label(text, size=size, color=color).to_edge(DOWN, buff=0.45)


def food_stall():
    """Video-only icon: a striped awning over a counter, a cook and some ingredients."""
    desk = Rectangle(width=3.2, height=1.2, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                     fill_color=T.PANEL, fill_opacity=1)
    top = desk.get_top()[1]
    posts = VGroup(*[Line([x, top, 0], [x, top + 1.9, 0]) for x in (-1.5, 1.5)]).set_stroke(T.MUTED, T.STROKE)
    stripes = VGroup(*[
        Rectangle(width=3.6 / 6, height=0.5, stroke_width=0,
                  fill_color=T.FAILURE if i % 2 == 0 else T.FG, fill_opacity=0.9)
        for i in range(6)
    ]).arrange(RIGHT, buff=0).move_to([0, top + 2.1, 0])
    head = Circle(radius=0.25, stroke_color=T.PROGRESS, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    head.move_to([0, top + 0.6, 0])
    hat = Rectangle(width=0.36, height=0.22, stroke_width=0, fill_color=T.FG, fill_opacity=1)
    hat.next_to(head, UP, buff=0.02)
    torso = Arc(radius=0.4, start_angle=0, angle=PI, stroke_color=T.PROGRESS, stroke_width=T.STROKE)
    torso.next_to(head, DOWN, buff=0.03)
    cook = VGroup(torso, head, hat)
    jars = VGroup(*[Square(0.22, stroke_width=0, fill_color=c, fill_opacity=0.9)
                    for c in (T.SUCCESS, T.PROGRESS, T.NORMAL, T.FAILURE)]).arrange(RIGHT, buff=0.12)
    jars.move_to(desk).shift(DOWN * 0.15)
    g = VGroup(posts, stripes, cook, desk, jars)
    g.cook, g.desk = cook, desk
    return g


class Scene_(NarratedScene):
    def clear(self, run_time=0.6, keep=()):
        gone = [m for m in self.mobjects if m not in keep]
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)


# ---------- 1. Problem ----------

class Problem(Scene_):
    def construct(self):
        users = counter("1")
        clients = VGroup(*[Client(None) for _ in range(5)]).scale(0.6).arrange(DOWN, buff=0.35).move_to(LEFT * 5.3)
        server = Server("One server").move_to(RIGHT * 0.6)
        parts = VGroup(*[chip(t, T.MUTED, size=20) for t in ("Code", "Database", "Files")])
        parts.arrange(DOWN, buff=0.15, aligned_edge=LEFT).next_to(server.body, RIGHT, buff=0.45)
        ins = VGroup(*[connect(c, server, end_shift=UP * 0.15 * (2 - i)) for i, c in enumerate(clients)])

        with self.voiceover("p1"):
            self.play(FadeIn(users), FadeIn(clients[2]), FadeIn(server), GrowArrow(ins[2]), run_time=1.0)
            self.until(0.3)  # "the code, the database, the files"
            self.play(LaggedStart(*[FadeIn(p, shift=LEFT * 0.2) for p in parts], lag_ratio=0.5), run_time=1.6)
            self.until(0.75)  # "perfect"
            self.play(send(ins[2], T.NORMAL, run_time=1.0))
            self.play(send(ins[2], T.SUCCESS, run_time=1.0, reverse=True))

        with self.voiceover("p2"):
            self.until(0.18)  # "a hundred users"
            self.play(users.to("100"), FadeIn(clients[1]), FadeIn(clients[3]), GrowArrow(ins[1]), GrowArrow(ins[3]),
                      run_time=0.6)
            self.until(0.27)  # "a thousand"
            self.play(users.to("1K"), FadeIn(clients[0]), FadeIn(clients[4]), GrowArrow(ins[0]), GrowArrow(ins[4]),
                      run_time=0.6)
            self.until(0.36)  # "ten thousand"
            self.play(users.to("10K"), run_time=0.5)
            flood = LaggedStart(*[send(ins[i % 5], T.NORMAL, run_time=0.8) for i in range(18)], lag_ratio=0.12)
            self.play(flood, server.set_status(T.PROGRESS), run_time=2.6)
            self.until(0.7)  # "maxes out"
            self.play(server.set_status(T.FAILURE), run_time=0.5)
            self.play(LaggedStart(*[send(a, T.NORMAL, run_time=1.2, lost_at=0.8) for a in ins], lag_ratio=0.15))

        with self.voiceover("p3"):
            dies = label("Dies on launch day", size=34, color=T.FAILURE).to_edge(UP, buff=0.5)
            self.play(Write(dies), run_time=0.8)
            self.until(0.6)  # "one bottleneck at a time"
            self.play(FadeIn(moral("One bottleneck at a time", T.PROGRESS), shift=UP * 0.2), run_time=0.6)

        self.clear()


# ---------- 2. FoodStall ----------

class FoodStall(Scene_):
    def construct(self):
        stall = food_stall().move_to(RIGHT * 2.8 + DOWN * 0.3)
        cook_name = label("Cook", size=22, color=T.PROGRESS).next_to(stall.cook, RIGHT, buff=0.2)
        line_y = stall.desk.get_center()[1]
        people = VGroup(*[Dot(radius=0.15, color=T.NORMAL) for _ in range(10)]).arrange(LEFT, buff=0.3)
        people.move_to([0.6, line_y, 0], aligned_edge=RIGHT)

        with self.voiceover("f1"):
            self.play(FadeIn(stall), FadeIn(cook_name), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(p) for p in people[:3]], lag_ratio=0.3), run_time=1.0)
            self.until(0.6)  # "keep every ingredient"
            self.play(Indicate(stall[4], color=T.PROGRESS), run_time=1.0)

        fixes = VGroup(*[chip(t, T.SUCCESS, size=24) for t in ("Pantry", "More cooks", "Prepped food")])
        fixes.arrange(RIGHT, buff=0.4).to_edge(UP, buff=0.6).shift(LEFT * 1.5)
        with self.voiceover("f2"):
            self.play(LaggedStart(*[FadeIn(p, shift=RIGHT * 0.2) for p in people[3:]], lag_ratio=0.15),
                      Indicate(stall.cook, color=T.FAILURE), run_time=1.6)
            for f, at in zip(fixes, (0.5, 0.65, 0.78)):
                self.until(at)
                self.play(FadeIn(f, shift=DOWN * 0.2), run_time=0.4)

        client = Client("Users").move_to(LEFT * 4)
        server = Server("Server").move_to(RIGHT * 2.5)
        arrow = connect(client, server)
        with self.voiceover("f3"):
            self.clear(run_time=0.5)
            self.play(FadeIn(server), FadeIn(client), GrowArrow(arrow), run_time=0.8)
            self.play(LaggedStart(*[send(arrow, T.NORMAL, run_time=1.0) for _ in range(3)], lag_ratio=0.35))

        self.clear()


# ---------- 3. SplitDB ----------

class SplitDB(Scene_):
    def construct(self):
        users = counter("100")
        client = Client("Users").move_to(LEFT * 5.2)
        server = Server("App + DB").move_to(LEFT * 0.5)
        a1 = connect(client, server)
        self.add(users, client, server, a1)

        app = Server("App server").move_to(LEFT * 1.6)
        db = Database("Database").move_to(RIGHT * 2.8)
        a1b = connect(client, app)
        a2 = connect(app, db)
        with self.voiceover("s1"):
            self.until(0.3)  # "move the database onto its own machine"
            self.play(ReplacementTransform(server, app), Transform(a1, a1b), run_time=0.8)
            self.play(FadeIn(db, shift=LEFT * 0.4), GrowArrow(a2), run_time=0.8)

        with self.voiceover("s2"):
            self.play(send(a1, T.NORMAL, run_time=0.9), Indicate(app.body, color=T.NORMAL, scale_factor=1.05))
            self.until(0.3)  # "the database server handles data"
            self.play(send(a2, T.NORMAL, run_time=0.9))
            self.play(Indicate(db.body, color=T.SUCCESS, scale_factor=1.05), run_time=0.6)
            self.play(send(a2, T.SUCCESS, run_time=0.8, reverse=True))
            self.play(send(a1, T.SUCCESS, run_time=0.8, reverse=True))
            self.until(0.75)
            self.play(FadeIn(moral("Separate app and data"), shift=UP * 0.2), run_time=0.6)

        self.clear()


# ---------- 4. Vertical ----------

class Vertical(Scene_):
    def construct(self):
        users = counter("1K")
        head = heading("Scale up")
        server = Server(None).move_to(DOWN * 1.75)
        price = chip("$", T.SUCCESS, size=26).next_to(server, RIGHT, buff=0.3)
        self.add(users)

        def grow(f, cost, color):
            server.generate_target()
            server.target.scale(f, about_edge=DOWN)
            new_price = chip(cost, color, size=26).next_to(server.target, RIGHT, buff=0.3)
            return AnimationGroup(MoveToTarget(server), Transform(price, new_price))

        with self.voiceover("v1"):
            self.play(FadeIn(head), FadeIn(server), FadeIn(price), run_time=0.8)
            self.until(0.15)  # "a bigger server"
            self.play(grow(1.4, "$$", T.SUCCESS), run_time=1.0)
            self.until(0.35)  # "more CPU, more memory"
            self.play(grow(1.3, "$$$", T.PROGRESS), run_time=1.0)

        ceiling_y = 2.3
        ceiling = DashedLine([-3.0, ceiling_y, 0], [3.0, ceiling_y, 0], color=T.FAILURE, stroke_width=T.STROKE)
        ceiling_name = label("Biggest machine", size=22, color=T.FAILURE).next_to(ceiling, UP, buff=0.12)
        with self.voiceover("v2"):
            self.until(0.2)  # "there's a ceiling"
            self.play(Create(ceiling), FadeIn(ceiling_name), run_time=0.8)
            f = (ceiling_y - 0.05 - server.get_bottom()[1]) / server.height
            self.play(grow(f, "$$$$$$$", T.FAILURE), run_time=1.4)
            self.play(Indicate(ceiling, color=T.FAILURE), run_time=0.6)
            self.until(0.7)  # "price climbs much faster"
            self.play(Indicate(price, color=T.FAILURE, scale_factor=1.3), run_time=0.8)

        client = Client("Users").scale(0.8).move_to(LEFT * 5.6 + DOWN * 0.6)
        arrow = connect(client, server)
        with self.voiceover("v3"):
            self.play(FadeIn(client), GrowArrow(arrow), run_time=0.6)
            self.play(send(arrow, T.SUCCESS, run_time=1.0))
            self.until(0.3)  # "if it crashes"
            self.play(server.set_status(T.FAILURE), run_time=0.5)
            self.play(LaggedStart(*[send(arrow, T.NORMAL, run_time=1.0, lost_at=0.7) for _ in range(3)],
                                  lag_ratio=0.3))
            self.until(0.7)
            self.play(FadeIn(moral("Single point of failure", T.FAILURE), shift=UP * 0.2), run_time=0.6)

        self.clear()


# ---------- 5. LoadBalancer ----------

class LoadBalancer(Scene_):
    def construct(self):
        users = counter("10K")
        head = heading("Scale out")
        client = Client("Users").move_to(LEFT * 5.6)
        lb = LBox("Load balancer").move_to(LEFT * 1.8)
        x = 3.0
        servers = VGroup(*[Server(None) for _ in range(4)]).scale(0.6)
        servers.arrange(DOWN, buff=0.45).move_to(RIGHT * x)
        pos4 = [s.get_center() for s in servers]
        three = servers[:3]
        three.move_to(RIGHT * x)
        name = label("Servers", size=22).next_to(three, DOWN, buff=0.25)
        a_in = connect(client, lb)
        outs = VGroup(*[connect(lb, s) for s in three])
        self.add(users)

        with self.voiceover("l1"):
            big = Server(None).scale(1.6).move_to(RIGHT * x)
            self.play(FadeIn(head), FadeIn(big), run_time=0.6)
            self.until(0.3)  # "many ordinary ones"
            self.play(ReplacementTransform(big, three), run_time=1.0)
            self.play(FadeIn(name), run_time=0.4)

        with self.voiceover("l2"):
            self.play(FadeIn(client), FadeIn(lb), GrowArrow(a_in), *[GrowArrow(a) for a in outs], run_time=0.9)
            self.until(0.35)  # "passes each one to a server, taking turns"
            self.play(LaggedStart(*[Succession(send(a_in, T.NORMAL, run_time=0.7),
                                               send(outs[i % 3], T.SUCCESS, run_time=0.7)) for i in range(6)],
                                  lag_ratio=0.3), run_time=4.0)

        with self.voiceover("l3"):
            self.until(0.08)  # "if one server dies"
            self.play(three[1].set_status(T.FAILURE), outs[1].animate.set_opacity(0.15), run_time=0.6)
            self.play(LaggedStart(*[Succession(send(a_in, T.NORMAL, run_time=0.6),
                                               send(outs[(0, 2)[i % 2]], T.SUCCESS, run_time=0.6)) for i in range(4)],
                                  lag_ratio=0.3), run_time=2.6)
            self.until(0.68)  # "just add another server"
            new_outs = VGroup(*[connect(lb, Dot(p)) for p in pos4])
            self.play(*[three[i].animate.move_to(pos4[i]) for i in range(3)],
                      *[Transform(outs[i], new_outs[i]) for i in range(3)],
                      name.animate.next_to(VGroup(*[Dot(p) for p in pos4]), DOWN, buff=0.7), run_time=0.8)
            outs[1].set_opacity(0.15)
            self.play(FadeIn(servers[3], shift=LEFT * 0.3), GrowArrow(new_outs[3]), run_time=0.6)
            self.play(LaggedStart(*[send(new_outs[i], T.SUCCESS, run_time=0.7) for i in (0, 2, 3)], lag_ratio=0.3))

        self.clear()


# ---------- 6. Stateless ----------

class Stateless(Scene_):
    def construct(self):
        users = counter("10K")
        client = Client("Alice").move_to(LEFT * 5.6)
        lb = LBox("Load balancer").move_to(LEFT * 2.6)
        a = Server("A").scale(0.75).move_to(RIGHT * 0.9 + UP * 1.5)
        b = Server("B").scale(0.75).move_to(RIGHT * 0.9 + DOWN * 1.5)
        a_in = connect(client, lb)
        to_a, to_b = connect(lb, a), connect(lb, b)
        self.add(users, client, lb, a, b, a_in, to_a, to_b)

        sess = chip("Alice's session", T.PROGRESS, size=18).next_to(a.body, RIGHT, buff=0.3)
        with self.voiceover("t1"):
            self.play(send(a_in, T.NORMAL, run_time=0.8))
            self.play(send(to_a, T.NORMAL, run_time=0.8))
            self.until(0.5)  # "remembers their session"
            self.play(FadeIn(sess, shift=LEFT * 0.2), run_time=0.5)

        who = bubble("Who are you?", T.FAILURE, size=22).next_to(b.body, RIGHT, buff=0.3)
        out = label("Logged out!", size=24, color=T.FAILURE).next_to(client, UP, buff=0.25)
        with self.voiceover("t2"):
            self.play(send(a_in, T.NORMAL, run_time=0.8))
            self.play(send(to_b, T.NORMAL, run_time=0.8))
            self.until(0.45)  # "no idea who they are"
            self.play(FadeIn(who), b.set_status(T.FAILURE), run_time=0.5)
            self.play(send(to_b, T.FAILURE, run_time=0.7, reverse=True))
            self.play(send(a_in, T.FAILURE, run_time=0.7, reverse=True), FadeIn(out), run_time=0.7)

        store = Cache("Session store").move_to(RIGHT * 4.6)
        la, lb_ = connect(a, store), connect(b, store)
        with self.voiceover("t3"):
            self.play(FadeOut(who), FadeOut(out), b.set_status(T.SUCCESS), run_time=0.5)
            self.until(0.3)  # "a shared store, like Redis"
            self.play(FadeIn(store), GrowArrow(la), GrowArrow(lb_), run_time=0.7)
            self.play(sess.animate.next_to(store.body, UP, buff=0.25), run_time=0.8)
            self.until(0.6)  # "any server can handle any user"
            self.play(send(to_b, T.NORMAL, run_time=0.7))
            self.play(send(lb_, T.NORMAL, run_time=0.6), store.flash(True))
            self.play(send(to_b, T.SUCCESS, run_time=0.6, reverse=True),
                      FadeIn(moral("Keep servers stateless"), shift=UP * 0.2))

        self.clear()


# ---------- 7. Replicas ----------

class Replicas(Scene_):
    def construct(self):
        users = counter("50K")
        servers = server_column(3, -4.3)
        s_name = label("App servers", size=22).next_to(servers, DOWN, buff=0.25)
        dx = 1.3
        primary = Database(None).scale(0.75).move_to(RIGHT * dx)
        p_name = label("Database", size=22).next_to(primary, RIGHT, buff=0.25)
        ins = VGroup(*[connect(s, primary, end_shift=UP * 0.15 * (1 - i)) for i, s in enumerate(servers)])

        with self.voiceover("r1"):
            self.play(FadeIn(users), FadeIn(servers), FadeIn(s_name), FadeIn(primary), FadeIn(p_name),
                      *[GrowArrow(a) for a in ins], run_time=0.8)
            self.play(LaggedStart(*[send(ins[i % 3], T.NORMAL, run_time=0.8) for i in range(12)], lag_ratio=0.12),
                      run_time=2.6)
            self.until(0.6)  # "that single machine"
            self.play(tint(primary, T.FAILURE), Indicate(primary.body, color=T.FAILURE), run_time=0.8)

        reps = VGroup(*[Database(None).scale(0.75).move_to(RIGHT * dx + UP * y) for y in (2.3, -2.3)])
        r_names = VGroup(*[label("Replica (reads)", size=22).next_to(r, RIGHT, buff=0.25) for r in reps])
        p_new = label("Primary (writes)", size=22, color=T.PROGRESS).next_to(primary, RIGHT, buff=0.25)
        copies = VGroup(*[connect(primary, r, color=T.PROGRESS) for r in reps])
        fan = VGroup(connect(servers, reps[0]), connect(servers, primary), connect(servers, reps[1]))
        ratio = chip("~90% reads", T.SUCCESS, size=24).move_to(LEFT * 4.3 + DOWN * 3.3)
        with self.voiceover("r2"):
            self.until(0.1)  # "read far more than they write"
            self.play(FadeIn(ratio, shift=UP * 0.2), run_time=0.5)
            self.until(0.45)  # "one primary database for writes"
            self.play(tint(primary, T.NORMAL), Transform(p_name, p_new), FadeOut(ins), FadeIn(fan[1]), run_time=0.7)
            self.until(0.7)  # "copy its data to read replicas"
            self.play(*[FadeIn(r, shift=(r.get_center() - primary.get_center()) * 0.3) for r in reps],
                      *[GrowArrow(c) for c in copies], FadeIn(r_names), run_time=0.9)
            self.play(GrowArrow(fan[0]), GrowArrow(fan[2]), run_time=0.5)

        lag = chip("slight lag", T.PROGRESS, size=20).next_to(r_names[1], DOWN, buff=0.15).align_to(r_names[1], LEFT)
        with self.voiceover("r3"):
            self.play(send(fan[1], T.PROGRESS, run_time=0.8), send(fan[1], T.PROGRESS, run_time=0.8))
            self.until(0.18)  # "reads spread across the replicas"
            self.play(LaggedStart(*[send(fan[(0, 2)[i % 2]], T.SUCCESS, run_time=0.8) for i in range(6)],
                                  lag_ratio=0.25), run_time=2.2)
            self.until(0.5)  # "copies arrive a moment late"
            self.play(send(fan[1], T.PROGRESS, run_time=0.8))
            self.wait(0.3)
            self.play(*[send(c, T.PROGRESS, run_time=1.4) for c in copies], FadeIn(lag), run_time=1.4)
            self.until(0.85)
            self.play(Indicate(lag, color=T.PROGRESS), run_time=0.6)

        self.clear()


# ---------- 8. CacheCDN ----------

class CacheCDN(Scene_):
    def construct(self):
        users = counter("100K")
        y = -0.6
        client = Client("Users").move_to(LEFT * 5.5 + UP * y)
        server = Server(None).scale(0.8).move_to(LEFT * 2.0 + UP * y)
        server.add(label("Servers").next_to(server.body, DOWN, buff=0.2))
        cache = Cache("Cache").move_to(RIGHT * 1.2 + UP * y)
        db = Database(None).scale(0.8).move_to(RIGHT * 4.6 + UP * y)
        db.add(label("Database").next_to(db.body, DOWN, buff=0.2))
        a1 = connect(client, server)
        direct = connect(server, db)
        a2, a3 = connect(server, cache), connect(cache, db)

        with self.voiceover("c1"):
            self.play(FadeIn(users), FadeIn(client), FadeIn(server), FadeIn(db), GrowArrow(a1), GrowArrow(direct),
                      run_time=0.8)
            self.play(LaggedStart(*[Succession(send(a1, T.NORMAL, run_time=0.6), send(direct, T.NORMAL, run_time=0.8))
                                    for _ in range(3)], lag_ratio=0.3), run_time=2.6)
            self.until(0.45)  # "a cache keeps popular results in memory"
            self.play(FadeOut(direct), FadeIn(cache, shift=DOWN * 0.3), GrowArrow(a2), GrowArrow(a3), run_time=0.8)

        fast = chip("~1 ms", T.SUCCESS, size=22).next_to(cache, UP, buff=0.3)
        with self.voiceover("c2"):
            for i in range(2):
                self.play(send(a1, T.NORMAL, run_time=0.6))
                self.play(send(a2, T.NORMAL, run_time=0.6))
                self.play(cache.flash(True), run_time=0.5)
                self.play(send(a2, T.SUCCESS, run_time=0.5, reverse=True))
                if i == 0:
                    self.play(FadeIn(fast), run_time=0.4)
            self.until(0.7)  # "the database never even sees the request"
            self.play(Indicate(db.body, color=T.MUTED, scale_factor=1.05), run_time=0.8)

        cdn = CDN(None).move_to(LEFT * 5.5 + UP * 2.3)
        edges = VGroup(*[CDN(None, radius=0.32).move_to([x, 2.5, 0]) for x in (-3.7, -2.1)])
        links = VGroup(*[DashedLine(a.get_right(), b.get_left(), color=T.MUTED, stroke_width=2, buff=0.1)
                         for a, b in ((cdn, edges[0]), (edges[0], edges[1]))])
        cdn_name = label("CDN", size=24).next_to(edges, RIGHT, buff=0.3)
        up = connect(client, cdn)
        with self.voiceover("c3"):
            self.until(0.35)  # "a CDN"
            self.play(FadeIn(cdn, shift=DOWN * 0.2), FadeIn(cdn_name), run_time=0.7)
            self.until(0.62)  # "servers around the world"
            self.play(LaggedStart(*[FadeIn(e, scale=0.5) for e in edges], lag_ratio=0.4), Create(links), run_time=1.2)
            self.until(0.85)  # "near your users"
            self.play(GrowArrow(up), run_time=0.6)

        static = chip("images, video, JS", T.PROGRESS, size=20).next_to(up, RIGHT, buff=0.25)
        with self.voiceover("c4"):
            self.play(FadeIn(static), run_time=0.4)
            self.play(LaggedStart(*[Succession(send(up, T.PROGRESS, run_time=0.6),
                                               send(up, T.SUCCESS, run_time=0.6, reverse=True)) for _ in range(4)],
                                  lag_ratio=0.3), run_time=3.0)
            self.play(FadeIn(moral("Don't redo work"), shift=UP * 0.2), run_time=0.5)

        self.clear()


# ---------- 9. Queue ----------

class Queue(Scene_):
    def construct(self):
        users = counter("100K")
        client = Client("User").move_to(LEFT * 5.6)
        server = Server("Server").scale(0.8).move_to(LEFT * 2.6)
        a1 = connect(client, server)
        self.add(users, client, server, a1)

        jobs = VGroup(*[chip(t, T.PROGRESS, size=20) for t in ("Resize photo", "Send email", "Process video")])
        jobs.arrange(DOWN, buff=0.15).next_to(server, UP, buff=0.3)
        wait = label("waiting...", size=24, color=T.FAILURE).next_to(client, DOWN, buff=0.3)
        with self.voiceover("q1"):
            self.play(send(a1, T.NORMAL, run_time=0.9))
            for j, at in zip(reversed(jobs), (0.15, 0.25, 0.35)):
                self.until(at)
                self.play(FadeIn(j, shift=DOWN * 0.2), run_time=0.4)
            self.until(0.5)  # "doing it while the user waits"
            self.play(server.set_status(T.PROGRESS), FadeIn(wait), run_time=0.6)
            self.play(Indicate(wait, color=T.FAILURE), run_time=1.0)

        queue = QBox(5, "Queue").move_to(RIGHT * 1.2)
        workers = server_column(3, 5.0, buff=0.4)
        w_name = label("Workers", size=22).next_to(workers, DOWN, buff=0.25)
        a2 = connect(server, queue)
        outs = VGroup(*[connect(queue, w) for w in workers])
        with self.voiceover("q2"):
            self.play(FadeIn(queue), GrowArrow(a2), run_time=0.6)
            self.play(LaggedStart(*[AnimationGroup(j.animate.move_to(queue.cells[k]).scale(0.3).set_opacity(0),
                                                   queue.push(T.PROGRESS))
                                    for k, j in enumerate(jobs)], lag_ratio=0.3), run_time=1.4)
            self.play(server.set_status(T.SUCCESS), send(a1, T.SUCCESS, run_time=0.8, reverse=True), FadeOut(wait))
            self.until(0.55)  # "separate workers pick up jobs"
            self.play(FadeIn(workers[:2]), FadeIn(w_name), GrowArrow(outs[0]), GrowArrow(outs[1]), run_time=0.7)
            for k in range(3):
                self.play(queue.pop(), send(outs[k % 2], T.PROGRESS, run_time=0.7), run_time=0.7)

        with self.voiceover("q3"):
            self.play(LaggedStart(*[send(a1, T.NORMAL, run_time=0.5) for _ in range(5)], lag_ratio=0.15),
                      Succession(*[queue.push(T.PROGRESS) for _ in range(5)], run_time=1.6), run_time=1.6)
            self.play(Indicate(server.body, color=T.SUCCESS, scale_factor=1.05), run_time=0.6)
            self.until(0.6)  # "add workers when it backs up"
            self.play(FadeIn(workers[2], shift=LEFT * 0.3), GrowArrow(outs[2]), run_time=0.5)
            self.play(LaggedStart(*[AnimationGroup(queue.pop(), send(outs[k % 3], T.PROGRESS, run_time=0.6))
                                    for k in range(5)], lag_ratio=0.3), run_time=2.0)
            self.play(FadeIn(moral("Do slow work later"), shift=UP * 0.2), run_time=0.5)

        self.clear()


# ---------- 10. Sharding ----------

class Sharding(Scene_):
    def construct(self):
        users = counter("1M")
        servers = server_column(3, -4.3)
        s_name = label("App servers", size=22).next_to(servers, DOWN, buff=0.25)
        dx = 1.3
        primary = Database(None).scale(0.75).move_to(RIGHT * dx)
        p_name = label("Primary", size=22).next_to(primary, RIGHT, buff=0.25)
        ins = VGroup(*[connect(s, primary, end_shift=UP * 0.15 * (1 - i)) for i, s in enumerate(servers)])
        self.add(users, servers, s_name, primary, p_name, ins)

        too_many = label("Too many writes", size=24, color=T.FAILURE).next_to(primary, DOWN, buff=0.4)
        with self.voiceover("h1"):
            self.play(LaggedStart(*[send(ins[i % 3], T.PROGRESS, run_time=0.7) for i in range(16)], lag_ratio=0.12),
                      run_time=3.0)
            self.until(0.45)  # "can't keep up"
            self.play(tint(primary, T.FAILURE), FadeIn(too_many), run_time=0.6)
            self.play(Indicate(primary.body, color=T.FAILURE), run_time=0.8)

        shards = VGroup(*[Database(None).scale(0.7).move_to(RIGHT * dx + UP * y) for y in (2.2, 0, -2.2)])
        names = VGroup(*[label(t, size=24).next_to(s, RIGHT, buff=0.3) for t, s in zip(("A–H", "I–P", "Q–Z"), shards)])
        fan = VGroup(*[connect(servers, s) for s in shards])
        with self.voiceover("h2"):
            self.until(0.15)  # "split the data itself"
            self.play(FadeOut(too_many), FadeOut(ins), FadeOut(p_name),
                      ReplacementTransform(VGroup(primary), VGroup(shards[1])),
                      FadeIn(shards[0], shift=UP * 0.6), FadeIn(shards[2], shift=DOWN * 0.6), run_time=0.9)
            self.play(*[GrowArrow(a) for a in fan], run_time=0.5)
            for i, (who, at) in enumerate(zip(("Alice", "Maya", "Zoe"), (0.3, 0.45, 0.6))):
                self.until(at)
                tag = chip(who, T.NORMAL, size=18).move_to(fan[i].point_from_proportion(0.2))
                self.play(FadeIn(names[i]), FadeIn(tag), run_time=0.3)
                self.play(tag.animate.move_to(fan[i].get_end()), run_time=0.7)
                self.play(FadeOut(tag), Indicate(shards[i].body, color=T.SUCCESS, scale_factor=1.05), run_time=0.4)
            self.until(0.85)  # "each piece is called a shard"
            word = label("3 shards", size=24, color=T.PROGRESS).next_to(shards, LEFT, buff=0.4).shift(UP * 0.5)
            self.play(FadeIn(word), *[Indicate(s.body, color=T.PROGRESS, scale_factor=1.05) for s in shards],
                      run_time=0.7)

        costs = VGroup(*[chip(t, T.FAILURE, size=22) for t in ("Cross-shard queries", "Rebalancing")])
        costs.arrange(RIGHT, buff=0.4).to_edge(DOWN, buff=0.4).shift(LEFT * 2.6)
        with self.voiceover("h3"):
            self.play(FadeOut(word), *[send(a, T.PROGRESS, run_time=0.9) for a in fan])
            self.play(*[tint(s, T.SUCCESS) for s in shards], run_time=0.5)
            self.until(0.3)  # "a query across all users touches every shard"
            self.play(*[send(a, T.NORMAL, run_time=0.9) for a in fan], *[tint(s, T.NORMAL) for s in shards])
            self.play(*[Indicate(s.body, color=T.FAILURE, scale_factor=1.05) for s in shards], FadeIn(costs[0]),
                      run_time=0.7)
            self.until(0.5)  # "moving data between shards is painful"
            mover = Dot(radius=0.12, color=T.FAILURE).move_to(shards[0])
            self.play(FadeIn(costs[1]), FadeIn(mover), run_time=0.4)
            self.play(mover.animate.move_to(shards[1]), run_time=0.9)
            self.play(FadeOut(mover), run_time=0.2)
            self.until(0.8)  # "shard only when you're forced to"
            self.play(FadeIn(label("Shard only when forced", size=30, color=T.PROGRESS)
                             .to_edge(UP, buff=0.5).shift(LEFT * 2.5), shift=DOWN * 0.2), run_time=0.6)

        self.clear()


# ---------- 11. Tradeoffs ----------

def mini_map():
    """The final architecture as small boxes. Returns (group, dict of steps, arrows)."""
    def box(t):
        return Step(t, width=1.75, height=0.65, size=20)
    s = {
        "users": box("Users").move_to([-5.8, 0.8, 0]),
        "cdn": box("CDN").move_to([-5.8, 2.4, 0]),
        "lb": box("Load balancer").move_to([-3.3, 0.8, 0]),
        "servers": box("Servers").move_to([-0.8, 0.8, 0]),
        "sessions": box("Session store").move_to([-0.8, 2.4, 0]),
        "cache": box("Cache").move_to([1.7, 0.8, 0]),
        "db": box("DB shards").move_to([4.2, 0.8, 0]),
        "replicas": box("Replicas").move_to([4.2, -0.8, 0]),
        "queue": box("Queue").move_to([-0.8, -0.8, 0]),
        "workers": box("Workers").move_to([1.7, -0.8, 0]),
    }
    links = [("users", "cdn"), ("users", "lb"), ("lb", "servers"), ("servers", "sessions"), ("servers", "cache"),
             ("cache", "db"), ("db", "replicas"), ("servers", "queue"), ("queue", "workers")]
    arrows = VGroup(*[connect(s[a], s[b], buff=0.08) for a, b in links])
    return VGroup(*s.values()), s, arrows


class Tradeoffs(Scene_):
    def construct(self):
        users = counter("1M")
        boxes, s, arrows = mini_map()
        with self.voiceover("x1"):
            self.play(FadeIn(users), LaggedStart(*[FadeIn(b, scale=0.8) for b in boxes], lag_ratio=0.12),
                      LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.1), run_time=2.4)
            self.until(0.6)  # "every box we added has a price"
            self.play(*[b.set_state(T.PROGRESS) for b in boxes], run_time=0.6)
            self.play(*[b.set_state(T.NORMAL) for b in boxes], run_time=0.5)

        costs = VGroup(*[chip(t, T.FAILURE, size=24) for t in
                         ("More moving parts", "Stale data", "Harder debugging", "Bigger bill")])
        costs.arrange_in_grid(2, 2, buff=(0.6, 0.35)).move_to(DOWN * 2.6)
        with self.voiceover("x2"):
            self.play(FadeIn(costs[0], shift=UP * 0.2), Indicate(boxes, color=T.FAILURE, scale_factor=1.02),
                      run_time=0.8)
            self.until(0.25)  # "caches and replicas that can serve stale data"
            self.play(FadeIn(costs[1], shift=UP * 0.2), s["cache"].set_state(T.PROGRESS),
                      s["replicas"].set_state(T.PROGRESS), run_time=0.6)
            self.until(0.55)  # "bugs that hide across ten machines"
            self.play(FadeIn(costs[2], shift=UP * 0.2), Wiggle(boxes, scale_value=1.03), run_time=1.0)
            self.until(0.8)  # "a bigger bill"
            self.play(FadeIn(costs[3], shift=UP * 0.2), run_time=0.5)

        self.clear()


# ---------- 12. WhenNotRecap ----------

class WhenNotRecap(Scene_):
    def construct(self):
        users = counter("100")
        head = heading("When NOT to scale")
        server = Server("One good server").move_to(UP * 0.9)
        ok = chip("Handles a lot", T.SUCCESS, size=24).next_to(server.body, RIGHT, buff=0.5)
        with self.voiceover("w1"):
            self.play(FadeIn(head), FadeIn(users), run_time=0.6)
            self.until(0.3)  # "when you have a hundred users"
            self.play(FadeIn(server, shift=UP * 0.2), run_time=0.6)
            self.until(0.6)  # "a single good server handles far more"
            self.play(FadeIn(ok, shift=LEFT * 0.2), Indicate(server.body, color=T.SUCCESS, scale_factor=1.05),
                      run_time=0.8)

        steps = VGroup(*[Step(t, width=2.6, height=0.8, size=24) for t in ("Measure", "Find the red", "Fix only that")])
        steps.arrange(RIGHT, buff=0.9).move_to(DOWN * 2.2)
        arrows = VGroup(*[connect(a, b) for a, b in zip(steps, steps[1:])])
        with self.voiceover("w2"):
            self.play(FadeIn(steps[0]), run_time=0.4)
            self.play(steps[0].set_state(T.PROGRESS), run_time=0.4)
            self.until(0.15)  # "find the part that's actually red"
            self.play(GrowArrow(arrows[0]), FadeIn(steps[1]), run_time=0.5)
            self.play(steps[1].set_state(T.FAILURE), run_time=0.4)
            self.until(0.35)  # "fix only that"
            self.play(GrowArrow(arrows[1]), FadeIn(steps[2]), run_time=0.5)
            self.play(steps[2].set_state(T.SUCCESS), run_time=0.4)

        stages = [("Split out the database", "100"), ("Load balancer", "10K"), ("Stateless servers", "10K"),
                  ("Read replicas", "50K"), ("Cache + CDN", "100K"), ("Queue + workers", "100K"), ("Sharding", "1M")]
        ladder = VGroup(*[Step(t, width=4.8, height=0.58, size=24) for t, _ in stages])
        ladder.arrange(DOWN, buff=0.14).move_to(DOWN * 0.45)
        nums = VGroup(*[label(str(i + 1), size=22, color=T.MUTED).next_to(st, LEFT, buff=0.3)
                        for i, st in enumerate(ladder)])
        recap = heading("Recap")
        with self.voiceover("w3"):
            self.play(FadeOut(server), FadeOut(ok), FadeOut(steps), FadeOut(arrows), run_time=0.4)
            self.play(Transform(head, recap), FadeIn(ladder), FadeIn(nums), run_time=0.5)
            for st, (_, n), at in zip(ladder, stages, (0.07, 0.2, 0.33, 0.45, 0.56, 0.7, 0.83)):
                self.until(at)
                self.play(st.set_state(T.SUCCESS), users.to(n, run_time=0.4), run_time=0.4)

        with self.voiceover("w4"):
            self.play(FadeOut(ladder), FadeOut(nums), FadeOut(head), run_time=0.5)
            big = label("From 1 to 1,000,000", size=52).move_to(UP * 0.4)
            self.play(Write(big), users.to("1M"), run_time=1.0)
            self.play(FadeIn(label("one bottleneck at a time", size=32, color=T.PROGRESS).next_to(big, DOWN, buff=0.5),
                             shift=UP * 0.2), run_time=0.6)

        self.wait(1.0)
        self.clear(run_time=0.8)
