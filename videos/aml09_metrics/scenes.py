"""AI/ML Playlist #09: Evaluation metrics: accuracy, precision, recall, F1, ROC-AUC (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Table, big_text, tag
from common.ml import MLReel, plot_axes, series_badge

T.apply(vertical=True)


def cell(title, num, color, w=2.9, h=1.4):
    r = Rectangle(width=w, height=h, stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=0.2)
    t = VGroup(Text(title, font=T.FONT, font_size=26, color=T.FG, weight="BOLD"),
               Text(num, font=T.FONT, font_size=34, color=color)).arrange(DOWN, buff=0.12)
    if t.width > w - 0.25:
        t.scale_to_fit_width(w - 0.25)
    t.move_to(r)
    g = VGroup(r, t)
    g.box = r
    return g


class Hook(MLReel):
    def construct(self):
        badge = series_badge(9).move_to(UP * 4.9)
        acc = VGroup(label("UPI fraud detector", size=30, color=T.MUTED), big_text("99.9% accuracy", T.SUCCESS, 50))
        acc.arrange(DOWN, buff=0.25).move_to(UP * 3.5)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(acc[0]), run_time=0.5)
            self.play(Write(acc[1]), run_time=0.8)
        dots = VGroup(*[Dot(radius=0.045, color=T.FAILURE if i == 537 else T.MUTED) for i in range(1000)])
        dots.arrange_in_grid(rows=20, cols=50, buff=0.045).move_to(UP * 0.35)
        with self.voiceover("h2"):
            code = tag('return "not fraud"', T.PROGRESS, 28).move_to(UP * 2.3)
            self.play(FadeIn(code), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(dots, lag_ratio=0.001), run_time=1.0)
            self.play(Indicate(dots[537], scale_factor=3, color=T.FAILURE), run_time=0.8)
            self.until(0.75)
            lie = tag("Accuracy can lie", T.FAILURE, 32).move_to(DOWN * 1.2)
            self.play(FadeIn(lie, scale=0.9), acc[1].animate.set_color(T.FAILURE), run_time=0.5)
        self.clear()


class Matrix(MLReel):
    def construct(self):
        h = heading("Confusion matrix")
        tp, fn = cell("True +", "caught: 80", T.SUCCESS), cell("False −", "missed: 20", T.FAILURE)
        fp, tn = cell("False +", "wrongly flagged: 40", T.PROGRESS), cell("True −", "let through: 9,860", T.NORMAL)
        grid = VGroup(VGroup(tp, fn).arrange(RIGHT, buff=0), VGroup(fp, tn).arrange(RIGHT, buff=0)).arrange(DOWN, buff=0)
        grid.move_to(UP * 2.4 + RIGHT * 0.3)
        for c in (tp, fn, fp, tn):
            if c[1].width > 2.6:
                c[1].scale_to_fit_width(2.6)
        top = VGroup(label("predicted fraud", size=20, color=T.MUTED).next_to(tp, UP, buff=0.1),
                     label("predicted OK", size=20, color=T.MUTED).next_to(fn, UP, buff=0.1))
        side = VGroup(label("real fraud", size=20, color=T.MUTED).rotate(PI / 2).next_to(tp, LEFT, buff=0.1),
                      label("real OK", size=20, color=T.MUTED).rotate(PI / 2).next_to(fp, LEFT, buff=0.1))
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(top), FadeIn(side), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(tp, scale=0.95), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(fn, scale=0.95), run_time=0.4)
        with self.voiceover("m2"):
            self.play(FadeIn(fp, scale=0.95), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(tn, scale=0.95), run_time=0.4)
            self.until(0.75)
            self.play(Indicate(grid, color=T.FG, scale_factor=1.03), run_time=0.7)
        self.clear()


class PR(MLReel):
    def construct(self):
        h = heading("Precision vs recall")
        prec = VGroup(Text("Precision = TP / (TP + FP)", font=T.FONT, font_size=32, color=T.PROGRESS),
                      Text("80 / 120 = 0.67", font=T.FONT, font_size=30, color=T.FG)).arrange(DOWN, buff=0.15)
        rec = VGroup(Text("Recall = TP / (TP + FN)", font=T.FONT, font_size=32, color=T.SUCCESS),
                     Text("80 / 100 = 0.80", font=T.FONT, font_size=30, color=T.FG)).arrange(DOWN, buff=0.15)
        prec.move_to(UP * 3.8)
        rec.move_to(UP * 2.0)
        q1 = label("of what we flagged, how much was fraud?", size=22, color=T.MUTED).next_to(prec, DOWN, buff=0.12)
        q2 = label("of all real fraud, how much did we catch?", size=22, color=T.MUTED).next_to(rec, DOWN, buff=0.12)
        with self.voiceover("p1"):
            self.play(Write(h), Write(prec[0]), run_time=0.8)
            self.play(FadeIn(q1), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(prec[1]), run_time=0.4)
        with self.voiceover("p2"):
            self.play(Write(rec[0]), run_time=0.8)
            self.play(FadeIn(q2), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(rec[1]), run_time=0.4)
        with self.voiceover("p3"):
            see = VGroup(tag("flag more", T.NORMAL, 24), label("recall ↑   precision ↓", size=26)).arrange(RIGHT, buff=0.3)
            see.move_to(UP * 0.4)
            self.play(FadeIn(see), run_time=0.5)
            self.until(0.5)
            f1 = VGroup(Text("F1 = 2PR / (P + R)", font=T.FONT, font_size=34, color=T.NORMAL),
                        Text("= 0.73", font=T.FONT, font_size=34, color=T.FG)).arrange(RIGHT, buff=0.25)
            f1.move_to(DOWN * 0.8)
            self.play(Write(f1), run_time=0.8)
        self.clear()


class ROC(MLReel):
    def construct(self):
        h = heading("ROC curve and AUC")
        ax = plot_axes(x_range=(0, 1, 0.5), y_range=(0, 1, 0.5), width=4.6, height=4.6, x_label="false positive rate",
                       y_label="true positive rate", numbers=True).move_to(UP * 1.9 + RIGHT * 0.3)
        good = ax.plot(lambda x: 1 - (1 - x) ** 5, x_range=[0, 1], color=T.SUCCESS, stroke_width=5)
        rand = DashedLine(ax.c2p(0, 0), ax.c2p(1, 1), color=T.MUTED, stroke_width=3)
        area = ax.get_area(good, x_range=[0, 1], color=T.SUCCESS, opacity=0.2)
        with self.voiceover("r1"):
            self.play(Write(h), Create(ax), run_time=0.8)
            self.until(0.5)
            dot = Dot(ax.c2p(0, 0), radius=0.1, color=T.PROGRESS)
            self.add(dot)
            self.play(Create(good), MoveAlongPath(dot, good), run_time=1.6)
        with self.voiceover("r2"):
            self.play(Create(rand), run_time=0.5)
            rl = label("coin flip", size=22, color=T.MUTED).move_to(ax.c2p(0.72, 0.5))
            self.play(FadeIn(rl), run_time=0.3)
            self.until(0.3)
            self.play(Indicate(good, color=T.SUCCESS), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(area), run_time=0.6)
            auc = tag("AUC = 0.93", T.SUCCESS, 30).move_to(DOWN * 1.2 + LEFT * 1.5)
            scale = label("1 = perfect · 0.5 = random", size=22, color=T.MUTED).next_to(auc, RIGHT, buff=0.3)
            self.play(FadeIn(auc), FadeIn(scale), run_time=0.5)
        self.clear()


class Which(MLReel):
    def construct(self):
        h = heading("Which metric?")
        tb = Table(["situation", "focus on"], [["balanced classes", "accuracy"], ["missing is costly", "recall"],
                                              ["false alarms costly", "precision"]],
                   col_w=[3.9, 3.0], row_h=0.85, size=30).move_to(UP * 2.5)
        ex = VGroup(label("cancer screening → recall", size=24, color=T.SUCCESS),
                    label("spam filter → precision", size=24, color=T.PROGRESS)).arrange(DOWN, buff=0.15)
        ex.next_to(tb, DOWN, buff=0.4)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(tb.rows[0]), run_time=0.5)
            for i, frac in enumerate((0.1, 0.35, 0.65)):
                self.until(frac)
                self.play(FadeIn(tb.rows[i + 1], shift=UP * 0.1), run_time=0.4)
                if i:
                    self.play(FadeIn(ex[i - 1]), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Accuracy can lie", T.FAILURE), ("Precision: flags were right", T.PROGRESS),
                          ("Recall: caught the real ones", T.SUCCESS), ("AUC: all thresholds", T.NORMAL)],
                   "o2", "Airport bag scanner for weapons:\nhigher precision or higher recall?",
                   "K-Nearest Neighbors", 10)
