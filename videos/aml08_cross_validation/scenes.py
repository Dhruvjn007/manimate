"""AI/ML Playlist #08: Train/validation/test split and cross-validation (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)


def block(w, h, color, text=None, size=24, opacity=0.35):
    r = Rectangle(width=w, height=h, stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=opacity)
    g = VGroup(r)
    if text:
        t = Text(text, font=T.FONT, font_size=size, color=T.FG)
        if t.width > w - 0.1:
            t.scale_to_fit_width(w - 0.1)
        g.add(t.move_to(r))
    return g


class Hook(MLReel):
    def construct(self):
        badge = series_badge(8).move_to(UP * 4.9)
        hw = block(3.0, 1.0, T.NORMAL, "Homework: Q1–Q10", 24).move_to(UP * 3.8 + LEFT * 1.7)
        ex = block(3.0, 1.0, T.NORMAL, "Exam: Q1–Q10", 24).move_to(UP * 3.8 + RIGHT * 1.7)
        sc = big_text("Score: 100%", T.SUCCESS, 44).move_to(UP * 2.4)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(hw), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(ex), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(sc, scale=0.9), run_time=0.5)
            q = label("...means anything?", size=30, color=T.MUTED).next_to(sc, DOWN, buff=0.25)
            self.until(0.8)
            self.play(FadeIn(q), run_time=0.4)
        with self.voiceover("h2"):
            self.play(sc.animate.set_color(T.FAILURE), Wiggle(sc), run_time=0.8)
            self.until(0.6)
            t = tag("test on data it has never seen", T.SUCCESS, 28).move_to(UP * 0.3)
            self.play(FadeIn(t, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Split(MLReel):
    def construct(self):
        h = heading("Three-way split")
        W = 7.0
        tr = block(W * 0.7, 1.1, T.NORMAL, "Train 70%", 28)
        va = block(W * 0.15, 1.1, T.PROGRESS, "Val", 22)
        te = block(W * 0.15, 1.1, T.SUCCESS, "Test", 22)
        bar = VGroup(tr, va, te).arrange(RIGHT, buff=0).move_to(UP * 3.6)
        role = [label("learns the weights", size=26, color=T.NORMAL),
                label("picks settings: lr, λ, model", size=26, color=T.PROGRESS),
                label("final score, used once", size=26, color=T.SUCCESS)]
        for i, r in enumerate(role):
            r.move_to(UP * (2.2 - i * 0.65))
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(GrowFromEdge(tr, LEFT), run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(role[0]), run_time=0.4)
        with self.voiceover("s2"):
            self.play(GrowFromEdge(va, LEFT), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(role[1]), run_time=0.4)
        lock = VGroup(RoundedRectangle(width=0.5, height=0.42, corner_radius=0.06, stroke_color=T.SUCCESS,
                                       fill_color=T.SUCCESS, fill_opacity=1),
                      Arc(radius=0.17, start_angle=0, angle=PI, color=T.SUCCESS, stroke_width=5).shift(UP * 0.21))
        lock.next_to(te, UP, buff=0.15)
        with self.voiceover("s3"):
            self.play(GrowFromEdge(te, LEFT), run_time=0.4)
            self.until(0.25)
            self.play(FadeIn(lock, shift=DOWN * 0.2), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(role[2]), run_time=0.4)
        with self.voiceover("s4"):
            arr = CurvedArrow(te.get_bottom() + DOWN * 0.1, tr.get_bottom() + DOWN * 0.1 + RIGHT * 1.2,
                              angle=-PI / 3, color=T.FAILURE)
            arr.shift(DOWN * 2.3)
            loop = VGroup(tag("tweak", T.FAILURE, 24), tag("check test", T.FAILURE, 24)).arrange(RIGHT, buff=1.0)
            loop.move_to(DOWN * 0.3)
            ar2 = VGroup(CurvedArrow(loop[0].get_top(), loop[1].get_top(), angle=-PI / 2, color=T.FAILURE),
                         CurvedArrow(loop[1].get_bottom(), loop[0].get_bottom(), angle=-PI / 2, color=T.FAILURE))
            self.play(FadeIn(loop), Create(ar2), run_time=0.7)
            self.until(0.3)
            self.play(Rotate(ar2, PI, about_point=loop.get_center()), run_time=0.8)
            self.until(0.75)
            lk = tag("Data leakage", T.FAILURE, 32).move_to(DOWN * 1.5)
            self.play(FadeIn(lk, scale=0.9), lock.animate.set_color(T.FAILURE), run_time=0.5)
        del arr
        self.clear()


class KFold(MLReel):
    def construct(self):
        h = heading("K-fold cross-validation")
        few = tag("only 1,000 rows?", T.PROGRESS, 28).move_to(UP * 3.9)
        with self.voiceover("k1"):
            self.play(Write(h), FadeIn(few), run_time=0.6)
        rows = VGroup()
        for r in range(5):
            row = VGroup(*[block(0.85, 0.5, T.PROGRESS if c == r else T.NORMAL, None, opacity=0.6 if c == r else 0.2)
                           for c in range(5)]).arrange(RIGHT, buff=0.06)
            rows.add(row)
        rows.arrange(DOWN, buff=0.18).move_to(UP * 1.9 + RIGHT * 0.2)
        scores = VGroup(*[label(s, size=26, color=T.PROGRESS).next_to(rows[i], RIGHT, buff=0.3)
                          for i, s in enumerate(("0.86", "0.89", "0.84", "0.88", "0.87"))])
        names = VGroup(*[label(f"run {i + 1}", size=20, color=T.MUTED).next_to(rows[i], LEFT, buff=0.15)
                         for i in range(5)])
        leg = VGroup(tag("train", T.NORMAL, 22), tag("validate", T.PROGRESS, 22)).arrange(RIGHT, buff=0.3)
        leg.next_to(rows, UP, buff=0.3)
        with self.voiceover("k2"):
            self.play(FadeOut(few), FadeIn(leg), FadeIn(rows[0]), FadeIn(names[0]), run_time=0.6)
            self.until(0.4)
            self.play(FadeIn(scores[0]), run_time=0.3)
            for i in range(1, 5):
                self.play(FadeIn(rows[i], shift=DOWN * 0.1), FadeIn(names[i]), FadeIn(scores[i]), run_time=0.45)
        with self.voiceover("k3"):
            avg = tag("average = 0.87", T.SUCCESS, 32).move_to(DOWN * 0.8)
            self.play(Indicate(scores, color=T.SUCCESS), run_time=0.6)
            self.play(FadeIn(avg, shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            every = label("every row trains and validates", size=24, color=T.MUTED).next_to(avg, DOWN, buff=0.2)
            self.play(FadeIn(every), run_time=0.4)
        self.clear()


CODE = """from sklearn.model_selection import (
    train_test_split, cross_val_score)

X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.2, random_state=42)

scores = cross_val_score(model, X_tr, y_tr, cv=5)
print(scores.mean())          # 0.87

model.fit(X_tr, y_tr)
print(model.score(X_te, y_te))  # once!"""


class Code(MLReel):
    def construct(self):
        h = heading("In scikit-learn")
        code = CodeBlock(CODE, size=21, title="evaluate.py").move_to(UP * 2.3)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([3, 4]), run_time=0.4)
            self.until(0.55)
            self.play(code.focus([6, 7], T.PROGRESS), run_time=0.4)
        with self.voiceover("c2"):
            self.play(code.focus(9, T.NORMAL), run_time=0.4)
            self.until(0.45)
            self.play(code.focus(10, T.SUCCESS), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Train: learn weights", T.NORMAL), ("Validation: choose settings", T.PROGRESS),
                          ("Test: once, at the end", T.SUCCESS), ("K-fold for small data", T.MUTED)],
                   "o2", "Predicting tomorrow's Sensex.\nWhy is a random shuffle split bad?",
                   "Accuracy, precision, recall, F1, ROC-AUC", 9)
