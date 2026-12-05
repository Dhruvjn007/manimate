"""System Design Playlist #12: Sharding (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Database, send, label, heading, text_panel
from common.reel import Reel, Meter, Table, varrow, big_text, tag

T.apply(vertical=True)


def shard(name, color=T.NORMAL, scale=0.75):
    d = Database(None, color=color).scale(scale)
    d.name_label = label(name, size=24, color=color).next_to(d.body, DOWN, buff=0.12)
    d.add(d.name_label)
    return d


def shard_row(n=3, y=0.6, names=None):
    names = names or [f"Shard {i + 1}" for i in range(n)]
    return VGroup(*[shard(nm) for nm in names]).arrange(RIGHT, buff=0.6).move_to(UP * y)


class Hook(Reel):
    def construct(self):
        d = Database("One machine").scale(1.4).move_to(UP * 3.1)
        rows = tag("50 crore rows", T.PROGRESS, 30).move_to(UP * 0.85)
        disk = Meter("Storage", width=3.0, frac=0.5)
        writes = Meter("Writes", width=3.0, frac=0.5)
        ms = VGroup(disk, writes).arrange(DOWN, buff=0.3, aligned_edge=RIGHT).move_to(DOWN * 0.75 + RIGHT * 0.5)
        with self.voiceover("h1"):
            self.play(FadeIn(d), FadeIn(rows), run_time=0.7)
            self.play(FadeIn(ms), run_time=0.4)
            self.until(0.5)
            self.play(disk.set(1.0), writes.set(1.0), run_time=1.4)
            self.play(Wiggle(d), run_time=0.7)
        self.clear()


class Library(Reel):
    def construct(self):
        h = heading("Think: a full library")

        def building(name, color):
            b = VGroup(Polygon([-1.2, 0.6, 0], [0, 1.2, 0], [1.2, 0.6, 0], stroke_color=color, stroke_width=T.STROKE),
                       Rectangle(width=2.4, height=1.6, stroke_color=color, stroke_width=T.STROKE,
                                 fill_color=T.PANEL, fill_opacity=1).shift(DOWN * 0.2))
            t = label(name, size=28, color=color).move_to(b[1])
            return VGroup(b, t)

        one = building("A to Z", T.FAILURE).move_to(UP * 2.4)
        a_m = building("A to M", T.SUCCESS).move_to(UP * 1.6 + LEFT * 1.8)
        n_z = building("N to Z", T.SUCCESS).move_to(UP * 1.6 + RIGHT * 1.8)
        full = label("no space left", size=24, color=T.FAILURE).next_to(one, DOWN, buff=0.2)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(one), FadeIn(full), run_time=0.7)
            self.until(0.4)  # "You open a second building"
            self.play(FadeOut(full), ReplacementTransform(one, a_m), FadeIn(n_z, shift=LEFT * 0.3), run_time=0.9)
            self.until(0.65)
            self.play(Circumscribe(a_m, color=T.SUCCESS), run_time=0.6)
            self.play(Circumscribe(n_z, color=T.SUCCESS), run_time=0.6)
        self.clear()


class Split(Reel):
    def construct(self):
        rows = [[i, n] for i, n in ((1, "Asha"), (2, "Ravi"), (3, "Meera"), (4, "Kabir"), (5, "Zoya"), (6, "Dev"))]
        big = Table(["user_id", "name"], rows, col_w=[1.4, 1.6], size=24).move_to(UP * 3.0)
        shards = VGroup(*[shard(f"Shard {i + 1}") for i in range(3)]).arrange(RIGHT, buff=1.0).move_to(DOWN * 0.3)
        with self.voiceover("r1"):
            self.play(FadeIn(big), run_time=0.6)
            self.until(0.35)
            self.play(FadeIn(shards), run_time=0.5)
            anims = []
            for i, s in enumerate(shards):
                names = VGroup(*[label(f"{rows[2 * i + k][0]} {rows[2 * i + k][1]}", size=26)
                                 for k in range(2)]).arrange(DOWN, buff=0.12).next_to(s.body, UP, buff=0.2)
                anims += [ReplacementTransform(big.rows[1 + 2 * i + k], names[k]) for k in range(2)]
            self.play(*anims, FadeOut(big.rows[0]), run_time=1.2)

        key = tag("Shard key: user_id", T.PROGRESS, 28).move_to(UP * 3.9)
        with self.voiceover("r2"):
            self.play(FadeIn(key, shift=DOWN * 0.2), run_time=0.6)
            self.play(*[Indicate(s.body, color=T.PROGRESS) for s in shards], run_time=0.8)
        self.clear()


class Keys(Reel):
    def construct(self):
        h = heading("Range sharding")
        shards = shard_row(3, y=2.4, names=["1 – 10 cr", "10 – 20 cr", "20 – 30 cr"])
        with self.voiceover("k1"):
            self.play(Write(h), LaggedStart(*[FadeIn(s) for s in shards], lag_ratio=0.3), run_time=1.2)
            self.until(0.6)  # "every new user lands on the last shard"
            src = tag("New sign-ups", T.NORMAL, 24).move_to(DOWN * 0.3)
            arr = Arrow(src.get_top(), shards[2].name_label.get_bottom(), buff=0.12, color=T.FAILURE, stroke_width=T.STROKE)
            self.play(FadeIn(src), GrowArrow(arr), run_time=0.5)
            self.play(LaggedStart(*[send(arr, T.FAILURE, run_time=0.5) for _ in range(6)], lag_ratio=0.2))
            self.play(shards[2].body.animate.set_stroke(T.FAILURE), Wiggle(shards[2]), run_time=0.6)

        h2 = heading("Hash sharding")
        shards2 = shard_row(3, y=2.4)
        formula = text_panel([("hash(42) % 3 = 0", T.PROGRESS), ("hash(77) % 3 = 2", T.PROGRESS)], mono=True,
                             size=24, width=4.6).move_to(DOWN * 0.6)
        with self.voiceover("k2"):
            self.play(ReplacementTransform(h, h2), FadeOut(src), FadeOut(arr), ReplacementTransform(shards, shards2),
                      run_time=0.6)
            self.play(FadeIn(formula), run_time=0.5)
            self.until(0.5)  # "rows spread evenly"
            dots = VGroup()
            for i in range(9):
                d = Dot(radius=0.09, color=T.SUCCESS).move_to(formula.get_top() + UP * 0.2)
                tgt = shards2[i % 3].body.get_bottom() + DOWN * 0.75 + RIGHT * 0.25 * (i // 3 - 1)
                dots.add(d)
                self.play(d.animate.move_to(tgt), run_time=0.18)
        self.clear()


class Costs(Reel):
    def construct(self):
        h = heading("The costs")
        app = Server("Query").scale(0.7).move_to(UP * 3.9)
        app.label_side(RIGHT)
        shards = shard_row(3, y=1.4)
        arrows = VGroup(*[varrow(app, s, start=app.body.get_bottom(), end=s.body.get_top()) for s in shards])
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(app), FadeIn(shards), run_time=0.7)
            self.until(0.35)  # "has to ask them all"
            self.play(*[GrowArrow(a) for a in arrows], run_time=0.4)
            self.play(*[send(a, T.PROGRESS, run_time=0.8) for a in arrows])
            self.play(*[send(a, T.SUCCESS, run_time=0.8, reverse=True) for a in arrows])
            combine = tag("Combine answers: slower", T.PROGRESS, 26).move_to(DOWN * 0.6)
            self.play(FadeIn(combine), run_time=0.4)

        with self.voiceover("p2"):
            self.play(FadeOut(combine), run_time=0.3)
            self.until(0.3)  # "a hot shard"
            self.play(shards[1].body.animate.set_stroke(T.FAILURE), shards[1].name_label.animate.set_color(T.FAILURE),
                      run_time=0.4)
            celeb = tag("Celebrity's posts", T.FAILURE, 24).move_to(DOWN * 0.6)
            self.play(FadeIn(celeb), run_time=0.4)
            self.play(LaggedStart(*[send(arrows[1], T.FAILURE, run_time=0.5) for _ in range(8)], lag_ratio=0.15),
                      Wiggle(shards[1]), run_time=2.0)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Shard only when you must")
        first = VGroup(*[tag(t, T.SUCCESS, 28) for t in ("1. Indexes", "2. Caching", "3. Replicas")])
        first.arrange(DOWN, buff=0.3).move_to(UP * 2.4)
        last = tag("4. Then sharding", T.PROGRESS, 28).next_to(first, DOWN, buff=0.45)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.2) for f in first], lag_ratio=0.3), run_time=1.2)
            self.play(FadeIn(last, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Split rows across machines", T.NORMAL), ("Shard key decides where", T.PROGRESS),
                          ("Scales writes, adds complexity", T.FAILURE)],
                   "The CAP theorem, explained simply", 13)
