"""System Design Playlist #08: CDNs (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, CDN, UserCounter, send, label, heading
from common.reel import Reel, Meter, crowd, varrow, big_text, tag

T.apply(vertical=True)

CITIES = [("Delhi", UP * 3.7 + LEFT * 2.2), ("Kolkata", UP * 3.7 + RIGHT * 2.2),
          ("Chennai", DOWN * 0.1 + RIGHT * 2.2), ("Jaipur", DOWN * 0.1 + LEFT * 2.2)]
CENTER = UP * 1.8


def outer_labels(items):
    """Top-row labels above their body, bottom-row labels below (arrows come from the centre)."""
    for i, it in enumerate(items):
        it.name_label.next_to(it.body, UP if i < 2 else DOWN, buff=0.1)


def link(a, b, color=T.MUTED):
    return Arrow(a.get_center(), b.get_center(), buff=0.75, color=color, stroke_width=T.STROKE,
                 max_tip_length_to_length_ratio=0.12)


class Hook(Reel):
    def construct(self):
        counter = UserCounter("5 crore").move_to(UP * 4.5)
        mob = crowd(96, 16, T.NORMAL, r=0.06, buff=0.1).move_to(UP * 3.2)
        origin = Server("Mumbai data centre").scale(1.1).move_to(UP * 0.6)
        pipe = varrow(mob, origin, start=mob.get_bottom(), end=origin.body.get_top())
        with self.voiceover("h1"):
            self.play(FadeIn(counter), FadeIn(mob, lag_ratio=0.01), run_time=1.0)
            self.play(Indicate(counter, color=T.PROGRESS), run_time=0.7)
        with self.voiceover("h2"):
            self.play(FadeIn(origin), GrowArrow(pipe), run_time=0.6)
            self.play(LaggedStart(*[send(pipe, T.FAILURE, run_time=0.5) for _ in range(14)], lag_ratio=0.1),
                      origin.set_status(T.PROGRESS), run_time=2.0)
            self.until(0.75)  # "choke"
            self.play(origin.set_status(T.FAILURE), pipe.animate.set_color(T.FAILURE), Wiggle(origin), run_time=0.8)
        self.clear()


def box(name, color=T.NORMAL, w=1.4):
    b = RoundedRectangle(width=w, height=0.8, corner_radius=0.1, stroke_color=color, stroke_width=T.STROKE,
                         fill_color=T.PANEL, fill_opacity=1)
    g = VGroup(b, label(name, size=24, color=color).next_to(b, DOWN, buff=0.1))
    g.body, g.name_label = b, g[1]
    return g


class Amul(Reel):
    def construct(self):
        h = heading("Think: Amul butter")
        factory = box("Factory", T.PROGRESS, w=1.6).move_to(CENTER)
        factory.name_label.move_to(factory.body)
        shops = VGroup(*[box(c, T.SUCCESS).move_to(p) for c, p in CITIES])
        outer_labels(shops)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(factory), run_time=0.7)
            far = Client(None).scale(0.5).move_to(CITIES[2][1])
            road = link(factory, far, T.FAILURE)
            self.play(FadeIn(far), GrowArrow(road), run_time=0.6)
            self.play(send(road, T.FAILURE, run_time=2.0))
            self.play(FadeOut(road), FadeOut(far), run_time=0.4)
        with self.voiceover("a2"):
            roads = VGroup(*[link(factory, s) for s in shops])
            self.play(FadeIn(shops), *[GrowArrow(r) for r in roads], run_time=0.7)
            self.play(*[send(r, T.PROGRESS, run_time=0.9) for r in roads])
            buyers = VGroup(*[Dot(radius=0.1, color=T.NORMAL).next_to(s.body, RIGHT if i % 2 else LEFT, buff=0.15)
                              for i, s in enumerate(shops)])
            for s in shops:
                s[1].set_z_index(1)
            self.play(FadeIn(buyers), *[Indicate(s.body, color=T.SUCCESS) for s in shops], run_time=0.8)
        self.clear()


class Edges(Reel):
    def construct(self):
        origin = Server("Origin").move_to(CENTER)
        origin.label_side(DOWN, buff=0.1)
        edges = VGroup(*[CDN(c).scale(0.9).move_to(p) for c, p in CITIES])
        outer_labels(edges)
        users = VGroup(*[VGroup(*[Dot(radius=0.07, color=T.NORMAL) for _ in range(5)]).arrange(DOWN, buff=0.08)
                         .next_to(e.body, RIGHT if i % 2 else LEFT, buff=0.15) for i, e in enumerate(edges)])
        links = VGroup(*[link(origin.body, e.body) for e in edges])
        with self.voiceover("r1"):
            self.play(FadeIn(origin), run_time=0.5)
            self.until(0.4)  # "thousands of edge servers"
            self.play(LaggedStart(*[FadeIn(e, scale=0.8) for e in edges], lag_ratio=0.2), run_time=1.0)
            self.play(*[GrowArrow(l) for l in links], run_time=0.5)

        with self.voiceover("r2"):
            self.play(*[send(l, T.PROGRESS, run_time=1.0) for l in links])
            self.play(FadeIn(users), run_time=0.4)
            self.until(0.5)  # "a viewer in Chennai"
            local = SurroundingRectangle(VGroup(users[2], edges[2].body), color=T.SUCCESS, buff=0.1, corner_radius=0.1)
            self.play(Create(local), Indicate(edges[2].body, color=T.SUCCESS), run_time=0.8)

        lat = VGroup(tag("Chennai → Mumbai: 40 ms", T.FAILURE, 22), tag("Chennai edge: 5 ms", T.SUCCESS, 22))
        lat.arrange(DOWN, buff=0.15).move_to(DOWN * 1.65)
        with self.voiceover("r3"):
            self.play(FadeIn(lat[0]), run_time=0.4)
            self.play(FadeIn(lat[1]), run_time=0.4)
            self.until(0.5)  # "the origin sees only a tiny slice"
            self.play(*[l.animate.set_opacity(0.25) for l in links], Indicate(origin.body, color=T.SUCCESS), run_time=0.8)
        self.clear()


class Miss(Reel):
    def construct(self):
        origin = Server("Origin").move_to(UP * 3.8)
        origin.label_side(RIGHT)
        edge = CDN("Chennai edge").scale(1.2).move_to(UP * 1.5)
        edge.label_side(RIGHT)
        viewers = VGroup(*[Client(None) for _ in range(3)]).scale(0.55).arrange(RIGHT, buff=0.6).move_to(DOWN * 0.7)
        up = varrow(edge, origin)
        downs = VGroup(*[varrow(edge, v, start=edge.body.get_bottom(), end=v.body.get_top()) for v in viewers])
        with self.voiceover("m1"):
            self.play(FadeIn(origin), FadeIn(edge), FadeIn(viewers), *[GrowArrow(d) for d in downs], run_time=0.7)
            self.play(send(downs[0], T.NORMAL, run_time=0.6, reverse=True))
            self.play(Flash(edge.body, color=T.FAILURE, flash_radius=0.8), run_time=0.5)
            self.play(GrowArrow(up), run_time=0.3)
            self.play(send(up, T.PROGRESS, run_time=0.7))
            self.play(send(up, T.SUCCESS, run_time=0.7, reverse=True))
            once = label("fetched once", size=22, color=T.PROGRESS).next_to(up, LEFT, buff=0.15)
            self.play(FadeIn(once), run_time=0.3)
            self.until(0.62)  # "serves everyone nearby"
            self.play(LaggedStart(*[send(d, T.SUCCESS, run_time=0.7) for d in downs], lag_ratio=0.25))
            self.play(LaggedStart(*[send(d, T.SUCCESS, run_time=0.7) for d in downs], lag_ratio=0.25))
        self.clear()


class Live(Reel):
    def construct(self):
        h = heading("Live: small chunks")
        chunks = VGroup(*[RoundedRectangle(width=0.8, height=0.55, corner_radius=0.08, stroke_color=T.NORMAL,
                                           stroke_width=2, fill_color=T.NORMAL, fill_opacity=0.3) for _ in range(6)])
        chunks.arrange(RIGHT, buff=0.12).move_to(UP * 3.5)
        nums = VGroup(*[label(f"{2 * i}s", size=20).move_to(c) for i, c in enumerate(chunks)])
        edge = CDN("Edge").move_to(UP * 1.7 + LEFT * 1.6)
        edge.label_side(LEFT)
        phone = Client("Your app").scale(0.9).move_to(UP * 1.7 + RIGHT * 1.6)
        phone.label_side(DOWN, buff=0.12)
        e_p = Arrow(edge.body.get_right(), phone.body.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE)
        with self.voiceover("l1"):
            self.play(Write(h), LaggedStart(*[FadeIn(VGroup(c, n)) for c, n in zip(chunks, nums)], lag_ratio=0.1),
                      run_time=1.0)
            self.play(FadeIn(edge), FadeIn(phone), GrowArrow(e_p), run_time=0.6)
            self.until(0.45)
            for i in range(3):
                piece = VGroup(chunks[i], nums[i]).copy()
                self.play(piece.animate.scale(0.6).move_to(edge.body), run_time=0.4)
                self.play(piece.animate.move_to(phone.body), run_time=0.5)
                self.play(FadeOut(piece), run_time=0.15)

        net = Meter("Network", width=2.8, frac=0.9).move_to(DOWN * 0.3 + RIGHT * 0.5)
        q_hi = tag("1080p", T.SUCCESS, 28).move_to(DOWN * 1.0)
        with self.voiceover("l2"):
            self.play(FadeIn(net), FadeIn(q_hi), run_time=0.5)
            self.until(0.2)  # "network slows down"
            self.play(net.set(0.3), run_time=0.8)
            q_lo = tag("480p, no buffering", T.PROGRESS, 28).move_to(q_hi)
            self.play(ReplacementTransform(q_hi, q_lo), run_time=0.6)
            self.until(0.7)
            abr = label("adaptive bitrate", size=26, color=T.PROGRESS).next_to(q_lo, DOWN, buff=0.15)
            self.play(FadeIn(abr), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("What goes on a CDN?")
        yes = VGroup(tag("Same for everyone", T.SUCCESS, 30), tag("Videos, images, app files", T.MUTED, 24))
        yes.arrange(DOWN, buff=0.15).move_to(UP * 3.2)
        no = VGroup(tag("Personal data", T.FAILURE, 30), tag("Your cart, your balance", T.MUTED, 24),
                    tag("comes from the origin", T.MUTED, 24))
        no.arrange(DOWN, buff=0.15).move_to(UP * 0.7)
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in yes], lag_ratio=0.3), run_time=0.8)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in no], lag_ratio=0.3), run_time=1.0)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Copies on edges near users", T.NORMAL), ("Faster loads", T.SUCCESS),
                          ("Calm origin", T.PROGRESS)],
                   "Part 2 begins: SQL vs NoSQL", 9)
