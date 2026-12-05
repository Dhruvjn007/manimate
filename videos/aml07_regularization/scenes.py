"""AI/ML Playlist #07: Regularization: L1 vs L2 (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, plot_axes, series_badge

T.apply(vertical=True)

W0 = [2.6, -1.8, 2.2, -2.4, 1.5, -0.9, 1.9, -1.3]
W_L2 = [1.1, -0.7, 0.9, -1.0, 0.6, -0.35, 0.8, -0.5]
W_L1 = [1.6, 0.0, 1.2, -1.3, 0.0, 0.0, 0.7, 0.0]


class WeightBars(VGroup):
    """Signed bars around a zero line; .to(vals) animates them."""

    def __init__(self, vals, unit=0.6, width=0.5, color=T.NORMAL, **kwargs):
        super().__init__(**kwargs)
        self.unit = unit
        self.base = Line(LEFT * 3.2, RIGHT * 3.2, color=T.MUTED, stroke_width=2)
        self.bars = VGroup()
        for i, v in enumerate(vals):
            self.bars.add(Rectangle(width=width, height=1, stroke_width=0, fill_color=color, fill_opacity=0.85))
        self.add(self.base, self.bars)
        self.xs = np.linspace(-2.8, 2.8, len(vals))
        self._shape(self, vals)

    def _shape(self, g, vals):
        for b, x, v in zip(g.bars, self.xs, vals):
            h = max(abs(v) * self.unit, 0.02)
            b.stretch_to_fit_height(h)
            b.move_to(g.base.get_center() + RIGHT * x + UP * (h / 2 if v >= 0 else -h / 2))
            b.set_fill(T.MUTED if abs(v) < 1e-6 else (T.NORMAL if v > 0 else T.PROGRESS))

    def to(self, vals):
        self.generate_target()
        self._shape(self.target, vals)
        return MoveToTarget(self)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(7).move_to(UP * 4.9)
        ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=5.6, height=2.8).move_to(UP * 3.3)
        wig = ax.plot(lambda x: 5 + 2.6 * np.sin(2.3 * x) * np.cos(0.7 * x), x_range=[0.3, 9.7], color=T.PROGRESS,
                      stroke_width=4)
        ws = VGroup(*[tag(t, T.FAILURE, 26) for t in ("w₁ = +312", "w₂ = −540", "w₃ = +287")]).arrange(RIGHT, buff=0.2)
        ws.move_to(UP * 1.2)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Create(ax), Create(wig), run_time=1.0)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(w, shift=UP * 0.2) for w in ws], lag_ratio=0.3), run_time=0.9)
        with self.voiceover("h2"):
            t = big_text("Regularization", T.SUCCESS, 44).move_to(UP * 0.0)
            s = label("make big weights cost something", size=28, color=T.MUTED).next_to(t, DOWN, buff=0.2)
            self.play(Write(t), FadeIn(s), run_time=0.8)
        self.clear()


class Penalty(MLReel):
    def construct(self):
        h = heading("The penalty")
        f = VGroup(Text("loss = error", font=T.FONT, font_size=36, color=T.FG),
                   Text(" + λ × penalty(w)", font=T.FONT, font_size=36, color=T.PROGRESS)).arrange(RIGHT, buff=0.05)
        f.move_to(UP * 3.8)
        if f.width > 7.0:
            f.scale_to_fit_width(7.0)
        knob = VGroup(Circle(radius=0.55, stroke_color=T.PROGRESS, stroke_width=4),
                      Line(ORIGIN, UP * 0.45, color=T.PROGRESS, stroke_width=5))
        knob.move_to(UP * 2.2)
        kl = label("λ", size=36, color=T.PROGRESS).next_to(knob, LEFT, buff=0.25)
        with self.voiceover("p1"):
            self.play(Write(h), Write(f[0]), run_time=0.7)
            self.until(0.2)
            self.play(Write(f[1]), run_time=0.7)
            self.until(0.5)
            self.play(FadeIn(knob), FadeIn(kl), run_time=0.4)
            self.play(Rotate(knob[1], -PI / 2, about_point=knob[0].get_center()), run_time=0.7)
        sc = VGroup(tag("fit the data", T.NORMAL, 28), tag("stay simple", T.PROGRESS, 28)).arrange(RIGHT, buff=0.7)
        sc.move_to(UP * 0.7)
        bal = Line(sc[0].get_bottom() + DOWN * 0.3, sc[1].get_bottom() + DOWN * 0.3, color=T.FG, stroke_width=4)
        piv = Triangle(color=T.FG, fill_opacity=1).scale(0.2).next_to(bal, DOWN, buff=0)
        with self.voiceover("p2"):
            self.play(FadeIn(sc), Create(bal), FadeIn(piv), run_time=0.7)
            self.play(Rotate(VGroup(bal, sc), 0.08, about_point=piv.get_top()), run_time=0.4)
            self.play(Rotate(VGroup(bal, sc), -0.08, about_point=piv.get_top()), run_time=0.4)
            self.until(0.6)
            ax = plot_axes(x_range=(0, 10, 2), y_range=(0, 10, 2), width=5.0, height=1.8).move_to(DOWN * 1.0)
            wig = ax.plot(lambda x: 5 + 2.6 * np.sin(2.3 * x) * np.cos(0.7 * x), x_range=[0.3, 9.7],
                          color=T.PROGRESS, stroke_width=4)
            smooth = ax.plot(lambda x: 3.5 + 0.35 * x, x_range=[0.3, 9.7], color=T.SUCCESS, stroke_width=4)
            self.play(FadeIn(ax), Create(wig), run_time=0.5)
            self.play(ReplacementTransform(wig, smooth), run_time=0.9)
        self.clear()


class L2(MLReel):
    def construct(self):
        h = heading("L2 · Ridge")
        f = Text("penalty = Σ w²", font=T.FONT, font_size=40, color=T.NORMAL).move_to(UP * 3.9)
        wb = WeightBars(W0).move_to(UP * 1.6)
        wl = label("weights", size=22, color=T.MUTED).next_to(wb, UP, buff=0.1).align_to(wb, LEFT)
        with self.voiceover("l2a"):
            self.play(Write(h), Write(f), run_time=0.7)
            self.play(FadeIn(wb), FadeIn(wl), run_time=0.5)
            self.until(0.35)
            self.play(wb.to(W_L2), run_time=1.6)
            self.until(0.7)
            t = tag("all shrink, none hit zero", T.NORMAL, 26).move_to(DOWN * 1.0)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class L1(MLReel):
    def construct(self):
        h = heading("L1 · Lasso")
        f = Text("penalty = Σ |w|", font=T.FONT, font_size=40, color=T.SUCCESS).move_to(UP * 3.9)
        wb = WeightBars(W0).move_to(UP * 1.6)
        with self.voiceover("l1a"):
            self.play(Write(h), Write(f), run_time=0.7)
            self.play(FadeIn(wb), run_time=0.5)
            self.until(0.6)
            self.play(wb.to(W_L1), run_time=1.6)
        with self.voiceover("l1b"):
            zeros = VGroup(*[label("0", size=26, color=T.MUTED).next_to(wb.bars[i], DOWN, buff=0.12)
                             for i, v in enumerate(W_L1) if v == 0])
            self.play(FadeIn(zeros), run_time=0.4)
            t = tag("feature switched off", T.MUTED, 24).move_to(DOWN * 0.4)
            self.play(FadeIn(t), run_time=0.4)
            self.until(0.55)
            sel = tag("50 features → 8 survive", T.SUCCESS, 28).move_to(DOWN * 1.3)
            self.play(FadeIn(sel, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Geometry(MLReel):
    def construct(self):
        h = heading("Why L1 gives zeros")
        c1, c2 = UP * 1.9 + LEFT * 1.85, UP * 1.9 + RIGHT * 1.65

        def axes_at(c):
            return VGroup(Line(c + LEFT * 1.5, c + RIGHT * 1.5, color=T.MUTED, stroke_width=2),
                          Line(c + DOWN * 1.5, c + UP * 1.5, color=T.MUTED, stroke_width=2))
        a1, a2 = axes_at(c1), axes_at(c2)
        circ = Circle(radius=0.8, stroke_color=T.NORMAL, stroke_width=4, fill_color=T.NORMAL, fill_opacity=0.15).move_to(c2)
        dia = Square(side_length=0.8 * np.sqrt(2), stroke_color=T.SUCCESS, stroke_width=4, fill_color=T.SUCCESS,
                     fill_opacity=0.15).rotate(PI / 4).move_to(c1)
        l1t = tag("L1: diamond", T.SUCCESS, 24).next_to(a1, DOWN, buff=0.2)
        l2t = tag("L2: circle", T.NORMAL, 24).next_to(a2, DOWN, buff=0.2)
        with self.voiceover("g1"):
            self.play(Write(h), Create(a1), Create(a2), run_time=0.7)
            self.until(0.4)
            self.play(Create(circ), FadeIn(l2t), run_time=0.6)
            self.until(0.6)
            self.play(Create(dia), FadeIn(l1t), run_time=0.6)

        CX, CY, AA, BB = 0.55, 1.4, 1.0, 0.6

        def level(x, y):
            return ((x - CX) / AA) ** 2 + ((y - CY) / BB) ** 2

        def touch(points):
            lv = [level(x, y) for x, y in points]
            i = int(np.argmin(lv))
            return lv[i], points[i]
        ts = np.linspace(0, 2 * PI, 721)
        circ_pts = [(0.8 * np.cos(t), 0.8 * np.sin(t)) for t in ts]
        dia_pts = [(0.8 * np.cos(t) / (abs(np.cos(t)) + abs(np.sin(t))), 0.8 * np.sin(t) / (abs(np.cos(t)) + abs(np.sin(t))))
                   for t in ts]

        def contours(c, L):
            g = VGroup()
            for k in (1.0, 1.2):
                g.add(Ellipse(width=2 * AA * np.sqrt(L) * k, height=2 * BB * np.sqrt(L) * k, stroke_color=T.PROGRESS,
                              stroke_width=2).move_to(c + np.array([CX, CY, 0])))
            return g
        L1v, p1 = touch(dia_pts)
        L2v, p2 = touch(circ_pts)
        k1, k2 = contours(c1, L1v), contours(c2, L2v)
        tp1 = Dot(c1 + np.array([p1[0], p1[1], 0]), radius=0.12, color=T.FAILURE)
        tp2 = Dot(c2 + np.array([p2[0], p2[1], 0]), radius=0.12, color=T.FAILURE)
        with self.voiceover("g2"):
            self.play(Create(k1), Create(k2), run_time=0.8)
            self.until(0.2)
            self.play(FadeIn(tp1, scale=0.5), run_time=0.4)
            z = label("w₁ = 0", size=24, color=T.FAILURE).next_to(tp1, LEFT, buff=0.15)
            self.play(FadeIn(z), Indicate(tp1, color=T.FAILURE), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(tp2, scale=0.5), run_time=0.4)
            sm = label("small, not 0", size=22, color=T.FAILURE).next_to(l2t, DOWN, buff=0.15)
            self.play(FadeIn(sm), run_time=0.3)
        self.clear()


CODE = """from sklearn.linear_model import Ridge, Lasso

ridge = Ridge(alpha=1.0).fit(X, y)
lasso = Lasso(alpha=0.1).fit(X, y)

print(ridge.coef_)   # all small
print(lasso.coef_)   # many exactly 0"""


class Code(MLReel):
    def construct(self):
        h = heading("In scikit-learn")
        code = CodeBlock(CODE, size=22, title="regularize.py").move_to(UP * 2.6)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([2, 3]), run_time=0.4)
            self.until(0.3)
            a = tag("alpha = λ", T.PROGRESS, 28).next_to(code, DOWN, buff=0.35)
            self.play(FadeIn(a), run_time=0.4)
            self.until(0.55)
            r = VGroup(tag("too big → underfit", T.FAILURE, 24), tag("too small → overfit", T.PROGRESS, 24))
            r.arrange(DOWN, buff=0.15).next_to(a, DOWN, buff=0.25)
            self.play(FadeIn(r[0]), run_time=0.4)
            self.until(0.8)
            self.play(FadeIn(r[1]), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Penalise big weights", T.NORMAL), ("L2 (Ridge): shrink all", T.NORMAL),
                          ("L1 (Lasso): zero some out", T.SUCCESS), ("λ sets the strength", T.PROGRESS)],
                   "o2", "500 features, most probably useless.\nL1 or L2?",
                   "Train / validation / test and cross-validation", 8)
