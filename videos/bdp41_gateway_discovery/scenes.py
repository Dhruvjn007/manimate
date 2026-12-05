"""Backend Dev Playlist #41: API gateway and service discovery (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Step, Request, send, label, heading
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)
SVCS = ["orders", "menu", "users", "cart", "offers", "search"]


def down(a, b, color=T.MUTED, sw=T.STROKE):
    a_, b_ = getattr(a, "body", a), getattr(b, "body", b)
    return Arrow(a_.get_bottom(), b_.get_top(), buff=0.08, color=color, stroke_width=sw,
                 max_tip_length_to_length_ratio=0.25)


class Hook(Reel):
    def construct(self):
        app = Client("app").move_to(UP * 2.4 + LEFT * 2.6)
        svcs = VGroup(*[Step(n, width=1.9, height=0.5, size=22) for n in SVCS]).arrange(DOWN, buff=0.12)
        svcs.move_to(UP * 2.4 + RIGHT * 1.3)
        auths = VGroup(*[label("own auth", size=16, color=T.PROGRESS).next_to(s, RIGHT, buff=0.1) for s in svcs])
        lines = VGroup(*[Line(app.body.get_right(), s.get_left(), color=T.MUTED, stroke_width=2) for s in svcs])
        with self.voiceover("h1"):
            self.play(FadeIn(app), run_time=0.4)
            self.play(LaggedStart(*[AnimationGroup(Create(l), FadeIn(s)) for l, s in zip(lines, svcs)], lag_ratio=0.15),
                      run_time=1.4)
            self.until(0.6)
            self.play(FadeIn(auths), run_time=0.5)
        brk = tag("old apps break", T.FAILURE, 28).move_to(DOWN * 0.3)
        with self.voiceover("h2"):
            self.play(svcs[0].animate.shift(RIGHT * 0.3 + UP * 0.3).set_opacity(0.4), lines[0].animate.set_color(T.FAILURE),
                      FadeOut(auths[0]), run_time=0.6)
            self.until(0.4)
            self.play(FadeIn(brk, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Gateway(Reel):
    def construct(self):
        h = heading("API gateway: one front door")
        app = Client(None).scale(0.8).move_to(UP * 3.9 + LEFT * 1.6)
        url = mono_tag("api.app.in", T.NORMAL, 24).next_to(app, RIGHT, buff=0.3)
        gw = Step("gateway", width=2.6, height=0.8, size=28, color=T.PROGRESS).move_to(UP * 2.5)
        svcs = VGroup(*[Step(n, width=1.8, height=0.65, size=22, color=T.SUCCESS) for n in SVCS[:3]]).arrange(RIGHT, buff=0.3)
        svcs.move_to(UP * 0.7)
        a = down(app, gw)
        outs = VGroup(*[down(gw, s) for s in svcs])
        paths = VGroup(*[label(p, size=22, color=T.MUTED).next_to(sv, DOWN, buff=0.15)
                         for p, sv in zip(("/orders", "/menu", "/users"), svcs)])
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(app), FadeIn(url), run_time=0.6)
            self.until(0.4)
            self.play(GrowArrow(a), FadeIn(gw), run_time=0.5)
        with self.voiceover("g2"):
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(o), FadeIn(s)) for o, s in zip(outs, svcs)], lag_ratio=0.3),
                      FadeIn(paths), run_time=1.2)
            self.play(send(a, T.NORMAL, 0.5), run_time=0.5)
            self.play(send(outs[0], T.NORMAL, 0.5), run_time=0.5)
            self.play(send(a, T.NORMAL, 0.5), run_time=0.5)
            self.play(send(outs[1], T.NORMAL, 0.5), run_time=0.5)
        self.clear()


class Jobs(Reel):
    def construct(self):
        h = heading("Shared work, done once")
        gw = Step("gateway", width=3.0, height=0.9, size=30, color=T.PROGRESS).move_to(UP * 3.2)
        jobs = VGroup(*[tag(t, T.PROGRESS, 24) for t in ("auth", "rate limit", "TLS", "logging")]).arrange(RIGHT, buff=0.2)
        jobs.next_to(gw, DOWN, buff=0.35)
        simple = tag("services stay simple", T.SUCCESS, 26).move_to(UP * 1.2)
        with self.voiceover("j1"):
            self.play(Write(h), FadeIn(gw), run_time=0.5)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(j, shift=UP * 0.2) for j in jobs], lag_ratio=0.25), run_time=1.2)
            self.until(0.75)
            self.play(FadeIn(simple), run_time=0.4)
        merge = VGroup(mono_tag("menu", T.NORMAL, 22), label("+", size=26), mono_tag("offers", T.NORMAL, 22), label("->", size=26),
                       mono_tag("1 response", T.SUCCESS, 22)).arrange(RIGHT, buff=0.15).move_to(UP * 0.1)
        with self.voiceover("j2"):
            self.play(FadeIn(merge, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Discovery(Reel):
    def construct(self):
        h = heading("Where is 'orders' right now?")
        few = VGroup(*[VGroup(Server(None).scale(0.4), label(ip, size=18, color=T.MUTED)).arrange(DOWN, buff=0.06)
                       for ip in ("10.0.3.17", "10.0.3.21", "10.0.3.40")]).arrange(RIGHT, buff=0.4).move_to(UP * 3.3)
        many = VGroup(*[VGroup(Server(None).scale(0.35), label(f"10.0.4.{n}", size=16, color=T.SUCCESS)).arrange(DOWN, buff=0.05)
                        for n in (2, 5, 9, 11, 14, 20, 23, 31)]).arrange_in_grid(rows=2, cols=4, buff=(0.35, 0.25)).move_to(UP * 2.9)
        hard = mono_tag('ORDERS_URL = "10.0.3.17"', T.FAILURE, 22).move_to(UP * 0.8)
        stale = label("stale", size=24, color=T.FAILURE).next_to(hard, DOWN, buff=0.12)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(few), run_time=0.6)
            self.until(0.3)
            self.play(ReplacementTransform(few, many), run_time=0.9)
            self.until(0.65)
            self.play(FadeIn(hard), FadeIn(stale), run_time=0.5)
        self.clear()


class Registry(Reel):
    def construct(self):
        h = heading("Service discovery")
        reg = Step("registry", width=2.4, height=0.85, size=28, color=T.PROGRESS).move_to(UP * 2.3)
        inst = VGroup(*[Server(None).scale(0.4) for _ in range(3)]).arrange(DOWN, buff=0.25).move_to(UP * 2.3 + LEFT * 2.8)
        regs = VGroup(*[Arrow(i.body.get_right(), reg.get_left(), buff=0.1, color=T.MUTED, stroke_width=2,
                              max_tip_length_to_length_ratio=0.15) for i in inst])
        hb = label("register + heartbeat", size=22, color=T.MUTED).next_to(inst, DOWN, buff=0.2)
        hb.align_to([-3.5, 0, 0], LEFT)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(reg), FadeIn(inst), run_time=0.6)
            self.until(0.3)
            self.play(Create(regs), FadeIn(hb), run_time=0.6)
            self.play(*[send(r, T.SUCCESS, 0.6, scale=0.6) for r in regs], run_time=0.6)
            self.play(*[send(r, T.SUCCESS, 0.6, scale=0.6) for r in regs], run_time=0.6)
        caller = Step("cart svc", width=1.8, height=0.7, size=22).move_to(UP * 3.9 + RIGHT * 2.3)
        ask = Arrow(caller.get_bottom(), reg.get_right() + UP * 0.2, buff=0.08, color=T.NORMAL, stroke_width=T.STROKE)
        lst = mono_tag("orders: .2  .9  .14", T.SUCCESS, 22).move_to(UP * 0.8 + RIGHT * 1.2)
        lst2 = mono_tag("orders: .2  .14", T.SUCCESS, 22).move_to(lst)
        with self.voiceover("r2"):
            self.play(FadeIn(caller), GrowArrow(ask), run_time=0.5)
            self.play(FadeIn(lst, shift=DOWN * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(inst[1].set_status(T.FAILURE), regs[1].animate.set_opacity(0.15), run_time=0.6)
            self.play(Transform(lst, lst2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Careful")
        gw = Step("gateway", width=2.6, height=0.85, size=28, color=T.PROGRESS).move_to(UP * 3.3)
        x = Cross(gw, stroke_color=T.FAILURE, stroke_width=6).scale(0.8)
        all_down = tag("gateway down: everything down", T.FAILURE, 24).move_to(UP * 2.2)
        fixes = VGroup(tag("run several copies", T.SUCCESS, 26), tag("no business logic inside", T.PROGRESS, 26))
        fixes.arrange(DOWN, buff=0.3).move_to(UP * 0.8)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(gw), run_time=0.5)
            self.until(0.2)
            self.play(Create(x), FadeIn(all_down), run_time=0.6)
            self.until(0.45)
            self.play(FadeIn(fixes[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(fixes[1], shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Do you need it?")
        a = tag("1-2 services: a load balancer is enough", T.MUTED, 24).move_to(UP * 3.1)
        b = tag("Kubernetes: discovery built in", T.SUCCESS, 26).move_to(UP * 2.0)
        c = mono_tag("http://orders:8080", T.SUCCESS, 26).move_to(UP * 1.1)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Gateway: one front door", T.PROGRESS), ("Shared concerns at the edge", T.NORMAL),
                          ("Discovery: where services live", T.SUCCESS)], "Docker for backend devs", 42)
