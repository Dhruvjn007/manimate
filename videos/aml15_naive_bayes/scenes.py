"""AI/ML Playlist #15: Naive Bayes (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Table, big_text, tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)


def sms(lines_txt, hl=(), width=6.6, color_hits=False):
    t2c = {w: T.FAILURE for w in hl} if color_hits else {}
    lines = VGroup(*[Text(l, font=T.FONT, font_size=30, color=T.FG, t2c=t2c) for l in lines_txt])
    lines.arrange(DOWN, buff=0.18, aligned_edge=LEFT)
    box = RoundedRectangle(width=width, height=lines.height + 0.6, corner_radius=0.25, stroke_color=T.MUTED,
                           stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
    return VGroup(box, lines.move_to(box))


MSG = ["Congratulations! You won ₹5", "lakh in a lottery, claim now."]
KEY = ("won", "lottery", "claim")


class Hook(MLReel):
    def construct(self):
        badge = series_badge(15).move_to(UP * 4.9)
        m = sms(MSG).move_to(UP * 3.5)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(m[0]), run_time=0.4)
            self.play(AddTextLetterByLetter(m[1], run_time=1.6))
            self.until(0.8)
            sp = tag("SPAM", T.FAILURE, 36).next_to(m, DOWN, buff=0.3)
            self.play(FadeIn(sp, scale=1.3), run_time=0.4)
        with self.voiceover("h2"):
            red = sms(MSG, KEY, color_hits=True).move_to(m)
            self.play(FadeIn(red), run_time=0.5)
            self.play(Circumscribe(red, color=T.FAILURE), run_time=0.8)
            self.until(0.6)
            t = big_text("Naive Bayes", T.SUCCESS, 46).move_to(UP * 0.6)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Bayes(MLReel):
    def construct(self):
        h = heading("Prior + evidence")
        bar = VGroup(Rectangle(width=1.4, height=0.7, stroke_width=0, fill_color=T.FAILURE, fill_opacity=0.7),
                     Rectangle(width=5.6, height=0.7, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.4))
        bar.arrange(RIGHT, buff=0).move_to(UP * 4.0)
        bl = VGroup(label("spam 20%", size=22).move_to(bar[0]), label("normal 80%", size=22).move_to(bar[1]))
        pl = label("prior", size=22, color=T.MUTED).next_to(bar, UP, buff=0.08).align_to(bar, LEFT)
        with self.voiceover("b1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(GrowFromEdge(bar, LEFT), FadeIn(bl), FadeIn(pl), run_time=0.8)
        tb = Table(["word", "in spam", "in normal"], [["won", "30%", "1%"], ["lottery", "25%", "0.5%"],
                                                     ["claim", "20%", "2%"]],
                   col_w=[2.0, 2.2, 2.4], row_h=0.65, size=26).move_to(UP * 2.0)
        with self.voiceover("b2"):
            self.play(FadeIn(tb.rows[0]), run_time=0.4)
            self.until(0.45)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in tb.rows[1:]], lag_ratio=0.3), run_time=0.9)
            self.until(0.7)
            self.play(tb.highlight(1, T.FAILURE, 0.25), run_time=0.4)
        f = VGroup(Text("P(spam | words)", font=T.FONT, font_size=32, color=T.FAILURE),
                   Text("∝", font=T.FONT, font_size=34, color=T.FG),
                   Text("P(spam) × P(words | spam)", font=T.FONT, font_size=30, color=T.FG)).arrange(RIGHT, buff=0.15)
        if f.width > 7.0:
            f.scale_to_fit_width(7.0)
        f.move_to(DOWN * 0.3)
        with self.voiceover("b3"):
            self.play(Write(f), run_time=1.2)
            self.until(0.6)
            self.play(Indicate(f[2], color=T.PROGRESS), run_time=0.6)
        self.clear()


class Naive(MLReel):
    def construct(self):
        h = heading("The naive part")
        ind = tag("assume words are independent", T.PROGRESS, 28).move_to(UP * 4.0)
        mult = Text("P(won) × P(lottery) × P(claim)", font=T.FONT, font_size=30, color=T.FG).move_to(UP * 3.1)
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(ind), run_time=0.5)
            self.until(0.55)
            self.play(Write(mult), run_time=0.8)
        sp = VGroup(label("spam:", size=30, color=T.FAILURE),
                    Text("0.2 × 0.3 × 0.25 × 0.2 = 0.003", font=T.FONT, font_size=30, color=T.FG)).arrange(RIGHT, buff=0.2)
        no = VGroup(label("normal:", size=30, color=T.SUCCESS),
                    Text("0.8 × 0.01 × 0.005 × 0.02 = 0.0000008", font=T.FONT, font_size=26, color=T.FG)
                    ).arrange(RIGHT, buff=0.2)
        for g in (sp, no):
            if g.width > 7.1:
                g.scale_to_fit_width(7.1)
        sp.move_to(UP * 1.9)
        no.move_to(UP * 1.1)
        with self.voiceover("n2"):
            self.play(FadeIn(sp, shift=UP * 0.1), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(no, shift=UP * 0.1), run_time=0.6)
            win = tag("Spam: 99.97%", T.FAILURE, 32).move_to(UP * 0.1)
            self.play(FadeIn(win, scale=0.9), run_time=0.4)
        with self.voiceover("n3"):
            nf = tag("false in real language...", T.MUTED, 24).move_to(DOWN * 0.8)
            self.play(FadeIn(nf), run_time=0.4)
            self.until(0.45)
            ok = tag("...but the ranking is usually right", T.SUCCESS, 24).move_to(DOWN * 1.55)
            self.play(FadeIn(ok), run_time=0.4)
        self.clear()


class Zero(MLReel):
    def construct(self):
        h = heading("The zero trap")
        p = Text("0.8 × 0.01 × 0 × 0.02 = 0", font=T.FONT, font_size=34, color=T.FG).move_to(UP * 3.6)
        zero = p[9]
        with self.voiceover("z1"):
            self.play(Write(h), Write(p), run_time=1.0)
            self.until(0.15)
            self.play(Indicate(zero, color=T.FAILURE, scale_factor=1.8), run_time=0.7)
            wipe = tag("one zero wipes out everything", T.FAILURE, 26).move_to(UP * 2.6)
            self.play(FadeIn(wipe), run_time=0.4)
            self.until(0.6)
            fix = VGroup(tag("Laplace smoothing", T.SUCCESS, 30), label("count + 1 for every word", size=26, color=T.MUTED))
            fix.arrange(DOWN, buff=0.15).move_to(UP * 1.2)
            self.play(FadeIn(fix, shift=UP * 0.2), run_time=0.5)
        self.clear()


CODE = """from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

vec = CountVectorizer()
X = vec.fit_transform(messages)
nb = MultinomialNB(alpha=1.0).fit(X, labels)

nb.predict(vec.transform(["You won a free iPhone"]))
# -> ['spam']"""


class Code(MLReel):
    def construct(self):
        h = heading("In scikit-learn")
        code = CodeBlock(CODE, size=20, title="spam_nb.py").move_to(UP * 2.4)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([3, 4]), run_time=0.4)
            self.until(0.35)
            self.play(code.focus(5, T.SUCCESS), run_time=0.4)
            self.until(0.55)
            a = tag("alpha = smoothing", T.PROGRESS, 26).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(a), run_time=0.4)
            self.until(0.75)
            self.play(code.focus([7, 8], T.FAILURE), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Prior × likelihoods", T.NORMAL), ("Assume words independent", T.PROGRESS),
                          ("Smooth away the zeros", T.SUCCESS), ("Fast text baseline", T.FAILURE)],
                   "o2", "In the review \"not good\", why does\nthe independence assumption break?",
                   "K-Means clustering, animated", 16)
