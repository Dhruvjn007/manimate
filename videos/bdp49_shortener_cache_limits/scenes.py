"""Backend Dev Playlist #49: URL shortener part 2, cache and rate limiting (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Cache, Step, Queue, CodeBlock, Request, label, heading
from common.reel import Reel, Meter, crowd, big_text, tag, mono_tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        cap = tag("Capstone 2/3", T.PROGRESS, 26).move_to(UP * 4.2)
        link = mono_tag("sho.rt/aZ3k9x2", T.SUCCESS, 30).move_to(UP * 3.2)
        clicks = crowd(48, 12, T.NORMAL, r=0.06, buff=0.14).move_to(UP * 2.1)
        db = Database("DB").scale(0.6).move_to(UP * 0.6 + LEFT * 1.5)
        cpu = Meter("CPU", width=2.4).move_to(UP * 0.6 + RIGHT * 1.6)
        with self.voiceover("h1"):
            self.play(FadeIn(cap), FadeIn(link), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(c) for c in clicks], lag_ratio=0.01), run_time=0.8)
            self.until(0.6)
            self.play(FadeIn(db), FadeIn(cpu), run_time=0.4)
            self.play(cpu.set(1.0), clicks.animate.set_color(T.FAILURE), run_time=0.9)
        self.clear()


class CacheScene(Reel):
    def construct(self):
        h = heading("Cache the redirects")
        code = CodeBlock('let url = await redis.get(code);\nif (!url) {\n  url = await db.longUrl(code);\n'
                         '  redis.set(code, url, "EX", 86400);\n}\nres.redirect(302, url);',
                         language="javascript", filename="redirect.js", size=26, max_width=7.5).move_to(UP * 2.6)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.4)
            self.play(Create(m := code.mark(0, color=T.SUCCESS)), run_time=0.4)
        fast = tag("hit: ~1 ms", T.SUCCESS, 26).move_to(DOWN * 0.6)
        with self.voiceover("c2"):
            self.play(FadeIn(fast), run_time=0.4)
            self.until(0.35)
            self.play(ReplacementTransform(m, code.mark(2, 3, color=T.PROGRESS)), run_time=0.5)
        self.clear()


class HitRate(Reel):
    def construct(self):
        h = heading("Hot links live in Redis")
        c = Cache("Redis").move_to(UP * 3.3 + LEFT * 1.6)
        db = Database("DB").scale(0.6).move_to(UP * 3.3 + RIGHT * 1.8)
        m = Meter("DB load", width=2.8, frac=1.0).move_to(UP * 1.8 + RIGHT * 0.4)
        ttl = tag("links rarely change: 1-day TTL", T.SUCCESS, 24).move_to(UP * 0.8)
        edit = tag("edited? delete the key", T.PROGRESS, 24).move_to(UP * 0.0)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(c), FadeIn(db), FadeIn(m), run_time=0.6)
            self.play(c.flash(True), m.set(0.05), run_time=0.9)
            self.until(0.45)
            self.play(FadeIn(ttl, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(edit, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Abuse(Reel):
    def construct(self):
        bot = tag("spam bot", T.FAILURE, 30).move_to(UP * 3.8)
        links = VGroup(*[mono_tag(f"sho.rt/{c}", T.FAILURE, 18) for c in ("x1", "x2", "x3", "x4", "x5", "x6")])
        links.arrange_in_grid(rows=2, cols=3, buff=0.2).move_to(UP * 2.4)
        ph = label("-> phishing pages", size=26, color=T.FAILURE).move_to(UP * 1.2)
        with self.voiceover("a1"):
            self.play(FadeIn(bot), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(l, scale=0.8) for l in links], lag_ratio=0.15), run_time=1.2)
            self.play(FadeIn(ph), run_time=0.4)
        self.clear()


class Limit(Reel):
    def construct(self):
        h = heading("Rate limit creation")
        code = CodeBlock('const key = `rl:${user}:${min}`;\nconst n = await redis.incr(key);\nif (n > 10)\n  return res.sendStatus(429);',
                         language="javascript", filename="create.js", size=26, max_width=7.5).move_to(UP * 3.2)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.5)
            self.play(Create(code.mark(1, color=T.PROGRESS)), run_time=0.4)
        reqs = VGroup(*[Request(T.SUCCESS if i < 10 else T.FAILURE).scale(0.7) for i in range(14)])
        reqs.arrange(RIGHT, buff=0.15).move_to(UP * 1.2)
        wall = tag("429 for the bot", T.FAILURE, 26).move_to(UP * 0.2)
        with self.voiceover("l2"):
            self.play(LaggedStart(*[FadeIn(r) for r in reqs], lag_ratio=0.08), run_time=1.2)
            self.play(FadeIn(wall, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Safety(Reel):
    def construct(self):
        h = heading("Two more touches")
        bl = tag("new URL vs domain blocklist", T.PROGRESS, 26).move_to(UP * 3.6)
        red = Step("redirect", width=2.0, height=0.7, size=24, color=T.SUCCESS).move_to(UP * 2.2 + LEFT * 2.2)
        q = Queue(4, None).scale(1.0).move_to(UP * 2.2 + RIGHT * 0.3)
        w = Step("stats worker", width=2.0, height=0.7, size=22).move_to(UP * 0.9 + RIGHT * 0.3)
        a1 = Arrow(red.get_right(), q.cells.get_left(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE)
        a2 = Arrow(q.cells.get_bottom(), w.get_top(), buff=0.08, color=T.MUTED, stroke_width=T.STROKE)
        fast = tag("redirects stay fast", T.SUCCESS, 24).move_to(DOWN * 0.3)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(bl), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(red), GrowArrow(a1), FadeIn(q), run_time=0.6)
            self.play(q.push(T.PROGRESS), q.push(T.PROGRESS), run_time=0.4)
            self.until(0.6)
            self.play(GrowArrow(a2), FadeIn(w), run_time=0.5)
            self.play(q.pop(), FadeIn(fast), run_time=0.4)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Cache redirects in Redis", T.SUCCESS), ("Rate limit creation", T.PROGRESS),
                          ("Blocklist + async clicks", T.NORMAL)], "Shortener 3: deploy", 50)
