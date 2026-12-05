"""System Design Playlist #06: Load balancers (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, LoadBalancer, UserCounter, send, label, heading
from common.reel import Reel, person, crowd, fan, varrow, big_text, tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        clock = tag("12:00 AM  ·  SALE LIVE", T.PROGRESS, 30).move_to(UP * 4.3)
        mob = crowd(80, 16, T.NORMAL, r=0.06, buff=0.1).move_to(UP * 3.0)
        server = Server("One server").scale(1.2).move_to(UP * 0.6)
        server.label_side(RIGHT)
        a = varrow(mob, server, start=mob.get_bottom(), end=server.body.get_top())
        with self.voiceover("h1"):
            self.play(FadeIn(clock), FadeIn(server), run_time=0.6)
            self.until(0.25)
            self.play(FadeIn(mob, lag_ratio=0.01), GrowArrow(a), run_time=1.0)
            self.play(LaggedStart(*[send(a, T.FAILURE, run_time=0.5) for _ in range(12)], lag_ratio=0.1),
                      server.set_status(T.PROGRESS), run_time=1.8)
            self.until(0.85)
            self.play(server.set_status(T.FAILURE), Wiggle(server), run_time=0.7)

        many = VGroup(*[Server(None) for _ in range(10)]).scale(0.45).arrange_in_grid(rows=2, cols=5, buff=0.25)
        many.move_to(UP * 0.4)
        q = big_text("Which one do I go to?", T.PROGRESS, 36).move_to(DOWN * 1.3)
        with self.voiceover("h2"):
            self.play(FadeOut(a), ReplacementTransform(server, many), run_time=0.8)
            self.until(0.4)
            self.play(Write(q), run_time=0.8)
        self.clear()


class Toll(Reel):
    def construct(self):
        h = heading("Think: a toll plaza")
        booths = VGroup(*[RoundedRectangle(width=1.0, height=0.8, corner_radius=0.1, stroke_color=T.NORMAL,
                                           stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1) for _ in range(3)])
        booths.arrange(RIGHT, buff=0.9).move_to(UP * 0.3)
        names = VGroup(*[label(f"Booth {i + 1}", size=22, color=T.MUTED).next_to(b, DOWN, buff=0.12)
                         for i, b in enumerate(booths)])
        guard = person("Guard", T.PROGRESS).scale(0.8).move_to(UP * 2.4)
        guard[1].next_to(guard.body, RIGHT, buff=0.2)
        start = UP * 4.1
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(booths), FadeIn(names), FadeIn(guard), run_time=0.8)
            self.until(0.15)
            for i in range(6):
                c = RoundedRectangle(width=0.3, height=0.45, corner_radius=0.07, stroke_width=0,
                                     fill_color=T.SUCCESS, fill_opacity=1).move_to(start)
                target = booths[i % 3].get_top() + UP * 0.35
                self.play(FadeIn(c, run_time=0.1))
                self.play(c.animate.move_to(guard.body.get_center() + UP * 0.6), run_time=0.25)
                self.play(c.animate.move_to(target), run_time=0.35)
                self.play(FadeOut(c), Indicate(booths[i % 3], color=T.SUCCESS, scale_factor=1.05), run_time=0.3)
        self.clear()


class Real(Reel):
    def construct(self):
        f = fan(server_names=["S1", "S2", "S3"])
        with self.voiceover("r1"):
            self.play(FadeIn(f.users), run_time=0.5)
            self.play(FadeIn(f.mid), *[GrowArrow(a) for a in f.ins], run_time=0.7)
            self.play(FadeIn(f.servers), *[GrowArrow(a) for a in f.outs], run_time=0.7)
            for i in range(3):
                self.play(send(f.ins[i], T.NORMAL, run_time=0.6), run_time=0.6)
                self.play(send(f.outs[i], T.NORMAL, run_time=0.6), run_time=0.6)

        addr = tag("One address: api.flipkart.com", T.PROGRESS, 24).move_to(DOWN * 1.2)
        with self.voiceover("r2"):
            self.play(FadeIn(addr, shift=UP * 0.2), run_time=0.5)
            self.until(0.45)  # "added or removed"
            s4 = Server(None).scale(0.85)
            s4.name_label = label("S4", size=24).next_to(s4.body, DOWN, buff=0.12)
            s4.add(s4.name_label)
            new_row = VGroup(*[s.copy() for s in f.servers], s4).arrange(RIGHT, buff=0.45).move_to(f.servers)
            new_outs = VGroup(*[varrow(f.mid.body, s, start=f.mid.body.get_bottom(), end=s.body.get_top())
                                for s in new_row])
            self.play(ReplacementTransform(f.servers, new_row), ReplacementTransform(f.outs, new_outs), run_time=0.8)
            self.play(Indicate(s4, color=T.SUCCESS), run_time=0.6)
        self.clear()


class Algorithms(Reel):
    def construct(self):
        f = fan(n_users=1, server_names=["S1", "S2", "S3"], y_users=4.0, y_mid=2.6, y_srv=0.7)
        h = tag("Round robin", T.NORMAL, 30).move_to(DOWN * 1.45)
        self.add(f)
        with self.voiceover("g1"):
            self.play(FadeIn(h), run_time=0.4)
            self.until(0.45)
            for i in range(6):
                self.play(send(f.ins[0], T.NORMAL, run_time=0.35, number=i % 3 + 1),
                          run_time=0.35)
                self.play(send(f.outs[i % 3], T.NORMAL, run_time=0.45, number=i % 3 + 1), run_time=0.45)

        loads = [5, 1, 8]
        counts = VGroup(*[tag(str(n), T.FAILURE if n > 4 else T.SUCCESS, 26).next_to(s, DOWN, buff=0.12)
                          for n, s in zip(loads, f.servers)])
        counts.add(label("active", size=22, color=T.MUTED).next_to(counts[-1], RIGHT, buff=0.2))
        h2 = tag("Least connections", T.SUCCESS, 30).move_to(DOWN * 1.45)
        with self.voiceover("g2"):
            self.play(ReplacementTransform(h, h2), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(c) for c in counts], lag_ratio=0.2), run_time=0.8)
            self.until(0.7)  # "least busy"
            self.play(send(f.ins[0], T.SUCCESS, run_time=0.5))
            self.play(send(f.outs[1], T.SUCCESS, run_time=0.6), Indicate(counts[1], color=T.SUCCESS))

        h3 = tag("IP hash: same user → same server", T.PROGRESS, 26).move_to(DOWN * 1.45)
        with self.voiceover("g3"):
            self.play(FadeOut(counts), ReplacementTransform(h2, h3), f.users[0].body[0].animate.set_stroke(T.PROGRESS),
                      run_time=0.6)
            for _ in range(3):
                self.play(send(f.ins[0], T.PROGRESS, run_time=0.4), run_time=0.4)
                self.play(send(f.outs[2], T.PROGRESS, run_time=0.5), run_time=0.5)
            self.play(Indicate(f.servers[2], color=T.PROGRESS), run_time=0.6)
        self.clear()


class Health(Reel):
    def construct(self):
        f = fan(server_names=["S1", "S2", "S3"])
        h = heading("Health checks")
        h.move_to(DOWN * 1.2)
        self.add(f)
        with self.voiceover("c1"):
            self.play(FadeIn(h), run_time=0.4)
            for _ in range(2):
                self.play(*[send(a, T.SUCCESS, run_time=0.7, scale=0.6) for a in f.outs])
                self.play(*[send(a, T.SUCCESS, run_time=0.7, scale=0.6, reverse=True) for a in f.outs])

        with self.voiceover("c2"):
            self.play(f.servers[2].set_status(T.FAILURE), run_time=0.4)
            self.play(*[send(a, T.SUCCESS, run_time=0.7, scale=0.6) for a in f.outs])
            self.play(send(f.outs[0], T.SUCCESS, run_time=0.6, scale=0.6, reverse=True),
                      send(f.outs[1], T.SUCCESS, run_time=0.6, scale=0.6, reverse=True),
                      f.outs[2].animate.set_color(T.FAILURE).set_opacity(0.3))
            self.until(0.5)  # "taken out of rotation"
            out = label("out of rotation", size=24, color=T.FAILURE).next_to(f.servers[2], DOWN, buff=0.1)
            self.play(FadeIn(out), f.servers[2].animate.set_opacity(0.4), run_time=0.5)
            for i in range(4):
                self.play(send(f.ins[i % 3], T.NORMAL, run_time=0.4), run_time=0.4)
                self.play(send(f.outs[i % 2], T.NORMAL, run_time=0.4), run_time=0.4)
        self.clear()


class Backup(Reel):
    def construct(self):
        main = LoadBalancer("Main").scale(0.9).move_to(UP * 2.6 + LEFT * 1.3)
        main.label_side(DOWN, buff=0.12)
        backup = LoadBalancer("Backup").scale(0.9).move_to(UP * 2.6 + RIGHT * 1.3)
        backup.label_side(DOWN, buff=0.12)
        backup.body.set_opacity(0.45)
        users = VGroup(*[Client(None) for _ in range(3)]).scale(0.5).arrange(RIGHT, buff=0.5).move_to(UP * 4.3)
        servers = VGroup(*[Server(None) for _ in range(3)]).scale(0.6).arrange(RIGHT, buff=0.45).move_to(DOWN * 0.1)
        to_main = varrow(users, main, start=users.get_bottom(), end=main.body.get_top())
        main_out = varrow(main, servers, start=main.body.get_bottom() + DOWN * 0.4, end=servers.get_top())
        spof = tag("Single point of failure?", T.FAILURE, 26).move_to(DOWN * 1.4)
        with self.voiceover("f1"):
            self.play(FadeIn(users), FadeIn(main), FadeIn(servers), GrowArrow(to_main), GrowArrow(main_out),
                      run_time=0.8)
            self.play(send(to_main, T.NORMAL, run_time=0.7), Indicate(main.body, color=T.FAILURE))
            self.play(FadeIn(spof), run_time=0.4)
            self.until(0.38)  # "you run two"
            self.play(FadeIn(backup), run_time=0.5)
            self.until(0.6)  # "if the main one dies"
            self.play(main.body.animate.set_opacity(0.3), to_main.animate.set_opacity(0.2),
                      main_out.animate.set_opacity(0.2), run_time=0.5)
            to_b = varrow(users, backup, start=users.get_bottom(), end=backup.body.get_top())
            b_out = varrow(backup, servers, start=backup.body.get_bottom() + DOWN * 0.4, end=servers.get_top())
            ok = tag("Backup takes over", T.SUCCESS, 26).move_to(DOWN * 1.4)
            self.play(backup.body.animate.set_opacity(1), GrowArrow(to_b), GrowArrow(b_out),
                      ReplacementTransform(spof, ok), run_time=0.7)
            self.play(send(to_b, T.SUCCESS, run_time=0.6))
            self.play(send(b_out, T.SUCCESS, run_time=0.6))
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Spreads requests", T.NORMAL), ("Picks with an algorithm", T.PROGRESS),
                          ("Skips unhealthy servers", T.SUCCESS)],
                   "Caching: why the second load is faster", 7)
