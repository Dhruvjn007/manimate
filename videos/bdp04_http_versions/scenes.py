"""Backend Dev Playlist #04: HTTP/1.1 vs HTTP/2 vs HTTP/3 (vertical Reel)."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, send, label, heading
from common.reel import Reel, big_text, tag

T.apply(vertical=True)
FILE_COLORS = [T.NORMAL, T.SUCCESS, T.PROGRESS, "#B07CFF"]
X0, X1 = -2.9, 2.9


def frame(color, w=0.36, h=0.3):
    return RoundedRectangle(width=w, height=h, corner_radius=0.05, stroke_width=0, fill_color=color, fill_opacity=0.9)


def flow(y, colors, run=1.6, lag=0.12, x0=X0, x1=X1, h=0.3):
    """Frames sliding along a lane from x0 to x1, one after another."""
    anims = []
    for c in colors:
        f = frame(c, h=h).move_to([x0, y, 0])
        anims.append(Succession(FadeIn(f, run_time=0.05), f.animate(run_time=run, rate_func=linear).move_to([x1, y, 0]),
                                FadeOut(f, run_time=0.05)))
    return LaggedStart(*anims, lag_ratio=lag)


def ends(y):
    p = Client(None).scale(0.6).move_to([-3.25, y, 0])
    s = Server(None).scale(0.45).move_to([3.3, y, 0])
    return VGroup(p, s)


class Hook(Reel):
    def construct(self):
        page = RoundedRectangle(width=4.4, height=4.6, corner_radius=0.2, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                                fill_color=T.PANEL, fill_opacity=1).move_to(UP * 2.4)
        tiles = VGroup(*[Square(0.36, stroke_width=0, fill_color=T.MUTED, fill_opacity=0.25) for _ in range(80)])
        tiles.arrange_in_grid(rows=10, cols=8, buff=0.08).move_to(page)
        n = tag("80 files", T.PROGRESS, 30).next_to(page, DOWN, buff=0.3)
        rnd = random.Random(4)
        order = list(range(80))
        rnd.shuffle(order)
        with self.voiceover("h1"):
            self.play(FadeIn(page), FadeIn(tiles), run_time=0.6)
            self.until(0.3)
            self.play(LaggedStart(*[tiles[i].animate.set_fill(rnd.choice(FILE_COLORS), opacity=0.8)
                                    for i in order[:30]], lag_ratio=0.1), run_time=2.5)
            self.play(FadeIn(n, shift=UP * 0.2), run_time=0.4)
        vs = VGroup(*[tag(t, c, 28) for t, c in (("HTTP/1.1", T.MUTED), ("HTTP/2", T.NORMAL), ("HTTP/3", T.SUCCESS))])
        vs.arrange(RIGHT, buff=0.3).move_to(DOWN * 1.4)
        with self.voiceover("h2"):
            self.play(LaggedStart(*[tiles[i].animate.set_fill(rnd.choice(FILE_COLORS), opacity=0.8)
                                    for i in order[30:]], lag_ratio=0.05), run_time=2.0)
            self.play(LaggedStart(*[FadeIn(v, shift=UP * 0.2) for v in vs], lag_ratio=0.3), run_time=1.0)
        self.clear()


class HTTP1(Reel):
    def construct(self):
        h = heading("HTTP/1.1: one at a time")
        y = 3.2
        e = ends(y)
        lane = Arrow([X0, y, 0], [X1, y, 0], buff=0, color=T.MUTED, stroke_width=T.STROKE,
                     max_tip_length_to_length_ratio=0.04)
        files = VGroup(*[frame(FILE_COLORS[i % 4], 0.5, 0.42) for i in range(6)]).arrange(RIGHT, buff=0.15)
        files.move_to(UP * 2.0 + LEFT * 0.9)
        wl = label("waiting", size=22, color=T.MUTED).next_to(files, RIGHT, buff=0.25)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(e), GrowArrow(lane), run_time=0.7)
            self.play(FadeIn(files), FadeIn(wl), run_time=0.5)
            for _ in range(2):
                self.play(send(lane, T.NORMAL, 0.9), run_time=0.9)
                self.play(send(lane, files[0].get_fill_color(), 0.9, reverse=True), FadeOut(files[0]), run_time=0.9)
                files.remove(files[0])
                self.play(files.animate.shift(LEFT * 0.65), run_time=0.3)
        slow = files[0]
        hol = tag("head-of-line blocking", T.FAILURE, 28).move_to(UP * 0.6)
        with self.voiceover("a2"):
            self.play(slow.animate.set_fill(T.FAILURE).scale(1.3), files[1:].animate.set_opacity(0.3), run_time=0.6)
            self.play(Wiggle(slow), run_time=0.8)
            self.until(0.5)
            self.play(FadeIn(hol, shift=UP * 0.2), run_time=0.5)
        self.clear()
        h2 = heading("Browser trick: 6 connections")
        ys = [3.6 - 0.62 * i for i in range(6)]
        lanes = VGroup(*[Line([X0, yy, 0], [X1, yy, 0], color=T.MUTED, stroke_width=2) for yy in ys])
        qs = VGroup(*[VGroup(*[frame(FILE_COLORS[(i + j) % 4], 0.3, 0.26) for j in range(4)]).arrange(LEFT, buff=0.06)
                      .next_to([X0, yy, 0], LEFT, buff=0.1) for i, yy in enumerate(ys)])
        still = tag("still 80 files in 6 queues", T.PROGRESS, 28).move_to(DOWN * 0.9)
        with self.voiceover("a3"):
            self.play(Write(h2), Create(lanes), FadeIn(qs), run_time=0.8)
            self.play(*[flow(yy, [FILE_COLORS[i % 4]], run=1.2) for i, yy in enumerate(ys)], run_time=1.3)
            self.until(0.55)
            self.play(FadeIn(still, shift=UP * 0.2), run_time=0.5)
            self.play(*[flow(yy, [FILE_COLORS[(i + 1) % 4]], run=1.2) for i, yy in enumerate(ys)], run_time=1.3)
        self.clear()


def pipe(y, h=0.8, color=T.NORMAL, name=None):
    r = RoundedRectangle(width=X1 - X0 - 0.1, height=h, corner_radius=0.2, stroke_color=color, stroke_width=T.STROKE,
                         fill_color=T.PANEL, fill_opacity=0.6).move_to([0, y, 0])
    g = VGroup(r)
    if name:
        g.add(label(name, size=22, color=color).next_to(r, UP, buff=0.1))
    return g


class HTTP2(Reel):
    def construct(self):
        h = heading("HTTP/2: one connection, mixed")
        y = 3.0
        e = ends(y)
        p = pipe(y, name="1 TCP connection")
        mixed = [FILE_COLORS[i % 4] for i in range(14)]
        bars = VGroup(*[Rectangle(width=0.5, height=0.1, stroke_width=0, fill_color=c, fill_opacity=0.9)
                        for c in FILE_COLORS]).arrange(RIGHT, buff=0.3).move_to(UP * 1.2)
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(e), FadeIn(p), run_time=0.7)
            self.until(0.35)
            self.play(flow(y, mixed, run=1.6, lag=0.1), run_time=3.0)
        mux = tag("multiplexing", T.NORMAL, 30).move_to(UP * 0.2)
        comp = tag("headers compressed", T.SUCCESS, 26).move_to(DOWN * 0.8)
        with self.voiceover("b2"):
            self.play(FadeIn(mux, shift=UP * 0.2), flow(y, mixed, run=1.6, lag=0.1), run_time=3.0)
            self.until(0.6)
            self.play(FadeIn(comp, shift=UP * 0.2), run_time=0.5)
        self.clear()


class TCPBlock(Reel):
    def construct(self):
        h = heading("The catch: TCP keeps order")
        y = 3.0
        e = ends(y)
        p = pipe(y, name="1 TCP connection")
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(e), FadeIn(p), run_time=0.7)
            self.play(flow(y, [FILE_COLORS[i % 4] for i in range(10)], run=1.4, lag=0.1), run_time=2.4)
        frames = VGroup(*[frame(FILE_COLORS[i % 4]) for i in range(8)]).arrange(RIGHT, buff=0.22).move_to([-0.6, y, 0])
        lost = frames[-2]
        x = Cross(lost, stroke_color=T.FAILURE, stroke_width=5).scale(1.4)
        wait = tag("every file waits", T.FAILURE, 28).move_to(UP * 1.4)
        with self.voiceover("c2"):
            self.play(FadeIn(frames), run_time=0.4)
            self.until(0.25)
            self.play(lost.animate.set_fill(T.FAILURE), Create(x), run_time=0.5)
            self.play(FadeOut(lost), FadeOut(x), run_time=0.4)
            self.play(*[f.animate.set_fill(opacity=0.3) for f in frames if f is not lost], run_time=0.5)
            self.play(FadeIn(wait, shift=UP * 0.2), run_time=0.5)
        self.clear()


class HTTP3(Reel):
    def construct(self):
        h = heading("HTTP/3: QUIC over UDP")
        ys = [3.5, 3.0, 2.5, 2.0]
        box = RoundedRectangle(width=X1 - X0 - 0.1, height=2.3, corner_radius=0.2, stroke_color=T.SUCCESS,
                               stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=0.5).move_to(UP * 2.75)
        name = label("1 QUIC connection", size=22, color=T.SUCCESS).next_to(box, UP, buff=0.1)
        lanes = VGroup(*[DashedLine([X0, yy, 0], [X1, yy, 0], color=T.MUTED, stroke_width=1.5) for yy in ys])
        e = ends(2.75)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(e), FadeIn(box), FadeIn(name), run_time=0.7)
            self.until(0.4)
            self.play(Create(lanes), run_time=0.5)
            self.play(*[flow(yy, [c] * 4, run=1.3, lag=0.25) for yy, c in zip(ys, FILE_COLORS)], run_time=2.4)
        stuck = frame(FILE_COLORS[1]).move_to([0, ys[1], 0])
        x = Cross(stuck, stroke_color=T.FAILURE, stroke_width=5).scale(1.4)
        only = tag("only this file waits", T.FAILURE, 26).move_to(UP * 0.9)
        with self.voiceover("d2"):
            self.play(FadeIn(stuck), run_time=0.2)
            self.play(stuck.animate.set_fill(T.FAILURE), Create(x), FadeIn(only), run_time=0.5)
            self.play(*[flow(yy, [c] * 4, run=1.3, lag=0.25) for yy, c in zip(ys, FILE_COLORS) if yy != ys[1]],
                      run_time=2.4)
        self.play(FadeOut(stuck), FadeOut(x), FadeOut(only), run_time=0.3)
        hs = tag("handshake: 1 round trip", T.SUCCESS, 26).move_to(UP * 0.9)
        net = VGroup(tag("Wi-Fi", T.NORMAL, 26), Arrow(LEFT * 0.4, RIGHT * 0.4, color=T.MUTED, buff=0,
                                                         max_tip_length_to_length_ratio=0.4),
                     tag("4G", T.PROGRESS, 26)).arrange(RIGHT, buff=0.2).move_to(DOWN * 0.2)
        keep = label("connection survives", size=26, color=T.SUCCESS).next_to(net, DOWN, buff=0.25)
        with self.voiceover("d3"):
            self.play(FadeIn(hs, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(net), run_time=0.6)
            self.play(FadeIn(keep), *[flow(yy, [c] * 2, run=1.0, lag=0.3) for yy, c in zip(ys, FILE_COLORS)],
                      run_time=1.6)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Always HTTP/3? Not quite")
        y1, y2 = 3.3, 2.2
        wall = Rectangle(width=0.35, height=2.0, stroke_color=T.FAILURE, stroke_width=T.STROKE, fill_color=T.FAILURE,
                         fill_opacity=0.35).move_to(UP * 2.75 + RIGHT * 0.6)
        wl = label("firewall", size=22, color=T.FAILURE).next_to(wall, UP, buff=0.1)
        a1 = Arrow([X0, y1, 0], [X1, y1, 0], buff=0, color=T.MUTED, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.04)
        a2 = Arrow([X0, y2, 0], [X1, y2, 0], buff=0, color=T.MUTED, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.04)
        l1 = label("HTTP/3 (UDP)", size=22, color=T.FAILURE).next_to(a1, UP, buff=0.05).shift(LEFT * 1.6)
        l2 = label("fallback: HTTP/2", size=22, color=T.SUCCESS).next_to(a2, DOWN, buff=0.08).shift(LEFT * 1.4)
        e = VGroup(Client(None).scale(0.6).move_to([-3.25, 2.75, 0]), Server(None).scale(0.45).move_to([3.3, 2.75, 0]))
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(e), run_time=0.6)
            self.play(FadeIn(wall), FadeIn(wl), GrowArrow(a1), FadeIn(l1), run_time=0.6)
            self.until(0.3)
            self.play(send(a1, T.PROGRESS, 1.2, lost_at=0.55), run_time=1.2)
            self.until(0.65)
            self.play(GrowArrow(a2), FadeIn(l2), wall.animate.stretch_to_fit_height(0.9).shift(UP * 0.55), run_time=0.6)
            self.play(send(a2, T.SUCCESS, 1.0), run_time=1.0)
        dc = VGroup(Server(None).scale(0.6), Server(None).scale(0.6)).arrange(RIGHT, buff=2.2).move_to(UP * 0.3)
        link = Line(dc[0].body.get_right(), dc[1].body.get_left(), color=T.NORMAL, stroke_width=T.STROKE)
        dl = label("inside a data centre: HTTP/2", size=24, color=T.NORMAL).next_to(dc, DOWN, buff=0.2)
        cfg = tag("a CDN / load balancer setting", T.PROGRESS, 26).move_to(DOWN * 1.5)
        with self.voiceover("w2"):
            self.play(FadeIn(dc), Create(link), FadeIn(dl), run_time=0.7)
            self.until(0.55)
            self.play(FadeIn(cfg, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("1.1: one at a time", T.MUTED), ("2: mixed on one connection", T.NORMAL),
                          ("3: no TCP blocking", T.SUCCESS)], "Stateless vs stateful", 5)
