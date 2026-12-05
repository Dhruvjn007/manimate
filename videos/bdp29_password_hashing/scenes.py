"""Backend Dev Playlist #29: Password hashing with bcrypt (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, CodeBlock, label, heading
from common.reel import Reel, Table, Meter, big_text, tag, mono_tag

T.apply(vertical=True)


def arrow_down(a, b, color=T.MUTED):
    return Arrow(a.get_bottom(), b.get_top(), buff=0.1, color=color, stroke_width=T.STROKE,
                 max_tip_length_to_length_ratio=0.3)


class Hook(Reel):
    def construct(self):
        t = Table(["email", "password"], [("asha@...", "sunshine12"), ("ravi@...", "123456"), ("meera@...", "ravi@1990")],
                  col_w=[2.6, 3.0], row_h=0.62, size=24).move_to(UP * 3.0)
        leak = tag("LEAKED", T.FAILURE, 30).move_to(UP * 1.2)
        with self.voiceover("h1"):
            self.play(FadeIn(t), run_time=0.6)
            self.until(0.5)
            self.play(*[t.cells[i][1].text.animate.set_color(T.FAILURE) for i in (1, 2, 3)], FadeIn(leak, scale=1.3),
                      run_time=0.6)
        targets = VGroup(*[tag(x, T.FAILURE, 24) for x in ("Gmail", "Instagram", "bank")]).arrange(RIGHT, buff=0.3)
        targets.move_to(DOWN * 0.1)
        with self.voiceover("h2"):
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in targets], lag_ratio=0.3), run_time=1.0)
        self.clear()


class Hash(Reel):
    def construct(self):
        h = heading("Store a hash")
        pw = mono_tag("sunshine12", T.NORMAL, 30).move_to(UP * 3.7)
        fn = Step("hash()", width=2.2, height=0.8, size=28, color=T.PROGRESS).move_to(UP * 2.5)
        dg = mono_tag("9f86d081884c7d65...", T.SUCCESS, 26).move_to(UP * 1.3)
        a1, a2 = arrow_down(pw, fn), arrow_down(fn, dg)
        back = CurvedArrow(dg.get_right() + RIGHT * 0.1, pw.get_right() + RIGHT * 0.1, angle=PI / 2, color=T.FAILURE,
                           stroke_width=T.STROKE)
        x = Cross(stroke_color=T.FAILURE, stroke_width=5).scale(0.25).move_to(back.point_from_proportion(0.5))
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(pw), run_time=0.5)
            self.until(0.35)
            self.play(GrowArrow(a1), FadeIn(fn), GrowArrow(a2), FadeIn(dg), run_time=0.9)
            self.until(0.75)
            self.play(Create(back), Create(x), run_time=0.6)
        cmp = tag("login: hash(typed) == stored?", T.SUCCESS, 26).move_to(DOWN * 0.2)
        with self.voiceover("a2"):
            self.play(FadeIn(cmp, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Rainbow(Reel):
    def construct(self):
        h = heading("Same password, same hash")
        t = Table(["user", "sha256(password)"], [("ravi", "8d969eef..."), ("kiran", "8d969eef..."), ("divya", "8d969eef...")],
                  col_w=[1.8, 3.8], row_h=0.62, size=24).move_to(UP * 3.0)
        pre = Table(["common pw", "hash"], [("123456", "8d969eef..."), ("password", "5e884898...")], col_w=[2.6, 2.8],
                    row_h=0.58, size=22).move_to(UP * 0.3)
        pl = label("precomputed table", size=22, color=T.MUTED).next_to(pre, UP, buff=0.1)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(t), run_time=0.6)
            self.until(0.3)
            self.play(*[t.cells[i][1].text.animate.set_color(T.PROGRESS) for i in (1, 2, 3)], run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(pre), FadeIn(pl), run_time=0.6)
        cr = tag("1 lookup: all 3 cracked", T.FAILURE, 26).move_to(DOWN * 1.35)
        with self.voiceover("r2"):
            self.play(pre.highlight(1, T.FAILURE), *[t.highlight(i, T.FAILURE) for i in (1, 2, 3)], run_time=0.7)
            self.play(FadeIn(cr, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Salt(Reel):
    def construct(self):
        h = heading("Add a salt")
        rows = VGroup()
        for user, salt, hsh in (("ravi", "x9Q2", "a41c07..."), ("kiran", "Lm7z", "f03b9e...")):
            r = VGroup(mono_tag("123456", T.NORMAL, 22), label("+", size=28), mono_tag(salt, T.PROGRESS, 22),
                       label("->", size=26), mono_tag(hsh, T.SUCCESS, 22)).arrange(RIGHT, buff=0.15)
            rows.add(VGroup(label(user, size=24, color=T.MUTED), r).arrange(DOWN, buff=0.12, aligned_edge=LEFT))
        rows.arrange(DOWN, buff=0.5).move_to(UP * 2.6)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(rows[0][0]), FadeIn(rows[0][1][:1]), run_time=0.5)
            self.play(FadeIn(rows[0][1][1:3]), run_time=0.5)
            self.play(FadeIn(rows[0][1][3:]), run_time=0.5)
        diff = tag("same password, different hashes", T.SUCCESS, 26).move_to(UP * 0.5)
        useless = tag("precomputed tables: useless", T.PROGRESS, 26).move_to(DOWN * 0.4)
        with self.voiceover("s2"):
            self.play(FadeIn(rows[1]), run_time=0.6)
            self.play(FadeIn(diff, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(useless, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Slow(Reel):
    def construct(self):
        h = heading("Slow on purpose")
        fast = Meter("SHA-256", width=3.6, color=T.FAILURE).move_to(UP * 3.2 + RIGHT * 0.5)
        fl = label("billions of guesses / s on a GPU", size=24, color=T.FAILURE).next_to(fast, DOWN, buff=0.2)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(fast), run_time=0.5)
            self.until(0.3)
            self.play(fast.set(1.0), run_time=0.6)
            self.play(FadeIn(fl), run_time=0.4)
        slow = Meter("bcrypt", width=3.6, color=T.SUCCESS).move_to(UP * 1.5 + RIGHT * 0.5)
        sl = label("~100 ms per guess (cost 12)", size=24, color=T.SUCCESS).next_to(slow, DOWN, buff=0.2)
        ok = tag("1 login: fine. Billions: hopeless", T.PROGRESS, 26).move_to(DOWN * 0.3)
        with self.voiceover("l2"):
            self.play(FadeIn(slow), run_time=0.3)
            self.play(slow.set(0.08), FadeIn(sl), run_time=1.2)
            self.until(0.65)
            self.play(FadeIn(ok, shift=UP * 0.2), run_time=0.5)
        self.clear()


class TwoCalls(Reel):
    def construct(self):
        h = heading("Two calls")
        su = CodeBlock("const h = await bcrypt.hash(pw, 12);\nawait db.save({ email, h });",
                       language="javascript", filename="signup.js", size=26).move_to(UP * 3.5)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(su), run_time=0.6)
            self.until(0.4)
            self.play(Create(su.mark(0, color=T.SUCCESS)), run_time=0.4)
        li = CodeBlock("const ok = await bcrypt\n  .compare(pw, user.hash);", language="javascript", filename="login.js",
                       size=26).move_to(UP * 1.75)
        parts = VGroup(*[Text(t, font="DejaVu Sans Mono", font_size=32, color=c) for t, c in
                         (("$2b", T.NORMAL), ("$12", T.PROGRESS), ("$R9h7cIPz0g..", "#B07CFF"), ("PST9/Pg..", T.SUCCESS))])
        parts.arrange(RIGHT, buff=0.02).move_to(DOWN * 0.1)
        if parts.width > 7.2:
            parts.scale_to_fit_width(7.2)
        names = VGroup(label("algo", size=24, color=T.NORMAL).next_to(parts[0], DOWN, buff=0.15),
                       label("cost", size=24, color=T.PROGRESS).next_to(parts[1], DOWN, buff=0.15),
                       label("salt", size=24, color="#B07CFF").next_to(parts[2], DOWN, buff=0.15),
                       label("hash", size=24, color=T.SUCCESS).next_to(parts[3], DOWN, buff=0.15))
        with self.voiceover("c2"):
            self.play(FadeIn(li, shift=UP * 0.2), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(parts), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(n) for n in names], lag_ratio=0.3), run_time=1.0)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Rules")
        items = VGroup(tag("never encrypt passwords", T.FAILURE, 26), tag("never invent your own", T.FAILURE, 26),
                       tag("argon2id or bcrypt", T.SUCCESS, 26), tag("raise the cost over time", T.PROGRESS, 26))
        items.arrange(DOWN, buff=0.35).move_to(UP * 2.3)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            for it, f in zip(items, (0.0, 0.3, 0.5, 0.75)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.45)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Store hashes, not passwords", T.NORMAL), ("Salt every user", T.PROGRESS),
                          ("Use a slow hash (bcrypt)", T.SUCCESS)], "CORS explained properly", 30)
