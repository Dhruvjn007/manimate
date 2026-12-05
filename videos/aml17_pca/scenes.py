"""AI/ML Playlist #17: PCA: dimensionality reduction (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

rng = np.random.default_rng(3)
_t = np.clip(rng.normal(0, 1.0, 16), -2.1, 2.1)
_n = rng.normal(0, 0.22, 16)
ANG = 0.6
DIR = np.array([np.cos(ANG), np.sin(ANG), 0])
PERP = np.array([-np.sin(ANG), np.cos(ANG), 0])
CENTER = UP * 2.4
PTS = [CENTER + DIR * t * 1.3 + PERP * n * 1.3 for t, n in zip(_t, _n)]


class Hook(MLReel):
    def construct(self):
        badge = series_badge(17).move_to(UP * 4.9)
        specs = ["price", "RAM", "battery", "camera MP", "weight", "screen", "storage", "5G", "refresh rate",
                 "charging W", "thickness", "..."]
        chips = VGroup(*[tag(s, T.NORMAL, 22) for s in specs]).arrange_in_grid(4, 3, buff=0.18).move_to(UP * 3.2)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in chips], lag_ratio=0.08), run_time=1.4)
            n = label("100 features", size=30, color=T.PROGRESS).next_to(chips, DOWN, buff=0.3)
            self.play(FadeIn(n), run_time=0.4)
        with self.voiceover("h2"):
            self.until(0.35)
            two = VGroup(tag("PC1", T.SUCCESS, 30), tag("PC2", T.SUCCESS, 30)).arrange(RIGHT, buff=0.4).move_to(UP * 0.4)
            self.play(chips.animate.set_opacity(0.35), FadeIn(two, shift=UP * 0.3), run_time=1.0)
            self.until(0.7)
            t = big_text("PCA", T.SUCCESS, 50).move_to(DOWN * 0.7)
            self.play(Write(t), run_time=0.5)
        self.clear()


class Rotate(MLReel):
    def construct(self):
        xa = Arrow(CENTER + LEFT * 3.3 + DOWN * 2.0, CENTER + RIGHT * 3.3 + DOWN * 2.0, buff=0, color=T.MUTED,
                   stroke_width=2, tip_length=0.15)
        ya = Arrow(CENTER + LEFT * 3.3 + DOWN * 2.0, CENTER + LEFT * 3.3 + UP * 2.4, buff=0, color=T.MUTED,
                   stroke_width=2, tip_length=0.15)
        xl = label("screen size", size=22, color=T.MUTED).next_to(xa, DOWN, buff=0.1)
        yl = label("battery", size=22, color=T.MUTED).rotate(PI / 2).next_to(ya, LEFT, buff=0.1)
        dots = VGroup(*[Dot(p, radius=0.09, color=T.NORMAL) for p in PTS])
        with self.voiceover("p1"):
            self.play(GrowArrow(xa), GrowArrow(ya), FadeIn(xl), FadeIn(yl), run_time=0.6)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.05), run_time=1.0)
        pc1 = Line(CENTER - DIR * 3.0, CENTER + DIR * 3.0, color=T.SUCCESS, stroke_width=5)
        pc1l = tag("PC1", T.SUCCESS, 24).move_to(CENTER + DIR * 2.4 + PERP * 0.6)
        with self.voiceover("p2"):
            self.until(0.2)
            self.play(Create(pc1), run_time=0.8)
            self.play(FadeIn(pc1l), run_time=0.3)
            spread = DoubleArrow(CENTER - DIR * 2.2 - PERP * 0.5, CENTER + DIR * 2.2 - PERP * 0.5, buff=0,
                                 color=T.SUCCESS, stroke_width=3, tip_length=0.15)
            self.play(GrowFromCenter(spread), run_time=0.5)
        pc2 = Line(CENTER - PERP * 1.0, CENTER + PERP * 1.0, color=T.PROGRESS, stroke_width=5)
        pc2l = tag("PC2", T.PROGRESS, 24).move_to(CENTER + PERP * 1.35)
        with self.voiceover("p3"):
            self.play(Create(pc2), FadeIn(pc2l), run_time=0.7)
            self.until(0.5)
            self.play(Indicate(pc2, color=T.PROGRESS), run_time=0.6)
        with self.voiceover("p4"):
            self.play(FadeOut(pc2), FadeOut(pc2l), FadeOut(spread), run_time=0.4)
            proj = [CENTER + DIR * np.dot(p - CENTER, DIR) for p in PTS]
            drops = VGroup(*[DashedLine(p, q, color=T.MUTED, stroke_width=1.5) for p, q in zip(PTS, proj)])
            self.play(Create(drops), run_time=0.6)
            self.play(*[d.animate.move_to(q) for d, q in zip(dots, proj)], FadeOut(drops), run_time=0.8)
            self.until(0.6)
            t = tag("2 numbers → 1, little lost", T.SUCCESS, 28).move_to(DOWN * 0.9)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Variance(MLReel):
    def construct(self):
        h = heading("Variance explained")
        bars = VGroup(*[Rectangle(width=1.2, height=4.0 * v, stroke_width=0, fill_color=c, fill_opacity=0.8)
                        for v, c in ((0.92, T.SUCCESS), (0.08, T.PROGRESS))]).arrange(RIGHT, buff=0.8, aligned_edge=DOWN)
        bars.move_to(UP * 2.3)
        bl = VGroup(*[label(f"{n}\n{p}", size=24).next_to(b, DOWN, buff=0.12) for n, p, b in
                      (("PC1", "92%", bars[0]), ("PC2", "8%", bars[1]))])
        with self.voiceover("v1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(GrowFromEdge(bars[0], DOWN), GrowFromEdge(bars[1], DOWN), FadeIn(bl), run_time=1.0)
        self.clear(run_time=0.4)
        cum = [0.31, 0.5, 0.62, 0.71, 0.78, 0.84, 0.88, 0.91, 0.935, 0.95, 0.96, 0.97]
        cb = VGroup(*[Rectangle(width=0.42, height=4.0 * v, stroke_width=0,
                                fill_color=T.SUCCESS if v <= 0.951 else T.MUTED, fill_opacity=0.8) for v in cum])
        cb.arrange(RIGHT, buff=0.12, aligned_edge=DOWN).move_to(UP * 2.4)
        line95 = DashedLine(cb.get_corner(DL) + UP * 4.0 * 0.95 + LEFT * 0.2, cb.get_corner(DR) + UP * 4.0 * 0.95 +
                            RIGHT * 0.2, color=T.PROGRESS, stroke_width=3)
        l95 = label("95%", size=24, color=T.PROGRESS).next_to(line95, UP, buff=0.08).align_to(line95, LEFT)
        cl = label("components kept →", size=22, color=T.MUTED).next_to(cb, DOWN, buff=0.15)
        with self.voiceover("v2"):
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in cb], lag_ratio=0.08), FadeIn(cl), run_time=1.4)
            self.play(Create(line95), FadeIn(l95), run_time=0.5)
            self.until(0.6)
            t = tag("100 features → 10 components", T.SUCCESS, 28).move_to(DOWN * 0.9)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Uses(MLReel):
    def construct(self):
        h = heading("Use it for")
        uses = VGroup(*[tag(t, T.SUCCESS, 26) for t in ("visualising data", "faster models", "removing noise")])
        uses.arrange(DOWN, buff=0.2).move_to(UP * 3.4)
        warn = VGroup(*[tag(t, T.PROGRESS, 24) for t in ("scale features first", "components are hard to explain",
                                                         "straight-line patterns only")])
        warn.arrange(DOWN, buff=0.2).move_to(UP * 0.6)
        with self.voiceover("u1"):
            self.play(Write(h), LaggedStart(*[FadeIn(u, shift=UP * 0.2) for u in uses], lag_ratio=0.3), run_time=1.0)
            for i, f in enumerate((0.3, 0.5, 0.8)):
                self.until(f)
                self.play(FadeIn(warn[i], shift=UP * 0.2), run_time=0.4)
        self.clear()


CODE = """from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

X_s = StandardScaler().fit_transform(X)   # 100 features
pca = PCA(n_components=2)
X2 = pca.fit_transform(X_s)               # now 2
print(pca.explained_variance_ratio_)      # [0.61 0.17]"""


class Code(MLReel):
    def construct(self):
        h = heading("In scikit-learn")
        code = CodeBlock(CODE, size=20, title="pca.py").move_to(UP * 2.8)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(3), run_time=0.3)
            self.until(0.3)
            self.play(code.focus([4, 5], T.SUCCESS), run_time=0.4)
            self.until(0.65)
            self.play(code.focus(6, T.PROGRESS), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Find directions of max spread", T.SUCCESS), ("Keep the top few", T.PROGRESS),
                          ("Project the data", T.NORMAL), ("Scale first", T.FAILURE)],
                   "o2", "PCA kept 95% of variance. What could\nthe lost 5% hide that you care about?",
                   "Feature engineering and scaling", 18)
