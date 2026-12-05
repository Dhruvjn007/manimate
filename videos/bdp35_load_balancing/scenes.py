"""Backend Dev Playlist #35: Load balancing algorithms (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, send, label, heading
from common.reel import Reel, Meter, fan, big_text, tag, mono_tag

T.apply(vertical=True)


def lb(y_users=3.9, y_mid=2.5, y_srv=0.7):
    f = fan(1, 3, y_users=y_users, y_mid=y_mid, y_srv=y_srv, server_names=["S1", "S2", "S3"])
    for s in f.servers:
        s.name_label.next_to(s.body, DOWN, buff=0.1)
    return f


def counter(f, i, text, color=T.PROGRESS):
    return tag(text, color, 22).next_to(f.servers[i].body, DOWN, buff=0.45)


def route(scene, f, i, color=T.NORMAL, num=None, rt=0.45):
    scene.play(send(f.ins[0], color, rt, number=num), run_time=rt)
    scene.play(send(f.outs[i], color, rt, number=num), run_time=rt)


class Hook(Reel):
    def construct(self):
        f = lb()
        with self.voiceover("h1"):
            self.play(FadeIn(f), run_time=0.6)
            for k, i in enumerate((0, 1, 2)):
                route(self, f, i, T.NORMAL, k + 1, 0.4)
        slow = tag("slow report", T.FAILURE, 22).next_to(f.servers[1].body, DOWN, buff=0.45)
        msg = big_text("Fair isn't balanced", T.PROGRESS, 36).move_to(DOWN * 1.6)
        with self.voiceover("h2"):
            route(self, f, 1, T.FAILURE, None, 0.4)
            self.play(FadeIn(slow), f.servers[1].set_status(T.FAILURE), run_time=0.5)
            route(self, f, 1, T.FAILURE, None, 0.4)
            self.until(0.75)
            self.play(Write(msg), run_time=0.7)
        self.clear()


class RoundRobin(Reel):
    def construct(self):
        h = heading("Round robin")
        f = lb(3.6, 2.3, 0.6)
        order = tag("1 -> 2 -> 3 -> 1 ...", T.NORMAL, 26).move_to(DOWN * 1.0)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(f), run_time=0.6)
            for i in (0, 1, 2):
                route(self, f, i, T.NORMAL, None, 0.35)
            self.play(FadeIn(order), run_time=0.4)
        ws = VGroup(*[counter(f, i, f"weight {w}", T.SUCCESS) for i, w in enumerate((1, 1, 2))])
        with self.voiceover("r2"):
            self.play(f.servers[2].body.animate.set_stroke(T.SUCCESS, width=6), FadeIn(ws), FadeOut(order), run_time=0.6)
            for i in (0, 1, 2, 2):
                route(self, f, i, T.SUCCESS, None, 0.35)
        self.clear()


class LeastConn(Reel):
    def construct(self):
        h = heading("Least connections")
        f = lb(3.6, 2.3, 0.6)
        cs = [counter(f, i, f"{n} active") for i, n in enumerate((3, 7, 2))]
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(f), run_time=0.6)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(c) for c in cs], lag_ratio=0.3), run_time=0.9)
        with self.voiceover("l2"):
            self.play(Indicate(cs[2], color=T.SUCCESS), run_time=0.6)
            route(self, f, 2, T.SUCCESS, None, 0.45)
            self.play(Transform(cs[2], counter(f, 2, "3 active")), run_time=0.4)
            route(self, f, 0, T.SUCCESS, None, 0.45)
            self.play(Transform(cs[0], counter(f, 0, "4 active")), run_time=0.4)
        self.clear()


class Latency(Reel):
    def construct(self):
        h = heading("Power of two choices")
        loads = [5, 2, 8, 4, 9, 3, 6, 7]
        srvs = VGroup(*[VGroup(Server(None).scale(0.45), label(str(n), size=22, color=T.PROGRESS)).arrange(DOWN, buff=0.08)
                        for n in loads]).arrange(RIGHT, buff=0.22).move_to(UP * 3.2)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(srvs), run_time=0.6)
            self.until(0.45)
            self.play(srvs[2][0].body.animate.set_stroke(T.PROGRESS, width=6), srvs[5][0].body.animate.set_stroke(
                T.PROGRESS, width=6), run_time=0.5)
            self.play(Indicate(srvs[2][1]), Indicate(srvs[5][1]), run_time=0.6)
            self.play(srvs[5][0].body.animate.set_stroke(T.SUCCESS, width=6), srvs[2][0].body.animate.set_stroke(T.NORMAL, width=3),
                      run_time=0.4)
        pick = tag("pick 2 at random, take the less busy", T.SUCCESS, 24).move_to(UP * 1.6)
        cheap = tag("nearly as good, far cheaper", T.PROGRESS, 26).move_to(UP * 0.6)
        with self.voiceover("p2"):
            self.play(FadeIn(pick, shift=UP * 0.2), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(cheap, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Hash(Reel):
    def construct(self):
        h = heading("Hashing: same user, same server")
        f = lb(3.6, 2.3, 0.6)
        hsh = mono_tag("hash(42) % 3 = 1", T.PROGRESS, 22).next_to(f.users, LEFT, buff=0.3)
        warm = tag("S2's cache stays warm", T.SUCCESS, 24).move_to(DOWN * 0.9)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(f), run_time=0.6)
            self.until(0.4)
            self.play(FadeIn(hsh), run_time=0.4)
            route(self, f, 1, T.PROGRESS, None, 0.4)
            route(self, f, 1, T.PROGRESS, None, 0.4)
            self.play(FadeIn(warm), run_time=0.4)
        ch = tag("consistent hashing: add a server, move ~1/N users", T.NORMAL, 22).move_to(DOWN * 1.7)
        with self.voiceover("s2"):
            self.play(FadeIn(ch, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Health(Reel):
    def construct(self):
        h = heading("Health checks")
        f = lb(3.6, 2.3, 0.6)
        hc = mono_tag("GET /health", T.MUTED, 22).next_to(f.mid, LEFT, buff=0.3)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(f), FadeIn(hc), run_time=0.6)
            self.play(*[send(o, T.MUTED, 0.6, scale=0.6) for o in f.outs], run_time=0.6)
            self.until(0.45)
            self.play(f.servers[2].set_status(T.FAILURE), run_time=0.4)
            self.play(f.outs[2].animate.set_opacity(0.15), run_time=0.4)
            route(self, f, 0, T.NORMAL, None, 0.4)
            route(self, f, 1, T.NORMAL, None, 0.4)
        ramp = Meter("S3 traffic", width=3.2, color=T.SUCCESS).move_to(DOWN * 1.1 + RIGHT * 0.4)
        with self.voiceover("c2"):
            self.play(f.servers[2].set_status(T.SUCCESS), f.outs[2].animate.set_opacity(1), FadeIn(ramp), run_time=0.6)
            self.play(ramp.set(0.33), run_time=2.0, rate_func=linear)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Sensible defaults")
        a = tag("least connections or P2C", T.SUCCESS, 28).move_to(UP * 3.0)
        b = tag("hashing / sticky: only if needed", T.PROGRESS, 26).move_to(UP * 1.9)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Round robin: equal work", T.NORMAL), ("Least conn: uneven work", T.SUCCESS),
                          ("P2C at scale, hash for affinity", T.PROGRESS), ("Health checks always", T.FAILURE)],
                   "Horizontal vs vertical scaling", 36)
