"""Backend Dev Playlist #32: Rate limiting, token bucket and sliding window (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Database, Step, Bucket, CodeBlock, Request, send, label, heading
from common.reel import Reel, crowd, big_text, tag, mono_tag

T.apply(vertical=True)
X0, X1 = -3.3, 3.3          # timeline 0:00 .. 2:00


def axis(y):
    line = Line([X0, y, 0], [X1, y, 0], color=T.MUTED, stroke_width=2)
    ticks = VGroup(*[label(t, size=20, color=T.MUTED).move_to([x, y - 0.3, 0])
                     for t, x in (("0:00", X0), ("1:00", 0), ("2:00", X1))])
    boundary = DashedLine([0, y - 0.1, 0], [0, y + 1.6, 0], color=T.MUTED, stroke_width=2)
    return VGroup(line, ticks, boundary)


def burst(xs, y, color=T.SUCCESS):
    return VGroup(*[Dot(radius=0.07, color=color).move_to([x, y + 0.2 + 0.18 * (i % 5), 0]) for i, x in enumerate(xs)])


def xs_around(c, n=10, spread=0.5):
    return [c - spread / 2 + spread * i / (n - 1) for i in range(n)]


class Hook(Reel):
    def construct(self):
        ep = Step("/send-otp", width=2.6, height=0.85, size=28).move_to(UP * 2.3)
        bot = tag("bot", T.FAILURE, 28).move_to(UP * 4.0 + LEFT * 2.4)
        a = Arrow(bot.get_bottom(), ep.get_left(), buff=0.1, color=T.FAILURE, stroke_width=T.STROKE)
        bill = tag("SMS bill: Rs 2,000 / minute", T.FAILURE, 28).move_to(UP * 0.6)
        with self.voiceover("h1"):
            self.play(FadeIn(ep), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(bot), GrowArrow(a), run_time=0.5)
            self.play(LaggedStart(*[send(a, T.FAILURE, 0.4, scale=0.7) for _ in range(20)], lag_ratio=0.1), run_time=2.4)
            self.play(FadeIn(bill, scale=0.9), run_time=0.5)
        self.clear()


class Basics(Reel):
    def construct(self):
        h = heading("Limit per key")
        keys = VGroup(mono_tag("user 42", T.NORMAL, 24), mono_tag("+91 98290...", T.NORMAL, 24),
                      mono_tag("IP 49.36.x.x", T.NORMAL, 24)).arrange(RIGHT, buff=0.2).move_to(UP * 3.6)
        lim = tag("5 OTPs per 10 min", T.PROGRESS, 30).move_to(UP * 2.4)
        with self.voiceover("b1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(k, shift=UP * 0.2) for k in keys], lag_ratio=0.3), run_time=1.0)
            self.until(0.75)
            self.play(FadeIn(lim, shift=UP * 0.2), run_time=0.5)
        r = VGroup(mono_tag("429 Too Many Requests", T.FAILURE, 26), mono_tag("Retry-After: 600", T.MUTED, 24))
        r.arrange(DOWN, buff=0.2).move_to(UP * 0.8)
        with self.voiceover("b2"):
            self.play(FadeIn(r[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(r[1], shift=UP * 0.2), run_time=0.5)
        self.clear()


class Fixed(Reel):
    def construct(self):
        h = heading("Fixed window")
        y = 2.0
        ax = axis(y)
        w1 = Rectangle(width=-X0, height=1.6, stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.12).move_to([X0 / 2, y + 0.8, 0])
        w2 = Rectangle(width=X1, height=1.6, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.12).move_to([X1 / 2, y + 0.8, 0])
        c1 = label("count resets", size=22, color=T.MUTED).move_to([0, y + 1.85, 0])
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(ax), run_time=0.5)
            self.play(FadeIn(w1), FadeIn(w2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(c1), run_time=0.4)
        b1, b2 = burst(xs_around(-0.35), y), burst(xs_around(0.35), y)
        n1 = label("10/10 ok", size=22, color=T.SUCCESS).move_to([-1.8, y + 1.3, 0])
        n2 = label("10/10 ok", size=22, color=T.SUCCESS).move_to([1.8, y + 1.3, 0])
        twenty = tag("20 requests in 2 s", T.FAILURE, 28).move_to(UP * 0.4)
        with self.voiceover("f2"):
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.3) for d in b1], lag_ratio=0.08), FadeIn(n1), run_time=0.9)
            self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.3) for d in b2], lag_ratio=0.08), FadeIn(n2), run_time=0.9)
            self.until(0.75)
            self.play(FadeIn(twenty, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Sliding(Reel):
    def construct(self):
        h = heading("Sliding window")
        y = 2.0
        ax = axis(y)
        b1, b2 = burst(xs_around(-0.35), y), burst(xs_around(0.35), y)
        win = Rectangle(width=X1, height=1.7, stroke_color=T.PROGRESS, stroke_width=3, fill_color=T.PROGRESS,
                        fill_opacity=0.12).move_to([X0 + X1 / 2 - 1.0, y + 0.85, 0])
        wl = label("last 60 s", size=22, color=T.PROGRESS).next_to(win, UP, buff=0.08)
        wl.add_updater(lambda m: m.next_to(win, UP, buff=0.08))
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(ax), FadeIn(b1), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(win), FadeIn(wl), run_time=0.5)
            self.play(win.animate.move_to([0.6 - X1 / 2, y + 0.85, 0]), run_time=1.2)
        blocked = tag("second burst: blocked", T.SUCCESS, 28).move_to(UP * 0.4)
        with self.voiceover("s2"):
            self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.3) for d in b2], lag_ratio=0.08), run_time=0.9)
            self.play(b2.animate.set_color(T.FAILURE), run_time=0.4)
            self.play(FadeIn(blocked, shift=UP * 0.2), run_time=0.5)
        wl.clear_updaters()
        self.clear()


class TokenBucket(Reel):
    def construct(self):
        h = heading("Token bucket")
        b = Bucket(10, 5, None).scale(1.4).move_to(UP * 2.6)
        info = VGroup(tag("holds 10", T.NORMAL, 24), tag("refill 1 / s", T.SUCCESS, 24)).arrange(DOWN, buff=0.2)
        info.next_to(b, RIGHT, buff=0.4)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(b), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(info), run_time=0.5)
        reqs = VGroup(*[Request(T.NORMAL) for _ in range(6)]).arrange(RIGHT, buff=0.3).move_to(UP * 0.6)
        rej = tag("no token: 429", T.FAILURE, 26).move_to(DOWN * 0.6)
        with self.voiceover("t2"):
            self.play(FadeIn(reqs), run_time=0.3)
            for _ in range(8):
                self.play(b.take(), run_time=0.12)
            self.play(b.refill(1), run_time=0.4)
            for _ in range(3):
                self.play(b.take(), run_time=0.12)
            self.play(reqs[-1].animate.set_color(T.FAILURE), FadeIn(rej, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            self.play(b.refill(2), run_time=0.6)
        self.clear()


class RedisCode(Reel):
    def construct(self):
        h = heading("With Redis")
        code = CodeBlock('const key = `rl:${user}:${minute}`;\nconst n = await redis.incr(key);\n'
                         'if (n === 1) redis.expire(key, 60);\nif (n > LIMIT) {\n  res.set("Retry-After", "60");\n'
                         '  return res.sendStatus(429);\n}', language="javascript", filename="ratelimit.js",
                         size=24).move_to(UP * 2.5)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.25)
            self.play(Create(m := code.mark(0, 1)), run_time=0.4)
            self.until(0.65)
            self.play(ReplacementTransform(m, m2 := code.mark(2)), run_time=0.4)
        atomic = tag("INCR is atomic", T.SUCCESS, 26).move_to(DOWN * 0.6)
        with self.voiceover("c2"):
            self.play(ReplacementTransform(m2, code.mark(3, 6, color=T.FAILURE)), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(atomic, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Two mistakes")
        servers = VGroup(*[VGroup(Server(None).scale(0.45), label("10", size=20, color=T.PROGRESS)).arrange(DOWN, buff=0.08)
                           for _ in range(5)]).arrange(RIGHT, buff=0.35).move_to(UP * 3.3)
        five = tag("real limit: 50", T.FAILURE, 26).move_to(UP * 2.0)
        redis = Database("shared Redis").scale(0.55).move_to(UP * 0.9)
        redis.label_side(RIGHT)
        with self.voiceover("x1"):
            self.play(Write(h), FadeIn(servers), run_time=0.6)
            self.until(0.35)
            self.play(FadeIn(five), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(redis), run_time=0.5)
        college = crowd(40, 10, T.NORMAL, r=0.06, buff=0.12).move_to(DOWN * 0.6)
        ip = mono_tag("all behind IP 49.36.1.1", T.PROGRESS, 22).next_to(college, DOWN, buff=0.15)
        with self.voiceover("x2"):
            self.play(FadeIn(college), FadeIn(ip), run_time=0.6)
            self.until(0.35)
            self.play(college[0].animate.set_color(T.FAILURE), run_time=0.3)
            self.play(college.animate.set_color(T.FAILURE), run_time=0.6)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Limit per key, reply 429", T.NORMAL), ("Sliding window: no edge bursts", T.PROGRESS),
                          ("Token bucket: controlled bursts", T.SUCCESS), ("Shared counters (Redis)", T.FAILURE)],
                   "Caching layers", 33)
