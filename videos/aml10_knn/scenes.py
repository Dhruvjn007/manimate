"""AI/ML Playlist #10: K-Nearest Neighbors (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, plot_axes, series_badge

T.apply(vertical=True)

M = [(2.0, 2.5), (2.8, 3.6), (3.5, 2.2), (1.5, 4.0), (4.2, 3.4), (3.6, 5.2), (5.6, 4.1), (2.2, 6.0)]
L = [(6.5, 6.8), (7.8, 5.9), (8.0, 7.6), (6.0, 8.2), (7.2, 8.6), (8.6, 6.0), (4.8, 6.4), (5.6, 5.3)]
NEW = (5.3, 5.6)


def setup():
    ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=6.0, height=4.6, x_label="height",
                   y_label="weight").move_to(UP * 2.2 + RIGHT * 0.2)
    m = VGroup(*[Dot(ax.c2p(*p), radius=0.1, color=T.NORMAL) for p in M])
    l_ = VGroup(*[Dot(ax.c2p(*p), radius=0.1, color=T.PROGRESS) for p in L])
    return ax, m, l_


class Hook(MLReel):
    def construct(self):
        badge = series_badge(10).move_to(UP * 4.9)
        q = VGroup(tag("M", T.NORMAL, 44), label("or", size=32, color=T.MUTED), tag("L", T.PROGRESS, 44))
        q.arrange(RIGHT, buff=0.4).move_to(UP * 3.8)
        ppl = VGroup(*[Circle(radius=0.32, stroke_color=c, stroke_width=4, fill_color=T.PANEL, fill_opacity=1)
                       for c in (T.PROGRESS, T.NORMAL, T.PROGRESS, T.PROGRESS, T.NORMAL)])
        ppl.arrange(RIGHT, buff=0.35).move_to(UP * 2.2)
        names = VGroup(*[label(s, size=24, color=c).next_to(p, DOWN, buff=0.1)
                         for s, c, p in zip("LMLLM", (T.PROGRESS, T.NORMAL, T.PROGRESS, T.PROGRESS, T.NORMAL), ppl)])
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(q), run_time=0.6)
            self.until(0.45)
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in ppl], lag_ratio=0.15), run_time=1.0)
            self.until(0.85)
            self.play(FadeIn(names), run_time=0.4)
        with self.voiceover("h2"):
            res = tag("3 L vs 2 M → you're L", T.PROGRESS, 30).move_to(UP * 0.6)
            self.play(FadeIn(res, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            t = big_text("K-Nearest Neighbors", T.SUCCESS, 44).move_to(DOWN * 0.7)
            self.play(Write(t), run_time=0.7)
        self.clear()


class Vote(MLReel):
    def construct(self):
        ax, m, l_ = setup()
        leg = VGroup(tag("kept M", T.NORMAL, 22), tag("kept L", T.PROGRESS, 22)).arrange(RIGHT, buff=0.3)
        leg.move_to(DOWN * 0.8)
        new = Dot(ax.c2p(*NEW), radius=0.14, color=T.FG)
        with self.voiceover("k1"):
            self.play(Create(ax), FadeIn(leg), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in [*m, *l_]], lag_ratio=0.05), run_time=1.0)
            self.until(0.7)
            self.play(FadeIn(new, scale=0.4), run_time=0.4)
            self.play(Indicate(new, color=T.FG, scale_factor=1.8), run_time=0.5)
        pts = [(p, T.NORMAL, d) for p, d in zip(M, m)] + [(p, T.PROGRESS, d) for p, d in zip(L, l_)]
        pts.sort(key=lambda t: (t[0][0] - NEW[0]) ** 2 + (t[0][1] - NEW[1]) ** 2)
        lines = VGroup(*[Line(new.get_center(), d.get_center(), color=T.MUTED, stroke_width=1.5, stroke_opacity=0.6)
                         for _, _, d in pts])
        with self.voiceover("k2"):
            self.play(Create(lines), run_time=1.0)
            self.until(0.5)
            near = [d for _, _, d in pts[:5]]
            r = max(np.linalg.norm(d.get_center() - new.get_center()) for d in near) + 0.18
            circ = Circle(radius=r, color=T.FG, stroke_width=3).move_to(new)
            self.play(FadeOut(lines), Create(circ), *[d.animate.scale(1.5) for d in near], run_time=0.9)
            kt = tag("k = 5", T.FG, 26).move_to(DOWN * 1.5)
            self.play(FadeIn(kt), run_time=0.3)
        with self.voiceover("k3"):
            nl = sum(1 for _, c, _ in pts[:5] if c == T.PROGRESS)
            vote = VGroup(tag(f"L: {nl}", T.PROGRESS, 28), tag(f"M: {5 - nl}", T.NORMAL, 28)).arrange(RIGHT, buff=0.4)
            vote.move_to(DOWN * 1.5)
            self.play(ReplacementTransform(kt, vote), run_time=0.5)
            self.until(0.5)
            self.play(new.animate.set_color(T.PROGRESS).scale(1.3), run_time=0.5)
        self.clear()


class ChooseK(MLReel):
    def construct(self):
        h = heading("Choosing k")
        tiles = VGroup()
        for k, title, col in ((1, "k = 1: jagged", T.FAILURE), (15, "k = huge: too smooth", T.PROGRESS)):
            ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=3.2, height=2.6)
            ds = VGroup(*[Dot(ax.c2p(*p), radius=0.06, color=T.NORMAL) for p in M],
                        *[Dot(ax.c2p(*p), radius=0.06, color=T.PROGRESS) for p in L])
            if k == 1:
                bd = VMobject(color=T.FG, stroke_width=3).set_points_as_corners(
                    [ax.c2p(*p) for p in ((1, 9.5), (3.8, 7.0), (4.2, 5.9), (5.2, 6.0), (5.1, 4.8), (6.2, 4.6),
                                          (6.0, 3.0), (9.5, 1.0))])
            else:
                bd = Line(ax.c2p(0.3, 9.7), ax.c2p(9.7, 9.7), color=T.FG, stroke_width=3)
            g = VGroup(ax, ds, bd)
            tiles.add(VGroup(g, tag(title, col, 22).next_to(g, DOWN, buff=0.15)))
        tiles.arrange(RIGHT, buff=0.3).move_to(UP * 2.9)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(tiles[0][0][:2]), run_time=0.6)
            self.until(0.4)
            self.play(Create(tiles[0][0][2]), FadeIn(tiles[0][1]), run_time=0.8)
        with self.voiceover("c2"):
            self.play(FadeIn(tiles[1][0][:2]), run_time=0.4)
            self.play(Create(tiles[1][0][2]), FadeIn(tiles[1][1]), run_time=0.6)
            al = label("everyone gets 'L'", size=22, color=T.MUTED).next_to(tiles[1], DOWN, buff=0.1)
            self.play(FadeIn(al), run_time=0.3)
            self.until(0.55)
            tips = VGroup(tag("pick k by cross-validation", T.SUCCESS, 26), tag("keep k odd", T.SUCCESS, 26))
            tips.arrange(DOWN, buff=0.2).move_to(DOWN * 0.6)
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in tips], lag_ratio=0.4), run_time=0.9)
        self.clear()


class Catch(MLReel):
    def construct(self):
        h = heading("Two catches")
        row = VGroup(tag("salary: 12,00,000", T.FAILURE, 28), tag("age: 27", T.NORMAL, 28)).arrange(DOWN, buff=0.2)
        row.move_to(UP * 3.15)
        big = Rectangle(width=6.4, height=0.5, stroke_width=0, fill_color=T.FAILURE, fill_opacity=0.8)
        small = Rectangle(width=0.05, height=0.5, stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.9)
        dist = VGroup(big, small).arrange(RIGHT, buff=0).move_to(UP * 2.05)
        dl = label("share of the distance", size=22, color=T.MUTED).next_to(dist, DOWN, buff=0.1)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            fix = tag("1. Scale your features", T.SUCCESS, 28).move_to(UP * 4.65)
            self.play(FadeIn(fix), FadeOut(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(row), run_time=0.5)
            self.until(0.6)
            self.play(GrowFromEdge(dist, LEFT), FadeIn(dl), run_time=0.7)
        with self.voiceover("s2"):
            lazy = tag("2. It memorises, doesn't train", T.PROGRESS, 28).move_to(UP * 0.9)
            self.play(FadeIn(lazy), run_time=0.4)
            q = Dot(UP * -0.4, radius=0.12, color=T.FG)
            many = VGroup(*[Dot(radius=0.05, color=T.MUTED) for _ in range(60)]).arrange_in_grid(4, 15, buff=0.25)
            many.move_to(DOWN * 0.9)
            self.until(0.3)
            self.play(FadeIn(q), FadeIn(many), run_time=0.4)
            self.play(LaggedStart(*[ShowPassingFlash(Line(q.get_center(), d.get_center(), color=T.PROGRESS),
                                                     time_width=0.6) for d in many], lag_ratio=0.02), run_time=1.2)
            self.until(0.7)
            t = VGroup(tag("train: instant", T.SUCCESS, 22), tag("predict: slow", T.FAILURE, 22)).arrange(RIGHT, buff=0.3)
            t.move_to(DOWN * 1.65)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


CODE = """from sklearn.neighbors import KNeighborsClassifier

knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(X_train, y_train)     # just stores it

knn.predict([[172, 74]])      # -> ['L']"""


class Code(MLReel):
    def construct(self):
        h = heading("In scikit-learn")
        code = CodeBlock(CODE, size=22, title="knn.py").move_to(UP * 2.8)
        with self.voiceover("x1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(3), run_time=0.4)
            self.until(0.5)
            self.play(code.focus(5, T.SUCCESS), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Find the k closest points", T.NORMAL), ("Majority vote", T.PROGRESS),
                          ("Scale features first", T.SUCCESS), ("Slow to predict at scale", T.FAILURE)],
                   "o2", "With two classes, why do we\nusually pick an odd k?",
                   "Decision trees: entropy, information gain", 11)
