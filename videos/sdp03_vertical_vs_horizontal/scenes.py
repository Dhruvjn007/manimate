"""System Design Playlist #03: Vertical vs horizontal scaling (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import (Client, Server, Database, Cache, LoadBalancer, UserCounter, ToolCard,
                               send, label, heading, bubble)
from common.reel import Reel, Meter, varrow, big_text, tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        counter = UserCounter("1K").move_to(UP * 4.3)
        server = Server("One server").scale(1.3).move_to(UP * 1.9)
        server.label_side(RIGHT)
        cpu = Meter("CPU", frac=0.3).move_to(DOWN * 0.3 + RIGHT * 0.3)
        q = big_text("What do you do?", T.PROGRESS, 40).move_to(DOWN * 1.3)
        with self.voiceover("h1"):
            self.play(FadeIn(counter), FadeIn(server), FadeIn(cpu), run_time=0.7)
            self.play(counter.to("10K"), cpu.set(0.6), run_time=0.8)
            self.play(counter.to("1 lakh"), cpu.set(0.95), server.set_status(T.PROGRESS), run_time=0.9)
            self.until(0.55)
            self.play(server.set_status(T.FAILURE), Wiggle(server), run_time=0.7)
            self.until(0.8)
            self.play(Write(q), run_time=0.7)
        self.clear()


class ScaleUp(Reel):
    def construct(self):
        h = heading("1. Scale up (vertical)")
        server = Server(None).move_to(UP * 1.6)
        specs = VGroup(tag("CPU 4 → 64 cores", T.NORMAL, 24), tag("RAM 16 → 512 GB", T.NORMAL, 24))
        specs.arrange(DOWN, buff=0.2).move_to(DOWN * 1.1)
        with self.voiceover("v1"):
            self.play(Write(h), FadeIn(server), run_time=0.7)
            self.until(0.25)
            self.play(server.animate.scale(2.0), run_time=1.2)
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in specs], lag_ratio=0.3), run_time=0.8)
            self.until(0.7)
            arrow = Arrow(DOWN * 0.3, UP * 0.6, color=T.SUCCESS, stroke_width=6).next_to(server, RIGHT, buff=0.3)
            self.play(GrowArrow(arrow), run_time=0.5)

        same = tag("Code: unchanged", T.SUCCESS, 28).move_to(DOWN * 1.1)
        with self.voiceover("v2"):
            self.play(FadeOut(specs), FadeIn(same, shift=UP * 0.2), run_time=0.6)
            self.play(Indicate(same, color=T.SUCCESS), run_time=0.7)

        ceiling = DashedLine(LEFT * 3.4, RIGHT * 3.4, color=T.FAILURE, stroke_width=4).move_to(UP * 4.15)
        ceil_l = label("Biggest machine", size=22, color=T.FAILURE).next_to(ceiling, DOWN, buff=0.1).to_edge(LEFT, buff=0.5)
        power = Meter("Power", width=3.0, color=T.SUCCESS, frac=0.3)
        cost = Meter("Cost", width=3.0, color=T.FAILURE, frac=0.3)
        bars = VGroup(power, cost).arrange(DOWN, buff=0.3, aligned_edge=RIGHT).move_to(DOWN * 1.0 + RIGHT * 0.4)
        with self.voiceover("v3"):
            self.play(FadeOut(same), FadeOut(arrow), Create(ceiling), FadeIn(ceil_l), run_time=0.7)
            self.play(server.animate.scale(1.25).shift(UP * 0.25), run_time=0.8)
            self.play(Indicate(ceiling, color=T.FAILURE), run_time=0.5)
            self.until(0.55)  # "price grows much faster"
            self.play(FadeIn(bars), run_time=0.4)
            self.play(power.set(0.45), cost.set(0.95), run_time=1.4)

        with self.voiceover("v4"):
            self.play(server.set_status(T.FAILURE), run_time=0.5)
            down = big_text("Everything down", T.FAILURE, 36).move_to(DOWN * 1.0)
            self.play(FadeOut(bars), FadeIn(down, scale=0.9), Wiggle(server), run_time=0.9)
        self.clear()


def farm(n, y=0.6):
    servers = VGroup(*[Server(None) for _ in range(n)]).scale(0.7).arrange(RIGHT, buff=0.35).move_to(UP * y)
    return servers


class ScaleOut(Reel):
    def construct(self):
        h = heading("2. Scale out (horizontal)")
        users = VGroup(*[Client(None) for _ in range(3)]).scale(0.55).arrange(RIGHT, buff=0.6).move_to(UP * 4.0)
        lb = LoadBalancer("Load balancer").scale(0.8).move_to(UP * 2.6)
        lb.label_side(RIGHT)
        servers = farm(2)
        with self.voiceover("z1"):
            self.play(Write(h), FadeIn(servers[0]), run_time=0.7)
            self.until(0.2)
            self.play(FadeIn(servers[1], shift=LEFT * 0.3), run_time=0.6)

        def wires(ss):
            return VGroup(*[varrow(lb, s, start=lb.body.get_bottom(), end=s.body.get_top()) for s in ss])

        ins = VGroup(*[varrow(u, lb, start=u.body.get_bottom(), end=lb.body.get_top()) for u in users])
        outs = wires(servers)
        with self.voiceover("z2"):
            self.play(FadeIn(users), FadeIn(lb), *[GrowArrow(a) for a in ins], *[GrowArrow(a) for a in outs],
                      run_time=0.8)
            self.play(LaggedStart(*[send(a, T.NORMAL, run_time=0.7) for a in ins], lag_ratio=0.2),
                      LaggedStart(*[send(a, T.NORMAL, run_time=0.7) for a in outs], lag_ratio=0.3))
            self.until(0.55)  # "just add another server"
            for n in (3, 4):
                new = farm(n)
                new_outs = wires(new)
                self.play(ReplacementTransform(servers, new), ReplacementTransform(outs, new_outs), run_time=0.6)
                servers, outs = new, new_outs
            plus = tag("+1 server = more power", T.SUCCESS, 26).move_to(DOWN * 1.0)
            self.play(FadeIn(plus, shift=UP * 0.2), run_time=0.4)

        with self.voiceover("z3"):
            self.play(FadeOut(plus), servers[1].set_status(T.FAILURE), outs[1].animate.set_color(T.FAILURE),
                      run_time=0.6)
            others = [outs[i] for i in (0, 2, 3)]
            self.play(LaggedStart(*[send(a, T.SUCCESS, run_time=0.7) for a in others], lag_ratio=0.2))
            self.until(0.5)  # "Flipkart ... Big Billion Days"
            bbd = tag("Big Billion Days: survived", T.SUCCESS, 26).move_to(DOWN * 1.0)
            self.play(FadeIn(bbd, shift=UP * 0.2), run_time=0.5)
            self.play(LaggedStart(*[send(a, T.SUCCESS, run_time=0.7) for a in others], lag_ratio=0.2))
        self.clear()


class Session(Reel):
    def construct(self):
        h = heading("The catch: memory")
        user = Client("You").scale(0.8).move_to(UP * 3.8)
        user.label_side(RIGHT)
        a = Server("A").move_to(UP * 1.2 + LEFT * 1.6)
        b = Server("B").move_to(UP * 1.2 + RIGHT * 1.6)
        to_a = varrow(user, a, start=user.body.get_bottom(), end=a.body.get_top())
        to_b = varrow(user, b, start=user.body.get_bottom(), end=b.body.get_top())
        cart = tag("Cart: 2 items", T.SUCCESS, 22).next_to(a.body, DOWN, buff=0.55)
        with self.voiceover("z4"):
            self.play(Write(h), FadeIn(user), FadeIn(a), FadeIn(b), run_time=0.7)
            self.until(0.18)  # "server A remembers your cart"
            self.play(GrowArrow(to_a), run_time=0.3)
            self.play(send(to_a, T.NORMAL, run_time=0.8), FadeIn(cart, shift=UP * 0.2))
            self.until(0.55)  # "next click lands on server B"
            self.play(GrowArrow(to_b), run_time=0.3)
            self.play(send(to_b, T.NORMAL, run_time=0.8))
            empty = tag("Cart: empty?!", T.FAILURE, 22).next_to(b.body, DOWN, buff=0.55)
            self.play(FadeIn(empty, scale=0.9), Wiggle(b), run_time=0.8)

        store = Cache("Shared store").move_to(DOWN * 0.95)
        store.label_side(RIGHT)
        la = varrow(a, store, start=a.body.get_bottom(), end=store.body.get_left() + UP * 0.1)
        lb_ = varrow(b, store, start=b.body.get_bottom(), end=store.body.get_right() + UP * 0.1)
        with self.voiceover("z5"):
            self.play(FadeOut(cart), FadeOut(empty), run_time=0.4)
            self.play(FadeIn(store), GrowArrow(la), GrowArrow(lb_), run_time=0.7)
            self.until(0.45)
            self.play(send(la, T.SUCCESS, run_time=0.8), send(lb_, T.SUCCESS, run_time=0.8))
            ok = tag("Cart: 2 items", T.SUCCESS, 22).next_to(store.body, LEFT, buff=0.3)
            self.play(FadeIn(ok, scale=0.9), store.flash(True), run_time=0.7)
        self.clear()


class Compare(Reel):
    def construct(self):
        up = ToolCard("Scale up", pros=["Simple", "No code change"], cons=["Hard ceiling", "One machine fails"],
                      width=6.4, size=26)
        out = ToolCard("Scale out", pros=["No ceiling", "Survives failures"], cons=["More moving parts"],
                       width=6.4, size=26)
        VGroup(up, out).arrange(DOWN, buff=0.3).move_to(UP * 2.2)
        with self.voiceover("c1"):
            self.play(FadeIn(up.header), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(r) for r in up.pro_rows], lag_ratio=0.3), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(r) for r in up.con_rows], lag_ratio=0.3), run_time=0.8)
        with self.voiceover("c2"):
            self.play(FadeIn(out.header), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(r) for r in out.pro_rows], lag_ratio=0.3), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(r) for r in out.con_rows], lag_ratio=0.3), run_time=0.5)
            self.until(0.65)  # "big systems do both"
            both = tag("Big systems: both", T.PROGRESS, 30).move_to(DOWN * 1.5)
            self.play(FadeIn(both, scale=0.9), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Vertical: a bigger machine", T.NORMAL), ("Horizontal: more machines", T.SUCCESS)],
                   "Latency vs throughput", 4)
