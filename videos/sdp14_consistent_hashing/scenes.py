"""System Design Playlist #14: Consistent hashing (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math
from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Reel, big_text, tag

T.apply(vertical=True)

COLORS = [T.NORMAL, T.SUCCESS, T.PROGRESS, T.FAILURE, "#B07CFF"]
CENTER = UP * 1.9
R = 2.1


def on_ring(deg, r=R):
    a = math.radians(deg)
    return CENTER + np.array([r * math.cos(a), r * math.sin(a), 0])


def owner(key_deg, servers):
    """Walk clockwise (decreasing angle) from the key; first server met owns it."""
    best, best_d = None, 999
    for name, deg in servers.items():
        d = (key_deg - deg) % 360
        if d < best_d:
            best, best_d = name, d
    return best


def server_dot(name, deg, color):
    d = Dot(on_ring(deg), radius=0.17, color=color)
    t = label(name, size=26, color=color).move_to(on_ring(deg, R + 0.5))
    g = VGroup(d, t)
    g.dot = d
    return g


KEYS = [20, 55, 100, 140, 175, 215, 250, 290, 330]


def key_sq(deg, color=T.FG):
    return Square(0.2, stroke_width=0, fill_color=color, fill_opacity=1).rotate(math.radians(deg)).move_to(on_ring(deg))


class Hook(Reel):
    def construct(self):
        servers = VGroup(*[VGroup(RoundedRectangle(width=1.2, height=0.6, corner_radius=0.08, stroke_color=COLORS[i],
                                                   stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1),
                                  label(f"S{i}", size=24, color=COLORS[i])) for i in range(4)]).arrange(RIGHT, buff=0.35)
        for s in servers:
            s[1].move_to(s[0])
        servers.move_to(UP * 4.0)
        keys = list(range(1, 9))
        hashes = [17, 42, 8, 33, 26, 51, 14, 39]
        chips = VGroup(*[label(f"k{k}", size=26) for k in keys]).arrange_in_grid(rows=2, cols=4, buff=(0.7, 0.3))
        chips.move_to(UP * 1.9)
        formula = tag("server = hash(key) % 4", T.MUTED, 26).move_to(UP * 0.4)
        with self.voiceover("h1"):
            self.play(FadeIn(servers), FadeIn(chips), run_time=0.7)
            self.until(0.3)
            self.play(FadeIn(formula), run_time=0.4)
            self.play(*[c.animate.set_color(COLORS[h % 4]) for c, h in zip(chips, hashes)], run_time=0.8)

        with self.voiceover("h2"):
            s4 = VGroup(RoundedRectangle(width=1.2, height=0.6, corner_radius=0.08, stroke_color=COLORS[4],
                                         stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1),
                        label("S4", size=24, color=COLORS[4]))
            s4[1].move_to(s4[0])
            row = VGroup(*[s.copy() for s in servers], s4).arrange(RIGHT, buff=0.2).move_to(UP * 4.0)
            self.play(ReplacementTransform(servers, row), run_time=0.6)
            f5 = tag("server = hash(key) % 5", T.PROGRESS, 26).move_to(formula)
            self.play(ReplacementTransform(formula, f5), run_time=0.5)
            moved = [h % 4 != h % 5 for h in hashes]
            self.play(*[c.animate.set_color(COLORS[h % 5]) for c, h in zip(chips, hashes)], run_time=0.8)
            self.play(*[Flash(c, color=T.FAILURE, flash_radius=0.35) for c, m in zip(chips, moved) if m], run_time=0.7)
            self.until(0.6)
            bad = big_text(f"{sum(moved)} of 8 keys moved!", T.FAILURE, 34).move_to(DOWN * 0.8)
            self.play(FadeIn(bad, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Ring(Reel):
    def construct(self):
        ring = Circle(radius=R, stroke_color=T.MUTED, stroke_width=4).move_to(CENTER)
        servers = {"A": 80, "B": 200, "C": 320}
        dots = {n: server_dot(n, d, COLORS[i]) for i, (n, d) in enumerate(servers.items())}
        with self.voiceover("r1"):
            self.play(Create(ring), run_time=1.0)
            cw = Arrow(on_ring(60, R + 0.3), on_ring(20, R + 0.3), buff=0, color=T.MUTED, stroke_width=3,
                       path_arc=-0.6, max_tip_length_to_length_ratio=0.4)
            self.play(Create(cw), run_time=0.4)
        with self.voiceover("r2"):
            for n in servers:
                self.play(FadeIn(dots[n], scale=0.5), run_time=0.45)
            hs = tag("position = hash(\"server A\")", T.MUTED, 24).move_to(DOWN * 1.0)
            self.play(FadeIn(hs), run_time=0.4)

        keys = VGroup(*[key_sq(k) for k in KEYS])
        with self.voiceover("r3"):
            self.play(FadeOut(hs), LaggedStart(*[FadeIn(k, scale=0.5) for k in keys], lag_ratio=0.08), run_time=1.0)
            self.until(0.4)  # "walk clockwise"
            k = KEYS[2]
            own = owner(k, servers)
            arc = Arc(radius=R + 0.25, start_angle=math.radians(k), angle=-math.radians((k - servers[own]) % 360),
                      arc_center=CENTER, stroke_color=T.PROGRESS, stroke_width=5)
            self.play(Create(arc), run_time=0.8)
            self.play(keys[2].animate.set_fill(COLORS[list(servers).index(own)]), run_time=0.3)
            self.play(FadeOut(arc), run_time=0.2)
            self.play(*[sq.animate.set_fill(COLORS[list(servers).index(owner(kd, servers))])
                        for sq, kd in zip(keys, KEYS)], run_time=0.8)
        self.wait(0.2)


class AddRemove(Reel):
    def construct(self):
        ring = Circle(radius=R, stroke_color=T.MUTED, stroke_width=4).move_to(CENTER)
        servers = {"A": 80, "B": 200, "C": 320}
        dots = {n: server_dot(n, d, COLORS[i]) for i, (n, d) in enumerate(servers.items())}
        names = list(servers)
        keys = VGroup(*[key_sq(k, COLORS[names.index(owner(k, servers))]) for k in KEYS])
        self.add(ring, *dots.values(), keys)

        with self.voiceover("a1"):
            servers2 = dict(servers, D=150)
            d_dot = server_dot("D", 150, COLORS[3])
            self.play(FadeIn(d_dot, scale=0.5), run_time=0.6)
            self.until(0.3)
            changed = [i for i, k in enumerate(KEYS) if owner(k, servers) != owner(k, servers2)]
            self.play(*[keys[i].animate.set_fill(COLORS[3]).scale(1.4) for i in changed], run_time=0.7)
            self.play(*[keys[i].animate.scale(1 / 1.4) for i in changed], run_time=0.3)
            self.until(0.65)
            ok = tag(f"Only {len(changed)} of {len(KEYS)} keys moved", T.SUCCESS, 28).move_to(DOWN * 1.0)
            self.play(FadeIn(ok, shift=UP * 0.2), run_time=0.5)

        with self.voiceover("a2"):
            servers3 = {"A": 80, "C": 320, "D": 150}
            self.play(FadeOut(ok), dots["B"].animate.set_opacity(0.2), run_time=0.6)
            names3 = ["A", "B", "C", "D"]
            moved = [i for i, k in enumerate(KEYS) if owner(k, servers2) != owner(k, servers3)]
            self.play(*[keys[i].animate.set_fill(COLORS[names3.index(owner(KEYS[i], servers3))]) for i in moved],
                      run_time=0.8)
            msg = tag("Only B's keys move", T.SUCCESS, 28).move_to(DOWN * 1.0)
            self.play(FadeIn(msg), run_time=0.4)
        self.clear()


class Virtual(Reel):
    def construct(self):
        ring = Circle(radius=R, stroke_color=T.MUTED, stroke_width=4).move_to(CENTER)
        uneven = {"A": 80, "B": 110, "C": 130}
        dots = VGroup(*[server_dot(n, d, COLORS[i]) for i, (n, d) in enumerate(uneven.items())])
        arcA = Arc(radius=R, start_angle=math.radians(130), angle=math.radians(310), arc_center=CENTER,
                   stroke_color=COLORS[2], stroke_width=8)
        with self.voiceover("v1"):
            self.play(Create(ring), FadeIn(dots), run_time=0.7)
            self.until(0.2)  # "the gaps are uneven"
            self.play(Create(arcA), run_time=0.8)
            much = tag("C owns most keys", T.FAILURE, 26).move_to(DOWN * 1.0)
            self.play(FadeIn(much), run_time=0.4)
            self.until(0.55)  # "virtual nodes"
            vnodes = VGroup()
            for i, base in enumerate((80, 110, 130)):
                for off in (0, 120, 240):
                    if off:
                        vnodes.add(Dot(on_ring(base + off + 10 * i), radius=0.13, color=COLORS[i]))
            self.play(FadeOut(arcA), FadeOut(much), LaggedStart(*[FadeIn(v, scale=0.5) for v in vnodes], lag_ratio=0.1),
                      run_time=1.2)
            even = tag("Virtual nodes: even spread", T.SUCCESS, 26).move_to(DOWN * 1.0)
            self.play(FadeIn(even), run_time=0.4)
        self.clear()


class Uses(Reel):
    def construct(self):
        h = heading("Where it's used")
        uses = VGroup(*[tag(t, c, 28) for t, c in (("Cassandra, DynamoDB", T.NORMAL), ("CDNs", T.PROGRESS),
                                                  ("Sticky load balancers", T.SUCCESS))])
        uses.arrange(DOWN, buff=0.35).move_to(UP * 2.6)
        with self.voiceover("u1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.2, 0.55, 0.7)):
                self.until(frac)
                self.play(FadeIn(uses[i], shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Servers + keys on a ring", T.NORMAL), ("Walk clockwise to the owner", T.PROGRESS),
                          ("Changes move few keys", T.SUCCESS)],
                   "Part 3: REST vs GraphQL vs gRPC", 15)
