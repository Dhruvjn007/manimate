"""AI/ML Playlist #13: Gradient Boosting and XGBoost (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, series_badge, tree_icon

T.apply(vertical=True)

UNIT = 0.075   # height per lakh
BASE_Y = -1.3


class Hook(MLReel):
    def construct(self):
        badge = series_badge(13).move_to(UP * 4.9)
        sess = VGroup()
        for i, (w, c) in enumerate((("short ball", T.FAILURE), ("footwork", T.PROGRESS), ("timing", T.NORMAL))):
            sess.add(VGroup(label(f"Session {i + 1}", size=26, color=T.MUTED), tag(f"fix: {w}", c, 28)).arrange(RIGHT, buff=0.3))
        sess.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(UP * 3.2)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), run_time=0.3)
            self.until(0.4)
            self.play(FadeIn(sess[0], shift=UP * 0.2), run_time=0.5)
        with self.voiceover("h2"):
            self.play(FadeIn(sess[1], shift=UP * 0.2), run_time=0.5)
            self.play(FadeIn(sess[2], shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            t = big_text("Boosting", T.SUCCESS, 48).move_to(UP * 0.7)
            self.play(Write(t), run_time=0.6)
        self.clear()


def seg(lakh, color, x, bottom):
    r = Rectangle(width=1.2, height=max(0.03, lakh * UNIT), stroke_color=color, stroke_width=2, fill_color=color,
                  fill_opacity=0.6)
    r.move_to([x, bottom + r.height / 2, 0])
    return r


class Boost(MLReel):
    def construct(self):
        h = heading("Fit the leftovers")
        base = Line(LEFT * 3.4, RIGHT * 3.4, color=T.MUTED).move_to(UP * BASE_Y)
        target = DashedLine(LEFT * 3.4 + UP * (BASE_Y + 50 * UNIT), RIGHT * 3.4 + UP * (BASE_Y + 50 * UNIT),
                            color=T.SUCCESS, stroke_width=3)
        tl = label("true price: ₹50 L", size=24, color=T.SUCCESS).next_to(target, UP, buff=0.08).align_to(target, LEFT)
        x = 0.9
        s1 = seg(40, T.NORMAL, x, BASE_Y)
        with self.voiceover("b1"):
            self.play(Write(h), Create(base), Create(target), FadeIn(tl), run_time=0.7)
            t1 = tree_icon(T.NORMAL, 0.6).move_to(LEFT * 1.8 + UP * 2.2)
            l1 = label("tree 1: 40", size=26, color=T.NORMAL).next_to(t1, DOWN, buff=0.12)
            self.until(0.3)
            self.play(FadeIn(t1), FadeIn(l1), GrowFromEdge(s1, DOWN), run_time=0.7)
            self.until(0.7)
            gap = BraceBetweenPoints(s1.get_corner(UR) + RIGHT * 0.05, [s1.get_right()[0] + 0.05,
                                                                       BASE_Y + 50 * UNIT, 0], RIGHT)
            gl = label("off by 10", size=24, color=T.FAILURE).next_to(gap, RIGHT, buff=0.1)
            self.play(FadeIn(gap), FadeIn(gl), run_time=0.5)
        s2 = seg(8, T.PROGRESS, x, s1.get_top()[1])
        with self.voiceover("b2"):
            t2 = tree_icon(T.PROGRESS, 0.6).move_to(LEFT * 1.8 + UP * 0.95)
            l2 = label("tree 2: +8", size=26, color=T.PROGRESS).next_to(t2, DOWN, buff=0.12)
            self.until(0.15)
            self.play(FadeIn(t2), FadeIn(l2), run_time=0.5)
            self.until(0.55)
            self.play(GrowFromEdge(s2, DOWN), FadeOut(gap), FadeOut(gl), run_time=0.6)
            tot = tag("48", T.FG, 28).next_to(s2, LEFT, buff=0.2)
            self.play(FadeIn(tot), run_time=0.3)
        s3 = seg(1.5, T.FAILURE, x, s2.get_top()[1])
        with self.voiceover("b3"):
            t3 = tree_icon(T.FAILURE, 0.6).move_to(LEFT * 1.8 + DOWN * 0.65)
            l3 = label("tree 3: +1.5", size=24, color=T.FAILURE).next_to(t3, RIGHT, buff=0.15)
            self.play(FadeIn(t3), FadeIn(l3), GrowFromEdge(s3, DOWN), run_time=0.6)
            self.play(Transform(tot, tag("49.5", T.FG, 28).next_to(s3, LEFT, buff=0.2)), run_time=0.4)
            self.until(0.6)
            plus = label("+ ...", size=30, color=T.MUTED).next_to(s3, UP, buff=0.05)
            self.play(FadeIn(plus), run_time=0.3)
        with self.voiceover("b4"):
            lr = tag("each tree × learning rate (0.1)", T.PROGRESS, 24).move_to(DOWN * 1.72)
            self.play(FadeIn(lr), run_time=0.5)
            self.until(0.55)
            gd = tag("= gradient descent with trees", T.SUCCESS, 24).move_to(DOWN * 1.72)
            self.play(ReplacementTransform(lr, gd), run_time=0.5)
        self.clear()


class Versus(MLReel):
    def construct(self):
        h = heading("Forest vs boosting")
        rf = VGroup(*[tree_icon(T.NORMAL, 0.55) for _ in range(3)]).arrange(DOWN, buff=0.35)
        bo = VGroup(*[tree_icon(c, 0.4) for c in (T.NORMAL, T.PROGRESS, T.FAILURE)]).arrange(RIGHT, buff=0.5)
        rf.move_to(UP * 2.6 + LEFT * 2.2)
        bo.move_to(UP * 2.6 + RIGHT * 1.6)
        arrs = VGroup(*[Arrow(bo[i].get_right(), bo[i + 1].get_left(), buff=0.05, color=T.MUTED,
                              stroke_width=3, max_tip_length_to_length_ratio=0.3) for i in range(2)])
        rfl = VGroup(tag("Random forest", T.NORMAL, 24), label("parallel, deep", size=22, color=T.MUTED),
                     label("averages → less variance", size=20, color=T.NORMAL)).arrange(DOWN, buff=0.12)
        bol = VGroup(tag("Boosting", T.PROGRESS, 24), label("sequential, shallow", size=22, color=T.MUTED),
                     label("fixes errors → less bias", size=20, color=T.PROGRESS)).arrange(DOWN, buff=0.12)
        rfl.move_to(DOWN * 0.3 + LEFT * 1.85)
        bol.move_to(DOWN * 0.3 + RIGHT * 1.75)
        with self.voiceover("v1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(rf, lag_ratio=0.0), FadeIn(rfl), run_time=0.7)
            self.until(0.5)
            self.play(FadeIn(bo[0]), run_time=0.3)
            for i in range(2):
                self.play(GrowArrow(arrs[i]), FadeIn(bo[i + 1]), run_time=0.4)
            self.play(FadeIn(bol), run_time=0.5)
        self.clear()


class XGB(MLReel):
    def construct(self):
        t = big_text("XGBoost", T.SUCCESS, 56).move_to(UP * 4.2)
        sub = label("gradient boosting, engineered", size=28, color=T.MUTED).next_to(t, DOWN, buff=0.2)
        feats = VGroup(*[tag(s, T.NORMAL, 26) for s in ("regularization", "handles missing values",
                                                       "parallel split finding")]).arrange(DOWN, buff=0.2)
        feats.move_to(UP * 1.9)
        with self.voiceover("x1"):
            self.play(Write(t), FadeIn(sub), run_time=0.7)
            for i, f in enumerate((0.35, 0.55, 0.75)):
                self.until(f)
                self.play(FadeIn(feats[i], shift=UP * 0.2), run_time=0.4)
        with self.voiceover("x2"):
            k = tag("Kaggle favourite for tables", T.PROGRESS, 28).move_to(UP * 0.2)
            self.play(FadeIn(k, scale=0.9), run_time=0.5)
            self.until(0.5)
            cous = VGroup(tag("LightGBM", T.SUCCESS, 26), tag("CatBoost", T.SUCCESS, 26)).arrange(RIGHT, buff=0.3)
            cous.move_to(DOWN * 0.8)
            self.play(FadeIn(cous, shift=UP * 0.2), run_time=0.5)
        self.clear()


CODE = """from xgboost import XGBRegressor

model = XGBRegressor(
    n_estimators=500, learning_rate=0.05,
    max_depth=4, early_stopping_rounds=50)

model.fit(X_tr, y_tr, eval_set=[(X_val, y_val)])
pred = model.predict(X_te)"""


class Code(MLReel):
    def construct(self):
        h = heading("XGBoost in code")
        code = CodeBlock(CODE, size=21, title="boost.py").move_to(UP * 2.6)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([3, 4]), run_time=0.4)
        with self.voiceover("c2"):
            self.play(code.focus(4, T.SUCCESS), run_time=0.4)
            self.until(0.4)
            self.play(code.focus(6, T.SUCCESS), run_time=0.4)
            es = tag("stops when validation stops improving", T.SUCCESS, 24).next_to(code, DOWN, buff=0.35)
            self.play(FadeIn(es), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Trees added one by one", T.NORMAL), ("Each fits the leftover error", T.PROGRESS),
                          ("Small learning rate", T.SUCCESS), ("XGBoost: fast + regularized", T.FAILURE)],
                   "o2", "10,000 trees and no early stopping.\nWhat happens?",
                   "Support Vector Machines and the kernel trick", 14)
