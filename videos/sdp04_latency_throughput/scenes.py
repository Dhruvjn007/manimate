"""System Design Playlist #04: Latency vs throughput (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Queue, LoadBalancer, send, label, heading
from common.reel import Reel, Meter, varrow, big_text, tag

T.apply(vertical=True)


def car(color=T.NORMAL):
    return RoundedRectangle(width=0.32, height=0.5, corner_radius=0.08, stroke_width=0,
                            fill_color=color, fill_opacity=1)


class Hook(Reel):
    def construct(self):
        quote = big_text("“Our system is fast.”", T.FG, 40).move_to(UP * 3.0)
        q = big_text("Fast... how?", T.PROGRESS, 44).move_to(UP * 1.6)
        kinds = VGroup(tag("Latency", T.NORMAL, 32), tag("Throughput", T.SUCCESS, 32)).arrange(RIGHT, buff=0.5)
        kinds.move_to(UP * 0.0)
        with self.voiceover("h1"):
            self.play(Write(quote), run_time=0.9)
            self.until(0.35)
            self.play(FadeIn(q, shift=UP * 0.2), run_time=0.6)
            self.until(0.7)
            self.play(LaggedStart(*[FadeIn(k, shift=UP * 0.2) for k in kinds], lag_ratio=0.4), run_time=0.9)
        self.clear()


class Highway(Reel):
    def construct(self):
        top_y, bot_y = 3.9, -0.9
        delhi = tag("Delhi", T.NORMAL, 28).move_to(UP * (top_y + 0.45) + LEFT * 1.4)
        jaipur = tag("Jaipur", T.NORMAL, 28).move_to(UP * (bot_y - 0.45) + LEFT * 1.4)

        def road(lanes):
            w = 0.6 * lanes
            edges = VGroup(Line(UP * top_y + LEFT * w / 2, UP * bot_y + LEFT * w / 2),
                           Line(UP * top_y + RIGHT * w / 2, UP * bot_y + RIGHT * w / 2)).set_stroke(T.FG, 3)
            marks = VGroup(*[DashedLine(UP * top_y + RIGHT * (-w / 2 + 0.6 * i), UP * bot_y + RIGHT * (-w / 2 + 0.6 * i),
                                        dash_length=0.2, color=T.MUTED, stroke_width=2) for i in range(1, lanes)])
            return VGroup(edges, marks).shift(LEFT * 1.4)

        r = road(1)
        with self.voiceover("a1"):
            self.play(FadeIn(delhi), FadeIn(jaipur), Create(r), run_time=1.0)

        timer = tag("Latency: 4 hrs", T.NORMAL, 26).move_to(UP * 2.6 + RIGHT * 1.9)
        with self.voiceover("a2"):
            c = car().move_to(UP * top_y + LEFT * 1.4)
            self.play(FadeIn(c), run_time=0.3)
            self.play(c.animate.move_to(UP * bot_y + LEFT * 1.4), run_time=2.5, rate_func=linear)
            self.play(FadeIn(timer, shift=LEFT * 0.2), FadeOut(c), run_time=0.5)

        rate = tag("Throughput: 100/hr", T.SUCCESS, 26).move_to(UP * 1.2 + RIGHT * 1.9)
        with self.voiceover("a3"):
            self.play(FadeIn(rate, shift=LEFT * 0.2), run_time=0.4)
            self.play(LaggedStart(*[Succession(FadeIn(cc := car(T.SUCCESS).move_to(UP * top_y + LEFT * 1.4), run_time=0.1),
                                               cc.animate(run_time=1.6, rate_func=linear).move_to(UP * bot_y + LEFT * 1.4),
                                               FadeOut(cc, run_time=0.1))
                                    for _ in range(3)], lag_ratio=0.35))
            self.until(0.3)  # "add more lanes"
            r3 = road(3)
            self.play(ReplacementTransform(r, r3), run_time=0.6)
            rate2 = tag("Throughput: 300/hr", T.SUCCESS, 26).move_to(rate)
            flows = []
            for lane in (-0.6, 0, 0.6):
                for k in range(3):
                    cc = car(T.SUCCESS).move_to(UP * top_y + LEFT * 1.4 + RIGHT * lane)
                    flows.append(Succession(Wait(0.45 * k), FadeIn(cc, run_time=0.1),
                                            cc.animate(run_time=1.6, rate_func=linear).shift(DOWN * (top_y - bot_y)),
                                            FadeOut(cc, run_time=0.1)))
            self.play(*flows, ReplacementTransform(rate, rate2), run_time=2.8)
            self.until(0.75)  # "each car still takes four hours"
            self.play(Indicate(timer, color=T.NORMAL), run_time=0.8)
        self.clear()


class Real(Reel):
    def construct(self):
        client = Client("You").scale(1.1).move_to(UP * 4.0 + LEFT * 1.2)
        client.label_side(LEFT)
        server = Server("Server").move_to(UP * 0.8 + LEFT * 1.2)
        server.label_side(LEFT)
        a = varrow(client, server, start=client.body.get_bottom() + LEFT * 0.2, end=server.body.get_top() + LEFT * 0.2)
        b = varrow(server, client, start=server.body.get_top() + RIGHT * 0.2, end=client.body.get_bottom() + RIGHT * 0.2)
        brace = Brace(VGroup(a, b), RIGHT, color=T.NORMAL)
        lat = tag("Latency: 120 ms", T.NORMAL, 26).next_to(brace, RIGHT, buff=0.15)
        with self.voiceover("r1"):
            self.play(FadeIn(client), FadeIn(server), GrowArrow(a), GrowArrow(b), run_time=0.7)
            self.until(0.2)
            self.play(send(a, T.NORMAL, run_time=1.0))
            self.play(send(b, T.SUCCESS, run_time=1.0))
            self.play(GrowFromCenter(brace), FadeIn(lat), run_time=0.6)

        thr = tag("Throughput: 5,000 req/s", T.SUCCESS, 26).move_to(DOWN * 1.2)
        with self.voiceover("r2"):
            self.play(FadeIn(thr, shift=UP * 0.2), run_time=0.5)
            self.play(LaggedStart(*[send(a, T.SUCCESS, run_time=0.8) for _ in range(10)], lag_ratio=0.15))
        self.clear()


class Knobs(Reel):
    def construct(self):
        h = heading("Different knobs")
        thr = Meter("Throughput", width=3.0, frac=0.3, color=T.SUCCESS, size=24)
        lat = Meter("Latency", width=3.0, frac=0.3, color=T.NORMAL, size=24)
        meters = VGroup(thr, lat).arrange(DOWN, buff=0.3, aligned_edge=RIGHT).move_to(DOWN * 1.0 + RIGHT * 0.6)
        servers = VGroup(Server(None)).scale(0.7).move_to(UP * 2.2)
        with self.voiceover("k1"):
            self.play(Write(h), FadeIn(servers), FadeIn(meters), run_time=0.8)
            self.until(0.3)  # "adding servers"
            more = VGroup(*[Server(None) for _ in range(4)]).scale(0.7).arrange(RIGHT, buff=0.35).move_to(UP * 2.2)
            self.play(ReplacementTransform(servers, more), thr.set(0.85), run_time=1.0)
            self.until(0.65)  # "doesn't make a single request faster"
            self.play(Indicate(lat.name, color=T.NORMAL), run_time=0.8)

        h2 = heading("Batching")
        q = Queue(10, None).move_to(UP * 2.2)
        with self.voiceover("k2"):
            self.play(ReplacementTransform(h, h2), FadeOut(more), FadeIn(q), run_time=0.6)
            self.play(Succession(*[q.push(T.NORMAL) for _ in range(10)]), run_time=2.0)
            self.play(thr.set(1.0), run_time=0.5)
            self.until(0.6)  # "the first one waits"
            first = SurroundingRectangle(q.cells[0], color=T.PROGRESS, buff=0.04, stroke_width=4)
            wait = label("waiting...", size=24, color=T.PROGRESS).next_to(q.cells[0], DOWN, buff=0.2)
            self.play(Create(first), FadeIn(wait), lat.set(0.6), run_time=0.7)

        h3 = heading("Overload")
        with self.voiceover("k3"):
            self.play(ReplacementTransform(h2, h3), FadeOut(first), FadeOut(wait), run_time=0.5)
            self.play(*[c.animate.set_fill(T.FAILURE, opacity=0.85) for c in q.cells], run_time=0.6)
            self.play(lat.set(1.0), thr.set(0.4), run_time=0.9)
            self.play(Wiggle(q), run_time=0.7)
        self.clear()


class Percentiles(Reel):
    def construct(self):
        h = heading("Don't trust the average")
        heights = [0.4 + 0.08 * ((i * 7) % 5) for i in range(19)] + [4.0]
        bars = VGroup(*[Rectangle(width=0.24, height=hh, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.85)
                        for hh in heights]).arrange(RIGHT, buff=0.08, aligned_edge=DOWN)
        bars.move_to(UP * 1.4).align_to(DOWN * 0.4, DOWN)
        axis = Line(bars.get_corner(DL) + LEFT * 0.1, bars.get_corner(DR) + RIGHT * 0.1, color=T.MUTED, stroke_width=2)
        cap = label("each bar = one request", size=22, color=T.MUTED).next_to(axis, DOWN, buff=0.15)
        with self.voiceover("p1"):
            self.play(Write(h), Create(axis), FadeIn(cap), run_time=0.7)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[:-1]], lag_ratio=0.05), run_time=1.2)
            self.until(0.45)  # "and one takes five seconds"
            bars[-1].set_fill(T.FAILURE)
            self.play(GrowFromEdge(bars[-1], DOWN), run_time=0.8)
            self.until(0.75)  # "the average looks fine"
            avg_y = bars.get_bottom()[1] + 0.75
            avg = DashedLine([bars.get_left()[0] - 0.1, avg_y, 0], [bars.get_right()[0] + 0.1, avg_y, 0],
                             color=T.FG, stroke_width=3)
            avg_l = label("average: fine", size=24).next_to(avg, UP, buff=0.08).align_to(avg, LEFT)
            self.play(Create(avg), FadeIn(avg_l), run_time=0.6)

        with self.voiceover("p2"):
            angry = label("one furious user", size=24, color=T.FAILURE).next_to(bars[-1], LEFT, buff=0.2).shift(UP * 1.3)
            self.play(Indicate(bars[-1], color=T.FAILURE), FadeIn(angry), run_time=0.8)
            self.until(0.4)  # "p99"
            p99 = tag("Track p99, not the average", T.PROGRESS, 28).move_to(DOWN * 1.3)
            self.play(FadeIn(p99, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Which(Reel):
    def construct(self):
        h = heading("Which matters more?")
        lat = VGroup(tag("Latency first", T.NORMAL, 30), tag("UPI payment", T.MUTED, 26), tag("Online game", T.MUTED, 26))
        lat.arrange(DOWN, buff=0.2).move_to(UP * 2.9)
        thr = VGroup(tag("Throughput first", T.SUCCESS, 30), tag("Video processing", T.MUTED, 26),
                     tag("Crores of notifications", T.MUTED, 26))
        thr.arrange(DOWN, buff=0.2).move_to(UP * 0.0)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.6)
            self.until(0.12)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in lat], lag_ratio=0.3), run_time=1.2)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in thr], lag_ratio=0.3), run_time=1.2)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Latency: time for one request", T.NORMAL),
                          ("Throughput: requests per second", T.SUCCESS)],
                   "DNS: how a domain finds its server", 5)
