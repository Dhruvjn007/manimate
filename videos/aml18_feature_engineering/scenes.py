"""AI/ML Playlist #18: Feature engineering and scaling (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Table, big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(18).move_to(UP * 4.9)
        raw = VGroup(mono_tag("2026-03-14 18:42", T.MUTED, 26), mono_tag("19.07, 72.87 → 19.09, 72.86", T.MUTED, 24))
        raw.arrange(DOWN, buff=0.2).move_to(UP * 3.45)
        rl = label("raw data", size=24, color=T.MUTED).next_to(raw, UP, buff=0.12)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(rl), run_time=0.4)
            self.play(FadeIn(raw[0]), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(raw[1]), run_time=0.5)
        feats = VGroup(tag("hour = 18", T.SUCCESS, 28), tag("weekend = yes", T.SUCCESS, 28),
                       tag("distance = 3.1 km", T.SUCCESS, 28)).arrange(DOWN, buff=0.2).move_to(UP * 1.6)
        with self.voiceover("h2"):
            self.play(Wiggle(raw), run_time=0.6)
            self.until(0.3)
            self.play(LaggedStart(*[TransformFromCopy(raw[0 if i < 2 else 1], f) for i, f in enumerate(feats)],
                                  lag_ratio=0.4), run_time=1.4)
            self.until(0.8)
            t = big_text("Feature engineering", T.SUCCESS, 40).move_to(DOWN * 0.4)
            self.play(Write(t), run_time=0.6)
        self.clear()


def arrow_row(src, dst, color=T.SUCCESS):
    a = mono_tag(src, T.MUTED, 24)
    b = VGroup(*[tag(d, color, 24) for d in dst]).arrange(RIGHT, buff=0.15)
    g = VGroup(a, b).arrange(DOWN, buff=0.4)
    ar = Arrow(a.get_bottom(), b.get_top(), buff=0.06, color=T.MUTED, stroke_width=3)
    g.add(ar)
    return g


class Signals(MLReel):
    def construct(self):
        h = heading("Make signals")
        r1 = arrow_row("timestamp", ["hour", "weekday", "festival?"]).move_to(UP * 3.5)
        r2 = arrow_row("pickup + drop GPS", ["distance_km"]).move_to(UP * 1.5)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(r1[0]), GrowArrow(r1[2]), FadeIn(r1[1]), run_time=0.8)
            self.until(0.75)
            self.play(FadeIn(r2[0]), GrowArrow(r2[2]), FadeIn(r2[1]), run_time=0.8)
        r3 = arrow_row("price, area", ["price_per_sqft"], T.PROGRESS).move_to(DOWN * 0.4)
        with self.voiceover("f2"):
            self.play(FadeIn(r3[0]), GrowArrow(r3[2]), FadeIn(r3[1]), run_time=0.8)
            self.until(0.6)
            b = tag("good features > fancy model", T.SUCCESS, 26).move_to(DOWN * 1.6)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Encode(MLReel):
    def construct(self):
        h = heading("Encode categories")
        bad = Table(["city", "code"], [["Delhi", "1"], ["Mumbai", "2"], ["Pune", "3"]], col_w=[2.0, 1.4],
                    row_h=0.6, size=26).move_to(UP * 3.3)
        x = strike = None
        with self.voiceover("e1"):
            self.play(Write(h), FadeIn(bad), run_time=0.7)
            self.until(0.55)
            q = tag("Mumbai = 2 × Delhi ?!", T.FAILURE, 26).next_to(bad, DOWN, buff=0.3)
            self.play(FadeIn(q), run_time=0.4)
            x = VGroup(Line(bad.get_corner(UL), bad.get_corner(DR), color=T.FAILURE, stroke_width=5),
                      Line(bad.get_corner(UR), bad.get_corner(DL), color=T.FAILURE, stroke_width=5))
            self.play(Create(x), run_time=0.4)
        oh = Table(["city", "Delhi", "Mumbai", "Pune"], [["Delhi", "1", "0", "0"], ["Mumbai", "0", "1", "0"],
                                                         ["Pune", "0", "0", "1"]],
                   col_w=[1.7, 1.6, 1.8, 1.5], row_h=0.6, size=24).move_to(UP * 3.3)
        with self.voiceover("e2"):
            self.play(FadeOut(bad), FadeOut(x), FadeOut(q), run_time=0.3)
            self.play(FadeIn(oh), run_time=0.5)
            t = tag("one-hot encoding", T.SUCCESS, 26).next_to(oh, DOWN, buff=0.3)
            self.play(FadeIn(t), run_time=0.3)
            self.until(0.55)
            miss = Table(["fare", "fare_missing"], [["210", "0"], ["NaN → 185", "1"], ["160", "0"]],
                         col_w=[2.4, 2.4], row_h=0.55, size=24, color=T.PROGRESS).move_to(DOWN * 0.6)
            self.play(FadeIn(miss), run_time=0.5)
            self.play(miss.highlight(2, T.PROGRESS, 0.25), run_time=0.4)
        del strike
        self.clear()


class Scale(MLReel):
    def construct(self):
        h = heading("Scale the numbers")
        inc = VGroup(label("income", size=26).set_width(1.2),
                     Rectangle(width=5.6, height=0.4, stroke_width=0, fill_color=T.FAILURE, fill_opacity=0.8))
        age = VGroup(label("age", size=26).set_width(0.6),
                     Rectangle(width=0.06, height=0.4, stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.9))
        for r in (inc, age):
            r[1].move_to(LEFT * 2.0, aligned_edge=LEFT)
            r[0].next_to(r[1], LEFT, buff=0.2)
        VGroup(inc, age).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(UP * 3.6)
        vl = VGroup(label("₹12,00,000", size=22, color=T.MUTED).next_to(inc[1], DOWN, buff=0.05).align_to(inc[1], RIGHT),
                    label("27", size=22, color=T.MUTED).next_to(age[1], RIGHT, buff=0.15))
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            self.play(GrowFromEdge(inc[1], LEFT), FadeIn(inc[0]), FadeIn(vl[0]), run_time=0.7)
            self.play(FadeIn(age), FadeIn(vl[1]), run_time=0.4)
            self.until(0.55)
            who = VGroup(*[tag(t, T.PROGRESS, 22) for t in ("KNN", "SVM", "PCA", "gradient descent")]).arrange(RIGHT, buff=0.12)
            who.move_to(UP * 2.2)
            self.play(FadeIn(who, shift=UP * 0.2), run_time=0.5)
        z = VGroup(Text("standardise: (x − mean) / std", font=T.FONT, font_size=28, color=T.SUCCESS),
                   Text("min-max: (x − min) / (max − min)", font=T.FONT, font_size=28, color=T.NORMAL))
        z.arrange(DOWN, buff=0.25).move_to(UP * 1.0)
        with self.voiceover("s2"):
            self.play(Write(z[0]), inc[1].animate.stretch_to_fit_width(1.6).align_to(inc[1], LEFT),
                      age[1].animate.stretch_to_fit_width(1.2).align_to(age[1], LEFT), FadeOut(vl), run_time=1.0)
            self.until(0.4)
            self.play(Write(z[1]), run_time=0.8)
            self.until(0.75)
            tr = tag("trees don't care", T.MUTED, 24).move_to(DOWN * 0.1)
            self.play(FadeIn(tr), run_time=0.4)
        with self.voiceover("s3"):
            rule = VGroup(mono_tag("scaler.fit(X_train)", T.SUCCESS, 26), mono_tag("scaler.transform(X_test)", T.NORMAL, 26))
            rule.arrange(DOWN, buff=0.15).move_to(DOWN * 1.2)
            self.play(FadeOut(tr), FadeIn(rule[0]), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(rule[1]), run_time=0.4)
        self.clear()


CODE = """df["hour"] = df["pickup"].dt.hour
df["weekend"] = df["pickup"].dt.dayofweek >= 5
df["dist_km"] = haversine(df.lat1, df.lon1,
                          df.lat2, df.lon2)
df = pd.get_dummies(df, columns=["city"])
df["fare"] = df["fare"].fillna(df["fare"].median())

X_tr = scaler.fit_transform(X_tr)
X_te = scaler.transform(X_te)"""


class Code(MLReel):
    def construct(self):
        h = heading("In pandas")
        code = CodeBlock(CODE, size=20, title="features.py").move_to(UP * 2.4)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([0, 1]), run_time=0.3)
            self.until(0.4)
            self.play(code.focus([2, 3]), run_time=0.3)
            self.until(0.6)
            self.play(code.focus(4), run_time=0.3)
            self.until(0.8)
            self.play(code.focus(5), run_time=0.3)
        with self.voiceover("c2"):
            self.play(code.focus(7, T.SUCCESS), run_time=0.3)
            self.until(0.5)
            self.play(code.focus(8, T.NORMAL), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Engineer real signals", T.SUCCESS), ("One-hot categories", T.NORMAL),
                          ("Scale numbers", T.PROGRESS), ("Fit on train only", T.FAILURE)],
                   "o2", "What feature would you engineer to\npredict a late food delivery?",
                   "Part 2: The perceptron", 19)
