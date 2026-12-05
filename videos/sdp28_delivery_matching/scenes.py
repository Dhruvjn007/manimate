"""System Design Playlist #28: Delivery matching (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import random
from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Cache, send, label, heading
from common.reel import Reel, Table, varrow, big_text, tag

T.apply(vertical=True)

N, CELL = 6, 1.0
ORIGIN_ = UP * 2.0


def cell_center(r, c):
    return ORIGIN_ + np.array([(c - (N - 1) / 2) * CELL, ((N - 1) / 2 - r) * CELL, 0])


def grid():
    return VGroup(*[Square(CELL, stroke_color=T.MUTED, stroke_width=1, stroke_opacity=0.6).move_to(cell_center(r, c))
                    for r in range(N) for c in range(N)])


def riders(n=26, seed=3):
    rnd = random.Random(seed)
    pts = []
    for _ in range(n):
        pts.append((rnd.uniform(-0.48, 0.48) * N * CELL, rnd.uniform(-0.48, 0.48) * N * CELL))
    return VGroup(*[Dot(ORIGIN_ + np.array([x, y, 0]), radius=0.08, color=T.NORMAL) for x, y in pts])


def restaurant(r=2, c=3):
    return Star(n=5, outer_radius=0.22, inner_radius=0.1, fill_color=T.PROGRESS, fill_opacity=1,
                stroke_width=0).move_to(cell_center(r, c) + np.array([0.15, -0.1, 0]))


class Hook(Reel):
    def construct(self):
        order = tag("Order placed: Biryani", T.SUCCESS, 28).move_to(UP * 4.0)
        rider = tag("Rider assigned in 8 s", T.PROGRESS, 28).move_to(UP * 2.8)
        bike = Dot(radius=0.15, color=T.PROGRESS).move_to(UP * 1.4 + LEFT * 2.5)
        path = Line(UP * 1.4 + LEFT * 2.5, UP * 1.4 + RIGHT * 2.5, color=T.MUTED, stroke_width=2)
        home = tag("You", T.NORMAL, 24).next_to(path, RIGHT, buff=0.1)
        if home.get_right()[0] > 3.6:
            home.shift(LEFT * (home.get_right()[0] - 3.55))
            path.put_start_and_end_on(path.get_start(), home.get_left() + LEFT * 0.1)
        with self.voiceover("h1"):
            self.play(FadeIn(order), run_time=0.5)
            self.until(0.2)
            self.play(FadeIn(rider), run_time=0.5)
            self.play(Create(path), FadeIn(bike), FadeIn(home), run_time=0.5)
            self.play(bike.animate.move_to(path.point_from_proportion(0.6)), run_time=2.0, rate_func=linear)
            self.until(0.75)
            q = big_text("Which rider, and how?", T.PROGRESS, 32).move_to(DOWN * 0.3)
            self.play(Write(q), run_time=0.7)
        self.clear()


class Location(Reel):
    def construct(self):
        h = heading("Requirements")
        reqs = VGroup(*[tag(t, T.NORMAL, 26) for t in ("Match a nearby rider, fast", "Track riders live",
                                                      "Lakhs of orders at dinner")])
        reqs.arrange(DOWN, buff=0.2).move_to(UP * 3.3)
        with self.voiceover("q1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.1, 0.45, 0.65)):
                self.until(frac)
                self.play(FadeIn(reqs[i], shift=UP * 0.2), run_time=0.4)

        rs = VGroup(*[Client(None).scale(0.6) for _ in range(5)]).arrange(RIGHT, buff=0.35).move_to(UP * 3.0)
        store = Cache(None).scale(1.2).move_to(UP * 0.5)
        store.name_label = label("In-memory store", size=26).next_to(store.body, DOWN, buff=0.15)
        store.add(store.name_label)
        ups = VGroup(*[varrow(r, store, start=r.body.get_bottom(), end=store.body.get_top()) for r in rs])
        gps = label("GPS every few seconds", size=22, color=T.PROGRESS).next_to(rs, UP, buff=0.12)
        with self.voiceover("l1"):
            self.play(FadeOut(reqs), FadeOut(h), run_time=0.4)
            self.play(FadeIn(rs), FadeIn(gps), run_time=0.5)
            self.play(*[GrowArrow(u) for u in ups], FadeIn(store), run_time=0.6)
            for _ in range(3):
                self.play(*[send(u, T.PROGRESS, run_time=0.6, scale=0.7) for u in ups])
        self.clear()


class Grid(Reel):
    def construct(self):
        g = grid()
        rd = riders()
        star = restaurant()
        with self.voiceover("g1"):
            self.play(FadeIn(rd, lag_ratio=0.02), run_time=0.8)
            self.play(FadeIn(star, scale=0.5), run_time=0.4)
            self.until(0.4)
            self.play(Create(g), run_time=1.2)
            lab = tag("Geohash / H3 cells", T.MUTED, 24).move_to(DOWN * 1.45)
            self.play(FadeIn(lab), run_time=0.4)

        nb = VGroup(*[Square(CELL, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.15).move_to(cell_center(r, c))
                      for r in range(1, 4) for c in range(2, 5)])
        border = SurroundingRectangle(nb, color=T.SUCCESS, buff=0, stroke_width=3)
        with self.voiceover("g2"):
            self.until(0.35)  # "look in the restaurant's cell and its neighbours"
            self.play(FadeIn(nb), Create(border), run_time=0.7)
            lo = nb.get_corner(DL)
            hi = nb.get_corner(UR)
            inside = [d for d in rd if lo[0] < d.get_x() < hi[0] and lo[1] < d.get_y() < hi[1]]
            outside = [d for d in rd if d not in inside]
            self.play(*[d.animate.set_color(T.SUCCESS).scale(1.4) for d in inside],
                      *[d.animate.set_opacity(0.25) for d in outside], run_time=0.7)
            tiny = tag(f"Only {len(inside)} riders to check", T.SUCCESS, 26).move_to(DOWN * 1.45)
            self.play(FadeOut(lab), FadeIn(tiny), run_time=0.4)
        self.clear()


class Match(Reel):
    def construct(self):
        h = heading("Pick the best rider")
        t = Table(["rider", "distance", "status", "score"],
                  [["A", "0.4 km", "busy", "61"], ["B", "0.9 km", "free", "88"], ["C", "0.6 km", "free", "79"]],
                  col_w=[1.1, 1.6, 1.4, 1.2], size=24).scale(1.2).move_to(UP * 3.0)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(t.rows[0]), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in t.rows[1:]], lag_ratio=0.3), run_time=1.0)
            self.until(0.3)  # "not just the closest"
            self.play(t.highlight(1, T.FAILURE, 0.25), run_time=0.5)
            self.until(0.7)
            food = tag("Food ready in 12 min", T.PROGRESS, 24).move_to(UP * 1.2)
            self.play(FadeIn(food), run_time=0.5)
        with self.voiceover("m2"):
            self.play(t.highlight(2, T.SUCCESS, 0.3), run_time=0.6)
            timed = label("arrives right when food is ready", size=22, color=T.SUCCESS).next_to(food, DOWN, buff=0.15)
            self.play(FadeIn(timed), run_time=0.5)

        offer_b = tag("Offer → B", T.SUCCESS, 26).move_to(DOWN * 0.3)
        with self.voiceover("a1"):
            self.play(FadeOut(timed), FadeIn(offer_b), run_time=0.5)
            self.until(0.35)  # "if they decline"
            no = tag("B: no reply in 10 s", T.FAILURE, 24).move_to(DOWN * 1.05)
            self.play(FadeIn(no), offer_b.animate.set_opacity(0.4), run_time=0.5)
            self.until(0.65)
            offer_c = tag("Offer → C: accepted", T.SUCCESS, 26).move_to(DOWN * 1.75)
            self.play(t.highlight(3, T.SUCCESS, 0.3), FadeIn(offer_c), run_time=0.6)
        self.clear()


class Track(Reel):
    def construct(self):
        g = grid().set_stroke(opacity=0.3)
        star = restaurant(1, 1)
        home = Square(0.4, stroke_color=T.NORMAL, stroke_width=3, fill_color=T.NORMAL, fill_opacity=0.3)
        home.move_to(cell_center(4, 4))
        bike = Dot(radius=0.14, color=T.PROGRESS).move_to(star.get_center())
        path = VMobject(stroke_color=T.PROGRESS, stroke_width=3, stroke_opacity=0.6).set_points_as_corners(
            [star.get_center(), cell_center(1, 3), cell_center(3, 3), cell_center(4, 4)])
        with self.voiceover("t1"):
            self.play(FadeIn(g), FadeIn(star), FadeIn(home), FadeIn(bike), run_time=0.6)
            ws = tag("Live location over WebSocket", T.SUCCESS, 24).move_to(DOWN * 1.45)
            self.play(FadeIn(ws), Create(path), run_time=0.8)
            self.play(MoveAlongPath(bike, path), run_time=3.0, rate_func=linear)
            self.play(Flash(home, color=T.SUCCESS), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Live GPS → fast store", T.PROGRESS), ("Grid → nearby riders", T.SUCCESS),
                          ("Score, offer, timeout", T.NORMAL), ("Live tracking", T.MUTED)],
                   "YouTube / Hotstar streaming", 29)
