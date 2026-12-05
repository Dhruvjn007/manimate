"""System Design Playlist #32: Design Uber/Ola ride matching (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math
import random
from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Cache, Queue, Step, send, label, heading
from common.reel import Reel, Table, Meter, varrow, big_text, tag

T.apply(vertical=True)

R = 0.48
COLS, ROWS = 7, 6
CENTER = UP * 2.2


def hex_pos(c, r):
    x = (c - (COLS - 1) / 2) * 1.5 * R
    y = ((ROWS - 1) / 2 - r) * math.sqrt(3) * R - (math.sqrt(3) * R / 2 if c % 2 else 0)
    return CENTER + np.array([x, y, 0])


def hexgrid():
    cells = {}
    for c in range(COLS):
        for r in range(ROWS):
            cells[(c, r)] = RegularPolygon(6, radius=R * 0.97, stroke_color=T.MUTED, stroke_width=1.2,
                                           stroke_opacity=0.7).move_to(hex_pos(c, r))
    g = VGroup(*cells.values())
    g.cells = cells
    return g


def neighbours(c, r):
    if c % 2 == 0:
        d = [(0, -1), (0, 1), (-1, -1), (-1, 0), (1, -1), (1, 0)]
    else:
        d = [(0, -1), (0, 1), (-1, 0), (-1, 1), (1, 0), (1, 1)]
    return [(c + dc, r + dr) for dc, dr in d if 0 <= c + dc < COLS and 0 <= r + dr < ROWS]


def drivers(seed=5, n=22):
    rnd = random.Random(seed)
    w, h = COLS * 1.5 * R, ROWS * math.sqrt(3) * R
    return VGroup(*[Dot(CENTER + np.array([rnd.uniform(-0.45, 0.45) * w, rnd.uniform(-0.45, 0.45) * h, 0]),
                        radius=0.08, color=T.PROGRESS) for _ in range(n)])


class Hook(Reel):
    def construct(self):
        req = tag("Book cab: Andheri → Airport", T.NORMAL, 26).move_to(UP * 4.0)
        acc = tag("Driver 2 min away accepted", T.SUCCESS, 26).move_to(UP * 3.0)
        fare = tag("Fare: ₹348, fixed", T.PROGRESS, 26).move_to(UP * 2.0)
        with self.voiceover("h1"):
            self.play(FadeIn(req), run_time=0.5)
            self.until(0.25)
            self.play(FadeIn(acc, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(fare, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            q = big_text("Let's design the matching", T.SUCCESS, 30).move_to(UP * 0.4)
            self.play(Write(q), run_time=0.7)
        self.clear()


class Drivers(Reel):
    def construct(self):
        cars = VGroup(*[Client(None).scale(0.5) for _ in range(5)]).arrange(RIGHT, buff=0.35).move_to(UP * 3.9)
        every = label("location every 4 s", size=22, color=T.PROGRESS).next_to(cars, UP, buff=0.1)
        geo = Cache(None).scale(1.2).move_to(UP * 1.7)
        geo.name_label = label("In-memory geo index", size=24).next_to(geo.body, DOWN, buff=0.12)
        geo.add(geo.name_label)
        ups = VGroup(*[varrow(c, geo, start=c.body.get_bottom(), end=geo.body.get_top()) for c in cars])
        with self.voiceover("d1"):
            self.play(FadeIn(cars), FadeIn(every), run_time=0.5)
            self.play(FadeIn(geo), *[GrowArrow(u) for u in ups], run_time=0.6)
            for _ in range(3):
                self.play(*[send(u, T.PROGRESS, run_time=0.6, scale=0.7) for u in ups])
            lakhs = tag("lakhs of updates / minute", T.PROGRESS, 24).move_to(DOWN * 0.4)
            self.play(FadeIn(lakhs), run_time=0.4)
        self.clear(run_time=0.4)
        g = hexgrid()
        d = drivers()
        with self.voiceover("d2"):
            self.play(Create(g), run_time=1.2)
            self.play(FadeIn(d, lag_ratio=0.03), run_time=0.8)
            lab = tag("Hexagon cells", T.MUTED, 24).move_to(DOWN * 1.4)
            self.play(FadeIn(lab), run_time=0.4)
        self.wait(0.2)


class Match(Reel):
    def construct(self):
        g = hexgrid()
        d = drivers()
        self.add(g, d)
        you_cell = (3, 2)
        you = Dot(hex_pos(*you_cell), radius=0.14, color=T.NORMAL)
        you_l = label("You", size=22, color=T.NORMAL).next_to(you, UP, buff=0.05)
        ring = [you_cell] + neighbours(*you_cell)
        hl = VGroup(*[g.cells[c].copy().set_fill(T.SUCCESS, opacity=0.15).set_stroke(T.SUCCESS, 2) for c in ring])
        with self.voiceover("m1"):
            self.play(FadeIn(you, scale=0.5), FadeIn(you_l), run_time=0.5)
            self.until(0.2)
            self.play(FadeIn(hl), run_time=0.7)
            near = [x for x in d if any(np.linalg.norm(x.get_center() - hex_pos(*c)) < R for c in ring)]
            far = [x for x in d if x not in near]
            self.play(*[x.animate.set_opacity(0.2) for x in far], *[x.animate.scale(1.4) for x in near], run_time=0.6)
            self.until(0.55)  # "estimates time to reach you"
            eta = Table(["driver", "straight", "by road"], [["K", "0.5 km", "7 min"], ["M", "0.9 km", "2 min"]],
                        col_w=[1.3, 1.6, 1.6], size=24).move_to(DOWN * 1.4)
            self.play(FadeIn(eta), run_time=0.6)
            self.play(eta.highlight(2, T.SUCCESS), run_time=0.5)
        with self.voiceover("m2"):
            self.play(FadeOut(eta), run_time=0.3)
            offer = tag("Request → M", T.SUCCESS, 26).move_to(DOWN * 0.75)
            self.play(FadeIn(offer), run_time=0.4)
            self.until(0.35)
            nxt = label("declines? → next best", size=24, color=T.PROGRESS).next_to(offer, DOWN, buff=0.15)
            self.play(FadeIn(nxt), run_time=0.4)
            self.until(0.65)
            lock = tag("1 driver ↔ 1 request at a time", T.NORMAL, 24).next_to(nxt, DOWN, buff=0.15)
            self.play(FadeIn(lock), run_time=0.4)
        self.clear()


class Pricing(Reel):
    def construct(self):
        g = hexgrid()
        d = drivers()
        self.add(g, d)
        hot = [(2, 3), (3, 3), (2, 4)]
        with self.voiceover("p1"):
            dem = Meter("Riders", width=2.6, frac=0.4, color=T.NORMAL)
            sup = Meter("Drivers", width=2.6, frac=0.6, color=T.PROGRESS)
            ms = VGroup(dem, sup).arrange(DOWN, buff=0.2, aligned_edge=RIGHT).move_to(DOWN * 1.15 + RIGHT * 0.4)
            self.play(FadeIn(ms), *[g.cells[c].animate.set_stroke(T.NORMAL, 3) for c in hot], run_time=0.7)
        with self.voiceover("p2"):
            rain = tag("Rain at 6 PM", T.NORMAL, 24).move_to(UP * 4.6)
            self.play(FadeIn(rain), dem.set(0.95), sup.set(0.2), run_time=0.9)
            self.play(*[g.cells[c].animate.set_fill(T.FAILURE, opacity=0.35).set_stroke(T.FAILURE, 3) for c in hot],
                      run_time=0.6)
            surge = tag("Surge 1.6x", T.FAILURE, 28).move_to(hex_pos(2, 3) + LEFT * 1.6)
            self.play(FadeIn(surge), run_time=0.4)
            self.until(0.6)  # "nudges more drivers"
            far = [x for x in d if x.get_x() > 1.0][:5]
            self.play(*[x.animate.move_to(hex_pos(2, 3) + np.array([0.15 * (i - 2), 0.12 * (i % 2), 0]))
                        for i, x in enumerate(far)], sup.set(0.55), run_time=1.2)
        self.clear()


class Trip(Reel):
    def construct(self):
        from common.components import Queue as Q
        rider = Client("Rider").scale(0.75).move_to(UP * 4.1 + LEFT * 2.2)
        driver = Client("Driver").scale(0.75).move_to(UP * 4.1 + RIGHT * 2.2)
        srv = Server(None).scale(0.7).move_to(UP * 4.1)
        w1 = Line(rider.body.get_right(), srv.body.get_left(), buff=0.1, color=T.SUCCESS, stroke_width=4)
        w2 = Line(srv.body.get_right(), driver.body.get_left(), buff=0.1, color=T.SUCCESS, stroke_width=4)
        q = Q(6, None).scale(1.1).move_to(UP * 2.2)
        q_l = label("trip events", size=22, color=T.MUTED).next_to(q, UP, buff=0.08)
        cons = VGroup(*[Step(n, width=1.9, height=0.6, size=22, color=T.SUCCESS) for n in ("Billing", "Receipts",
                                                                                         "Analytics")])
        cons.arrange(RIGHT, buff=0.2).move_to(UP * 0.5)
        arrows = VGroup(*[varrow(q, c, start=q.get_bottom(), end=c.get_top()) for c in cons])
        with self.voiceover("t1"):
            self.play(FadeIn(rider), FadeIn(driver), FadeIn(srv), Create(w1), Create(w2), run_time=0.7)
            self.play(send(w2, T.SUCCESS, run_time=0.5, reverse=True), send(w1, T.SUCCESS, run_time=0.5, reverse=True))
            self.until(0.4)  # "every trip event"
            self.play(FadeIn(q), FadeIn(q_l), run_time=0.4)
            for ev in ("start", "end", "paid"):
                self.play(q.push(T.PROGRESS), run_time=0.3)
            self.play(FadeIn(cons), *[GrowArrow(a) for a in arrows], run_time=0.6)
            self.play(*[send(a, T.SUCCESS, run_time=0.6) for a in arrows])
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Live locations → geo index", T.PROGRESS), ("Hexagon cells", T.MUTED),
                          ("Match by real arrival time", T.SUCCESS), ("Surge per cell", T.FAILURE)],
                   "Google search autocomplete", 33)
