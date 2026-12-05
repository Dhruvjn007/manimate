"""Backend Dev Playlist #33: Caching layers (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Database, Cache, CDN, Step, CodeBlock, Request, label, heading
from common.reel import Reel, Meter, big_text, tag, mono_tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        db = Database("DB").move_to(UP * 2.2)
        cpu = Meter("DB CPU", width=3.4).move_to(UP * 0.5 + RIGHT * 0.4)
        reqs = VGroup(*[Request(T.NORMAL).scale(0.6) for _ in range(12)]).arrange(RIGHT, buff=0.2).move_to(UP * 4.2)
        with self.voiceover("h1"):
            self.play(FadeIn(db), FadeIn(cpu), FadeIn(reqs), run_time=0.5)
            self.play(LaggedStart(*[r.animate.move_to(db.body.get_top()).set_opacity(0) for r in reqs], lag_ratio=0.1),
                      cpu.set(0.95), run_time=2.4)
        idea = big_text("Remember the answer", T.SUCCESS, 36).move_to(DOWN * 0.8)
        with self.voiceover("h2"):
            self.play(Wiggle(db.body), run_time=0.7)
            self.until(0.5)
            self.play(Write(idea), run_time=0.7)
        self.clear()


class Layers(Reel):
    def construct(self):
        h = heading("Layers of cache")
        names = [("browser cache", T.NORMAL), ("CDN (near users)", T.PROGRESS), ("app cache: Redis", T.SUCCESS),
                 ("DB memory cache", "#B07CFF")]
        ys = [3.5, 2.45, 1.4, 0.35]
        layers = VGroup(*[Step(n, width=4.2, height=0.75, size=24, color=c).move_to([-0.6, y, 0])
                          for (n, c), y in zip(names, ys)])
        db = Database(None).scale(0.5).move_to([-0.6, -0.75, 0])
        hits = VGroup(*[label(t, size=22, color=T.SUCCESS).next_to(l, RIGHT, buff=0.25)
                        for t, l in zip(("hit: 40%", "hit: 35%", "hit: 20%", "hit: 4%"), layers)])
        with self.voiceover("l1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.25)
            self.play(FadeIn(layers[0]), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(hits[0]), Flash(layers[0], color=T.SUCCESS), run_time=0.6)
        with self.voiceover("l2"):
            self.play(FadeIn(layers[1]), FadeIn(hits[1]), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(layers[2]), FadeIn(hits[2]), run_time=0.5)
        left = tag("only ~1% reach the disk", T.SUCCESS, 24).move_to(DOWN * 1.55)
        with self.voiceover("l3"):
            self.play(FadeIn(layers[3]), FadeIn(hits[3]), FadeIn(db), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(left, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Headers(Reel):
    def construct(self):
        h = heading("HTTP caching headers")
        cc = mono_tag("Cache-Control: public, max-age=60", T.SUCCESS, 24).move_to(UP * 3.5)
        cl = label("anyone may reuse it for 60 s", size=24, color=T.MUTED).next_to(cc, DOWN, buff=0.15)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(cc, shift=DOWN * 0.2), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(cl), run_time=0.4)
        q = mono_tag('If-None-Match: "v42"', T.NORMAL, 24).move_to(UP * 1.7)
        r = mono_tag("304 Not Modified (no body)", T.SUCCESS, 24).move_to(UP * 0.8)
        with self.voiceover("c2"):
            self.until(0.2)
            self.play(FadeIn(q, shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(r, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Aside(Reel):
    def construct(self):
        h = heading("Cache-aside")
        code = CodeBlock('const k = `product:${id}`;\nlet p = await redis.get(k);\nif (!p) {\n'
                         '  p = await db.products.find(id);\n  await redis.set(k, p, "EX", 300);\n}\nreturn p;',
                         language="javascript", filename="product.js", size=26).move_to(UP * 2.5)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.4)
            self.play(Create(m := code.mark(0, 1, color=T.SUCCESS)), run_time=0.5)
        nxt = tag("next request: a hit", T.SUCCESS, 26).move_to(DOWN * 0.6)
        with self.voiceover("a2"):
            self.play(ReplacementTransform(m, m2 := code.mark(3, color=T.PROGRESS)), run_time=0.4)
            self.until(0.35)
            self.play(ReplacementTransform(m2, code.mark(4, color=T.PROGRESS)), run_time=0.4)
            self.until(0.75)
            self.play(FadeIn(nxt, shift=UP * 0.2), run_time=0.5)
        self.clear()


class HitRate(Reel):
    def construct(self):
        h = heading("Hit rate")
        m = Meter("hit rate", width=3.6, color=T.SUCCESS).move_to(UP * 3.4 + RIGHT * 0.4)
        dots = VGroup(*[Request(T.SUCCESS if i else T.FAILURE).scale(0.7) for i in range(20)])
        dots.arrange_in_grid(rows=2, cols=10, buff=0.2).move_to(UP * 2.0)
        one = tag("DB sees 1 in 20", T.SUCCESS, 28).move_to(UP * 0.6)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(m), run_time=0.5)
            self.play(m.set(0.95), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.05), run_time=1.4)
            self.until(0.6)
            self.play(FadeIn(one, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("The costs")
        a = VGroup(label("cache", size=24, color=T.MUTED), tag("Rs 999", T.FAILURE, 30)).arrange(DOWN, buff=0.15)
        b = VGroup(label("database", size=24, color=T.MUTED), tag("Rs 799", T.SUCCESS, 30)).arrange(DOWN, buff=0.15)
        VGroup(a, b).arrange(RIGHT, buff=1.4).move_to(UP * 3.3)
        stale = label("stale until it expires", size=24, color=T.FAILURE).move_to(UP * 2.2)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(b), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(a), run_time=0.5)
            self.play(FadeIn(stale), run_time=0.4)
        db = Database("DB").scale(0.6).move_to(DOWN * 0.7)
        key = tag("hot key expired", T.PROGRESS, 24).move_to(UP * 1.2)
        swarm = VGroup(*[Request(T.FAILURE).scale(0.5).move_to([-3.2 + 0.4 * i, 0.4, 0]) for i in range(17)])
        st = tag("cache stampede", T.FAILURE, 26).move_to(DOWN * 1.7)
        with self.voiceover("f2"):
            self.play(FadeIn(key), FadeIn(db), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(swarm), run_time=0.3)
            self.play(*[s.animate.move_to(db.body.get_top()) for s in swarm], run_time=0.8)
            self.play(FadeIn(st), Wiggle(db.body), run_time=0.7)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Don't cache everything")
        items = VGroup(tag("private data in a shared CDN", T.FAILURE, 26), tag("cheap to compute", T.MUTED, 26),
                       tag("changes every second", T.MUTED, 26)).arrange(DOWN, buff=0.4).move_to(UP * 2.4)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            for it, f in zip(items, (0.05, 0.4, 0.6)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.45)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Browser, CDN, Redis, DB", T.NORMAL), ("Cache-aside pattern", T.SUCCESS),
                          ("Price: stale data", T.FAILURE)], "Cache invalidation strategies", 34)
