"""System Design Playlist #19: Rate limiting / Tatkal (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Cache, Step, send, label, heading, text_panel
from common.reel import Reel, crowd, varrow, big_text, tag

T.apply(vertical=True)


def person_bot(bot=False):
    c = Client(None, color=T.FAILURE if bot else T.NORMAL).scale(0.95)
    c.name_label = label("Bot" if bot else "Person", size=24, color=T.FAILURE if bot else T.NORMAL)
    c.name_label.next_to(c.body, UP, buff=0.12)
    c.add(c.name_label)
    return c


class Hook(Reel):
    def construct(self):
        clock = tag("10:00 AM · TATKAL OPEN", T.PROGRESS, 30).move_to(UP * 4.4)
        people = crowd(32, 16, T.NORMAL, r=0.07).move_to(UP * 3.4)
        bots = crowd(32, 16, T.FAILURE, r=0.07).move_to(UP * 2.9)
        server = Server("IRCTC").scale(1.1).move_to(UP * 0.7)
        server.label_side(RIGHT)
        a = varrow(bots, server, start=bots.get_bottom(), end=server.body.get_top())
        with self.voiceover("h1"):
            self.play(FadeIn(clock), FadeIn(server), run_time=0.6)
            self.play(FadeIn(people, lag_ratio=0.02), run_time=0.7)
            self.until(0.55)  # "and so are bots"
            self.play(FadeIn(bots, lag_ratio=0.02), GrowArrow(a), run_time=0.7)
            self.play(LaggedStart(*[send(a, T.FAILURE, run_time=0.5) for _ in range(12)], lag_ratio=0.1),
                      server.set_status(T.PROGRESS), run_time=1.8)
        with self.voiceover("h2"):
            self.play(server.set_status(T.FAILURE), Wiggle(server), run_time=0.7)
            seats = tag("Seats: gone to bots", T.FAILURE, 28).move_to(DOWN * 1.0)
            self.play(FadeIn(seats), run_time=0.5)
        self.clear()


class Limit(Reel):
    def construct(self):
        p = person_bot(False).move_to(UP * 4.0 + LEFT * 1.8)
        b = person_bot(True).move_to(UP * 4.0 + RIGHT * 1.8)
        lim = Step("Rate limiter", width=3.0, height=0.8, size=28, color=T.PROGRESS).move_to(UP * 2.2)
        server = Server("Server").scale(1.0).move_to(UP * 0.3)
        server.label_side(RIGHT)
        pa = varrow(p, lim, start=p.body.get_bottom(), end=lim.get_top() + LEFT * 0.6)
        ba = varrow(b, lim, start=b.body.get_bottom(), end=lim.get_top() + RIGHT * 0.6)
        out = varrow(lim, server, start=lim.get_bottom(), end=server.body.get_top())
        with self.voiceover("a1"):
            self.play(FadeIn(p), FadeIn(b), run_time=0.5)
            self.play(FadeIn(lim), GrowArrow(pa), GrowArrow(ba), run_time=0.6)
            self.play(FadeIn(server), GrowArrow(out), run_time=0.5)
            self.until(0.5)  # "counts how many requests"
            self.play(send(pa, T.NORMAL, run_time=0.6), send(ba, T.FAILURE, run_time=0.6))
            self.play(send(out, T.NORMAL, run_time=0.6))

        rule = tag("10 requests / minute / user", T.PROGRESS, 26).move_to(DOWN * 1.3)
        pc = tag("3 / 10", T.SUCCESS, 24).next_to(pa, LEFT, buff=0.1)
        with self.voiceover("r1"):
            self.play(FadeIn(rule), run_time=0.5)
            self.until(0.45)
            for _ in range(3):
                self.play(send(pa, T.NORMAL, run_time=0.4), run_time=0.4)
                self.play(send(out, T.SUCCESS, run_time=0.4), run_time=0.4)
            self.play(FadeIn(pc), run_time=0.3)

        bc = tag("10 / 10", T.FAILURE, 24).next_to(ba, RIGHT, buff=0.1)
        with self.voiceover("r2"):
            self.play(LaggedStart(*[send(ba, T.FAILURE, run_time=0.4) for _ in range(10)], lag_ratio=0.12),
                      run_time=1.6)
            self.play(FadeIn(bc), run_time=0.3)
            self.until(0.45)  # "cut off after ten"
            self.play(LaggedStart(*[send(ba, T.FAILURE, run_time=0.5, lost_at=0.85) for _ in range(5)],
                                  lag_ratio=0.15), run_time=1.2)
            err = text_panel([("429 Too Many Requests", T.FAILURE)], mono=True, size=24, width=4.6).move_to(DOWN * 1.3)
            self.play(ReplacementTransform(rule, err), run_time=0.5)
        self.clear()


class Bucket(Reel):  # noqa: F811 (scene name from script.json)
    def construct(self):
        from common.components import Bucket as B
        h = heading("Token bucket")
        bucket = B(10, 5, "One user's bucket").scale(1.6).move_to(UP * 2.6)
        bucket.name_label.scale(1 / 1.6 * 1.0).next_to(bucket.body, DOWN, buff=0.15)
        req = tag("each request = 1 token", T.PROGRESS, 24).move_to(UP * 0.6)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(bucket), run_time=0.7)
            self.until(0.5)
            self.play(FadeIn(req), run_time=0.4)
            for _ in range(4):
                self.play(bucket.take(), run_time=0.3)
        with self.voiceover("t2"):
            refill = tag("refills: 1 token / 6 s", T.SUCCESS, 24).move_to(DOWN * 0.2)
            self.play(FadeIn(refill), bucket.refill(2), run_time=0.8)
            self.until(0.3)  # "a short burst is fine"
            burst = [bucket.take() for _ in range(bucket.count)]
            self.play(LaggedStart(*burst, lag_ratio=0.15), run_time=1.0)
            empty = tag("Empty: wait for refill", T.FAILURE, 24).move_to(DOWN * 1.0)
            self.play(FadeIn(empty), run_time=0.4)
            self.play(bucket.refill(1), run_time=0.6)
        self.clear()


class Keys(Reel):
    def construct(self):
        h = heading("Limit by what?")
        keys = VGroup(*[tag(t, T.NORMAL, 28) for t in ("User ID", "IP address", "API key")]).arrange(DOWN, buff=0.25)
        keys.move_to(UP * 3.0)
        extra = VGroup(*[tag(t, T.SUCCESS, 26) for t in ("Login", "Captcha", "OTP")]).arrange(RIGHT, buff=0.25)
        extra.move_to(UP * 0.6)
        with self.voiceover("k1"):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(k, shift=UP * 0.2) for k in keys], lag_ratio=0.3), run_time=1.0)
            self.until(0.45)  # "bots keep switching IPs"
            self.play(Indicate(keys[1], color=T.FAILURE), run_time=0.7)
            self.until(0.65)
            self.play(LaggedStart(*[FadeIn(e, shift=UP * 0.2) for e in extra], lag_ratio=0.3), run_time=0.9)
        self.clear()


class Shared(Reel):
    def construct(self):
        bot = person_bot(True).move_to(UP * 4.0)
        lims = VGroup(*[Step(f"Limiter {i + 1}", width=2.0, height=0.7, size=24, color=T.PROGRESS)
                        for i in range(3)]).arrange(RIGHT, buff=0.3).move_to(UP * 2.2)
        redis = Cache("Redis: shared counts").scale(1.2).move_to(UP * 0.4)
        ins = VGroup(*[varrow(bot, l, start=bot.body.get_bottom(), end=l.get_top()) for l in lims])
        outs = VGroup(*[varrow(l, redis, start=l.get_bottom(), end=redis.body.get_top()) for l in lims])
        with self.voiceover("d1"):
            self.play(FadeIn(bot), FadeIn(lims), *[GrowArrow(a) for a in ins], run_time=0.8)
            self.play(*[send(a, T.FAILURE, run_time=0.6) for a in ins])
            self.until(0.35)  # "shared ... Redis"
            self.play(FadeIn(redis), *[GrowArrow(a) for a in outs], run_time=0.6)
            self.play(*[send(a, T.PROGRESS, run_time=0.6) for a in outs])
            count = tag("bot total: 30 / 10  BLOCKED", T.FAILURE, 24).move_to(DOWN * 1.2)
            self.play(redis.flash(False), FadeIn(count), run_time=0.7)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Cap requests per user", T.PROGRESS), ("Token bucket: burst + refill", T.SUCCESS),
                          ("Over the limit: 429", T.FAILURE)],
                   "API gateway and reverse proxy", 20)
