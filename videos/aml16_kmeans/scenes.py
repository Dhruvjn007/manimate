"""AI/ML Playlist #16: K-Means Clustering animated (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, plot_axes, blobs, series_badge

T.apply(vertical=True)

COLS = [T.FAILURE, T.SUCCESS, T.NORMAL]
PTS = [p for g in blobs([(2.5, 7.0), (7.5, 7.5), (5.0, 2.5)], n=11, spread=0.9, seed=7) for p in g]
PTS = [(min(9.6, max(0.4, x)), min(9.6, max(0.4, y))) for x, y in PTS]
INIT = [(1.5, 3.0), (3.0, 4.0), (8.5, 2.0)]


def assign(cents):
    return [int(np.argmin([(x - cx) ** 2 + (y - cy) ** 2 for cx, cy in cents])) for x, y in PTS]


def update(lbl, cents):
    out = []
    for k in range(3):
        mem = [p for p, l in zip(PTS, lbl) if l == k]
        out.append(tuple(np.mean(mem, axis=0)) if mem else cents[k])
    return out


def city():
    ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=6.4, height=5.2).move_to(UP * 2.2)
    dots = VGroup(*[Dot(ax.c2p(*p), radius=0.09, color=T.MUTED) for p in PTS])
    return ax, dots


def star(ax, p, c):
    return Star(5, outer_radius=0.25, color=c, fill_opacity=1, stroke_color=T.FG, stroke_width=2).move_to(ax.c2p(*p))


class Hook(MLReel):
    def construct(self):
        badge = series_badge(16).move_to(UP * 4.9)
        ax, dots = city()
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Create(ax), run_time=0.6)
            self.until(0.55)
            self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in dots], lag_ratio=0.03), run_time=1.2)
        with self.voiceover("h2"):
            q = VGroup(*[Star(5, outer_radius=0.22, color=T.PROGRESS, fill_opacity=1) for _ in range(3)])
            ql = VGroup(*[label("?", size=30, color=T.PROGRESS) for _ in range(3)])
            row = VGroup(*[VGroup(s, l).arrange(RIGHT, buff=0.1) for s, l in zip(q, ql)]).arrange(RIGHT, buff=0.5)
            row.move_to(DOWN * 0.8)
            self.play(FadeIn(row), run_time=0.5)
            self.until(0.75)
            t = big_text("K-Means", T.SUCCESS, 46).move_to(DOWN * 1.6)
            self.play(Write(t), run_time=0.5)
        self.clear()


class Steps(MLReel):
    def construct(self):
        ax, dots = city()
        self.add(ax, dots)
        cents = INIT
        stars = VGroup(*[star(ax, p, c) for p, c in zip(cents, COLS)])
        step = tag("1. pick k = 3, random centres", T.PROGRESS, 26).move_to(DOWN * 1.0)
        with self.voiceover("k1"):
            self.play(FadeIn(step), run_time=0.4)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(s, scale=0.4) for s in stars], lag_ratio=0.3), run_time=0.9)

        def assign_anim(cents):
            lbl = assign(cents)
            lines = VGroup(*[Line(d.get_center(), ax.c2p(*cents[l]), color=COLS[l], stroke_width=1.2, stroke_opacity=0.5)
                             for d, l in zip(dots, lbl)])
            return lbl, lines
        with self.voiceover("k2"):
            self.play(Transform(step, tag("2. join the nearest centre", T.PROGRESS, 26).move_to(DOWN * 1.0)), run_time=0.4)
            lbl, lines = assign_anim(cents)
            self.play(Create(lines), run_time=0.8)
            self.play(*[d.animate.set_color(COLS[l]) for d, l in zip(dots, lbl)], FadeOut(lines), run_time=0.6)
        with self.voiceover("k3"):
            self.play(Transform(step, tag("3. move centre to team average", T.PROGRESS, 26).move_to(DOWN * 1.0)),
                      run_time=0.4)
            cents = update(lbl, cents)
            self.play(*[s.animate.move_to(ax.c2p(*p)) for s, p in zip(stars, cents)], run_time=1.0)
        with self.voiceover("k4"):
            self.play(Transform(step, tag("repeat until nothing changes", T.PROGRESS, 26).move_to(DOWN * 1.0)),
                      run_time=0.4)
            rnd = label("round 1", size=24, color=T.MUTED).move_to(DOWN * 1.7)
            self.add(rnd)
            for r in range(2, 6):
                lbl = assign(cents)
                self.play(*[d.animate.set_color(COLS[l]) for d, l in zip(dots, lbl)],
                          Transform(rnd, label(f"round {r}", size=24, color=T.MUTED).move_to(DOWN * 1.7)), run_time=0.4)
                new = update(lbl, cents)
                self.play(*[s.animate.move_to(ax.c2p(*p)) for s, p in zip(stars, new)], run_time=0.5)
                cents = new
            self.until(0.8)
            k = tag("kitchen locations", T.SUCCESS, 26).move_to(DOWN * 1.7)
            self.play(ReplacementTransform(rnd, k), *[Indicate(s, scale_factor=1.6) for s in stars], run_time=0.7)
        self.clear()


class Elbow(MLReel):
    def construct(self):
        h = heading("Choosing k: the elbow")
        ax = plot_axes(x_range=(0, 8, 1), y_range=(0, 10, 2), width=6.0, height=4.2, x_label="k",
                       y_label="spread", numbers=True).move_to(UP * 1.95)
        vals = [9.2, 5.6, 2.2, 1.8, 1.5, 1.3, 1.15, 1.05]
        pts = [ax.c2p(i + 1, v) for i, v in enumerate(vals[:7])]
        curve = VMobject(color=T.NORMAL, stroke_width=4).set_points_as_corners(pts)
        ds = VGroup(*[Dot(p, radius=0.09, color=T.NORMAL) for p in pts])
        with self.voiceover("e1"):
            self.play(Write(h), Create(ax), run_time=0.7)
            self.until(0.25)
            self.play(Create(curve), LaggedStart(*[FadeIn(d) for d in ds], lag_ratio=0.15), run_time=1.4)
            self.until(0.75)
            ring = Circle(radius=0.3, color=T.SUCCESS, stroke_width=4).move_to(pts[2])
            el = tag("elbow: k = 3", T.SUCCESS, 28).move_to(DOWN * 1.0)
            self.play(Create(ring), FadeIn(el), run_time=0.6)
        self.clear()


class Pitfalls(MLReel):
    def construct(self):
        h = heading("Gotchas")
        g1 = VGroup(tag("random start → different answers", T.FAILURE, 26),
                    tag("fix: k-means++ and several runs", T.SUCCESS, 26)).arrange(DOWN, buff=0.15).move_to(UP * 3.8)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(g1[0]), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(g1[1], shift=UP * 0.2), run_time=0.5)
        c = UP * 0.9 + LEFT * 1.6
        ring = VGroup(*[Dot(c + 1.1 * np.array([np.cos(t), np.sin(t), 0]), radius=0.07, color=T.NORMAL)
                        for t in np.linspace(0, 2 * PI, 18, endpoint=False)])
        core = VGroup(*[Dot(c + np.array([x, y, 0]), radius=0.07, color=T.FAILURE)
                        for x, y in ((0, 0), (0.2, 0.15), (-0.2, 0.1), (0.1, -0.2), (-0.15, -0.15))])
        bad = VGroup(Line(c + UP * 1.4 + RIGHT * 0.2, c + DOWN * 1.4 + LEFT * 0.2, color=T.PROGRESS, stroke_width=4))
        with self.voiceover("p2"):
            self.play(FadeIn(ring), FadeIn(core), run_time=0.5)
            self.play(Create(bad), run_time=0.5)
            cl = label("k-means cuts\nthe ring in half", size=24, color=T.PROGRESS).move_to(UP * 0.9 + RIGHT * 1.6)
            self.play(FadeIn(cl), run_time=0.4)
            self.until(0.7)
            sc = tag("scale your features first", T.NORMAL, 26).move_to(DOWN * 1.0)
            self.play(FadeIn(sc), run_time=0.4)
        self.clear()


CODE = """from sklearn.cluster import KMeans

km = KMeans(n_clusters=3, init="k-means++", n_init=10)
labels = km.fit_predict(orders)   # cluster per order
print(km.cluster_centers_)        # kitchen spots"""


class Code(MLReel):
    def construct(self):
        h = heading("In scikit-learn")
        code = CodeBlock(CODE, size=21, title="kitchens.py").move_to(UP * 2.9)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(2), run_time=0.4)
            self.until(0.4)
            self.play(code.focus(3, T.SUCCESS), run_time=0.4)
            self.until(0.7)
            self.play(code.focus(4, T.PROGRESS), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Assign to nearest centre", T.NORMAL), ("Move centre to the mean", T.SUCCESS),
                          ("Repeat until stable", T.PROGRESS), ("Elbow picks k", T.FAILURE)],
                   "o2", "Data shaped like two interlocking\ncrescent moons. Will k-means find them?",
                   "PCA: dimensionality reduction", 17)
