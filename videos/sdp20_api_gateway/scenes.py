"""System Design Playlist #20: API gateway and reverse proxy (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Step, send, label, heading
from common.reel import Reel, person, varrow, big_text, tag

T.apply(vertical=True)


def svc_grid(n=12, cols=4):
    g = VGroup(*[Step(f"svc {i + 1}", width=1.4, height=0.55, size=20) for i in range(n)])
    return g.arrange_in_grid(cols=cols, buff=(0.25, 0.25))


class Hook(Reel):
    def construct(self):
        phone = Client("Your phone").scale(0.9).move_to(UP * 4.1)
        phone.label_side(RIGHT)
        grid = svc_grid().move_to(UP * 1.5)
        lines = VGroup(*[Line(phone.body.get_bottom(), s.get_top(), color=T.MUTED, stroke_width=1.5) for s in grid])
        with self.voiceover("h1"):
            self.play(FadeIn(phone), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(s) for s in grid], lag_ratio=0.05), run_time=1.0)
            self.until(0.3)
            self.play(Create(lines), run_time=1.0)
            self.until(0.6)  # "check logins on its own"
            locks = VGroup(*[label("login?", size=16, color=T.FAILURE).next_to(s, DOWN, buff=0.03) for s in grid])
            self.play(FadeIn(locks), run_time=0.6)
            mess = big_text("Messy!", T.FAILURE, 40).move_to(DOWN * 0.9)
            self.play(FadeIn(mess), run_time=0.4)
        self.clear()


class Hotel(Reel):
    def construct(self):
        h = heading("Think: hotel reception")
        guest = person("Guest", T.NORMAL).move_to(UP * 3.9 + LEFT * 2.2)
        desk = Step("Reception", width=2.6, height=0.8, size=28, color=T.PROGRESS).move_to(UP * 2.3)
        depts = VGroup(*[Step(n, width=2.0, height=0.7, size=24) for n in ("Kitchen", "Laundry", "Spa")])
        depts.arrange(RIGHT, buff=0.3).move_to(UP * 0.3)
        g_d = Arrow(guest.body.get_right(), desk.get_top() + LEFT * 0.4, buff=0.1, color=T.MUTED, stroke_width=T.STROKE)
        d_x = VGroup(*[varrow(desk, d, start=desk.get_bottom(), end=d.get_top()) for d in depts])
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(guest), FadeIn(depts), run_time=0.7)
            self.until(0.3)  # "they go to reception"
            self.play(FadeIn(desk), GrowArrow(g_d), run_time=0.6)
            self.play(send(g_d, T.NORMAL, run_time=0.6))
            self.until(0.55)  # "checks who they are"
            ok = label("ID checked", size=22, color=T.SUCCESS).next_to(desk, RIGHT, buff=0.15)
            self.play(FadeIn(ok), desk.set_state(T.SUCCESS), run_time=0.5)
            self.play(*[GrowArrow(a) for a in d_x], run_time=0.4)
            for a in d_x:
                self.play(send(a, T.SUCCESS, run_time=0.5), run_time=0.5)
        self.clear()


class Proxy(Reel):
    def construct(self):
        users = VGroup(*[Client(None) for _ in range(3)]).scale(0.7).arrange(RIGHT, buff=0.6).move_to(UP * 4.1)
        proxy = Step("Reverse proxy", width=3.2, height=0.85, size=28, color=T.PROGRESS).move_to(UP * 2.4)
        servers = VGroup(*[Server(None) for _ in range(3)]).scale(0.8).arrange(RIGHT, buff=0.6).move_to(UP * 0.4)
        ins = VGroup(*[varrow(u, proxy, start=u.body.get_bottom(), end=proxy.get_top()) for u in users])
        outs = VGroup(*[varrow(proxy, s, start=proxy.get_bottom(), end=s.body.get_top()) for s in servers])
        with self.voiceover("r1"):
            self.play(FadeIn(users), FadeIn(servers), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(proxy), *[GrowArrow(a) for a in ins], *[GrowArrow(a) for a in outs], run_time=0.8)
            for i in range(3):
                self.play(send(ins[i], T.NORMAL, run_time=0.45), run_time=0.45)
                self.play(send(outs[i], T.NORMAL, run_time=0.45), run_time=0.45)

        curtain = Rectangle(width=6.0, height=1.9, stroke_width=0, fill_color=T.BG, fill_opacity=0.75).move_to(servers)
        hidden = label("hidden from clients", size=24, color=T.MUTED).move_to(servers)
        jobs = VGroup(*[tag(t, T.PROGRESS, 24) for t in ("HTTPS", "Compression", "Caching")]).arrange(RIGHT, buff=0.2)
        jobs.move_to(DOWN * 1.0)
        nginx = label("e.g. Nginx", size=24, color=T.MUTED).next_to(jobs, DOWN, buff=0.15)
        with self.voiceover("r2"):
            self.play(FadeIn(curtain), FadeIn(hidden), run_time=0.6)
            self.until(0.35)
            self.play(LaggedStart(*[FadeIn(j, shift=UP * 0.2) for j in jobs], lag_ratio=0.3), run_time=1.0)
            self.until(0.75)
            self.play(FadeIn(nginx), run_time=0.4)
        self.clear()


class Gateway(Reel):
    def construct(self):
        user = Client("App").scale(0.8).move_to(UP * 4.2)
        user.label_side(RIGHT)
        gw = Step("API gateway", width=3.2, height=0.85, size=28, color=T.SUCCESS).move_to(UP * 2.6)
        svcs = VGroup(*[Step(n, width=2.0, height=0.7, size=24) for n in ("Orders", "Payments", "Users")])
        svcs.arrange(RIGHT, buff=0.3).move_to(UP * 0.5)
        u_g = varrow(user, gw)
        outs = VGroup(*[varrow(gw, s, start=gw.get_bottom(), end=s.get_top()) for s in svcs])
        with self.voiceover("g1"):
            self.play(FadeIn(user), FadeIn(gw), FadeIn(svcs), GrowArrow(u_g), *[GrowArrow(o) for o in outs],
                      run_time=0.8)
            self.until(0.45)  # "slash orders"
            p1 = tag("/orders", T.NORMAL, 24).next_to(u_g, LEFT, buff=0.15)
            self.play(FadeIn(p1), send(u_g, T.NORMAL, run_time=0.6))
            self.play(send(outs[0], T.NORMAL, run_time=0.6), Indicate(svcs[0]))
            p2 = tag("/payments", T.PROGRESS, 24).move_to(p1)
            self.play(ReplacementTransform(p1, p2), send(u_g, T.PROGRESS, run_time=0.6))
            self.play(send(outs[1], T.PROGRESS, run_time=0.6), Indicate(svcs[1], color=T.PROGRESS))

        jobs = VGroup(*[tag(t, T.SUCCESS, 24) for t in ("Auth tokens", "Rate limits", "Logging")]).arrange(RIGHT, buff=0.2)
        jobs.move_to(DOWN * 0.9)
        once = label("done once, for everyone", size=24, color=T.MUTED).next_to(jobs, DOWN, buff=0.15)
        with self.voiceover("g2"):
            self.play(LaggedStart(*[FadeIn(j, shift=UP * 0.2) for j in jobs], lag_ratio=0.3), run_time=1.2)
            self.play(FadeIn(once), run_time=0.4)
        self.clear()


class Compare(Reel):
    def construct(self):
        rows = VGroup(
            VGroup(tag("Load balancer", T.NORMAL, 30), label("spreads traffic over copies", size=26)),
            VGroup(tag("Reverse proxy", T.PROGRESS, 30), label("one front door, hides servers", size=26)),
            VGroup(tag("API gateway", T.SUCCESS, 30), label("+ routing, auth, limits", size=26)),
        )
        for r in rows:
            r.arrange(DOWN, buff=0.15)
        rows.arrange(DOWN, buff=0.5).move_to(UP * 2.2)
        with self.voiceover("c1"):
            for i, frac in enumerate((0.1, 0.4, 0.68)):
                self.until(frac)
                self.play(FadeIn(rows[i], shift=UP * 0.2), run_time=0.5)
        self.clear()


class Catch(Reel):
    def construct(self):
        gws = VGroup(*[Step("Gateway", width=2.0, height=0.75, size=24, color=T.SUCCESS) for _ in range(3)])
        gws.arrange(RIGHT, buff=0.3).move_to(UP * 2.4)
        all_ = tag("Every request passes here", T.PROGRESS, 26).move_to(UP * 3.9)
        with self.voiceover("f1"):
            self.play(FadeIn(all_), FadeIn(gws[0]), run_time=0.6)
            self.until(0.4)
            fast = tag("Must be fast · never down", T.FAILURE, 26).move_to(UP * 1.0)
            self.play(FadeIn(fast), run_time=0.5)
            self.until(0.7)  # "several copies"
            self.play(FadeIn(gws[1], shift=LEFT * 0.2), FadeIn(gws[2], shift=LEFT * 0.2), run_time=0.6)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Reverse proxy: the front door", T.PROGRESS), ("API gateway: smart front door", T.SUCCESS)],
                   "Part 4: single points of failure", 21)
