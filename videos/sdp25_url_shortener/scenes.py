"""System Design Playlist #25: Design a URL shortener (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, Cache, LoadBalancer, Step, send, label, heading, text_panel
from common.reel import Reel, Meter, varrow, big_text, tag

T.apply(vertical=True)


def url_box(text, color=T.NORMAL, size=24):
    t = Text(text, font="DejaVu Sans Mono", font_size=size, color=T.FG)
    if t.width > 6.4:
        t.scale_to_fit_width(6.4)
    box = RoundedRectangle(width=t.width + 0.5, height=t.height + 0.45, corner_radius=0.2, stroke_color=color,
                           stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    return VGroup(box, t.move_to(box))


class Hook(Reel):
    def construct(self):
        long = url_box("shop.example.com/sale/diwali?ref=ig&id=88213", T.MUTED, 24)
        long.move_to(UP * 3.6)
        short = url_box("sho.rt/4c93", T.SUCCESS, 40).move_to(UP * 1.4)
        a = Arrow(long.get_bottom(), short.get_top(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE)
        with self.voiceover("h1"):
            self.play(FadeIn(long), run_time=0.6)
            self.play(GrowArrow(a), FadeIn(short, scale=0.8), run_time=0.8)
            self.until(0.6)
            q = big_text("How would you design it?", T.PROGRESS, 32).move_to(DOWN * 0.6)
            self.play(Write(q), run_time=0.8)
        self.clear()


class Reqs(Reel):
    def construct(self):
        h = heading("1. Requirements")
        reqs = VGroup(*[tag(t, T.NORMAL, 26) for t in ("Long link → short link", "Short link → redirect",
                                                      "Fast", "Never lose a link")])
        reqs.arrange(DOWN, buff=0.2).move_to(UP * 2.8)
        with self.voiceover("q1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.15, 0.4, 0.7, 0.82)):
                self.until(frac)
                self.play(FadeIn(reqs[i], shift=UP * 0.2), run_time=0.4)
        est = VGroup(tag("10 crore new links / month", T.PROGRESS, 24), tag("~100 clicks per link", T.PROGRESS, 24))
        est.arrange(DOWN, buff=0.15).move_to(UP * 0.4)
        reads = Meter("Reads", width=2.8, frac=0.95, color=T.SUCCESS)
        writes = Meter("Writes", width=2.8, frac=0.04, color=T.NORMAL)
        bars = VGroup(reads, writes).arrange(DOWN, buff=0.2, aligned_edge=RIGHT).move_to(DOWN * 1.2 + RIGHT * 0.4)
        with self.voiceover("q2"):
            self.play(FadeIn(est[0]), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(est[1]), run_time=0.5)
            self.until(0.65)  # "read-heavy"
            self.play(FadeIn(bars), run_time=0.6)
        self.clear()


class Api(Reel):
    def construct(self):
        h = heading("2. APIs")
        post = text_panel([("POST /shorten", T.PROGRESS), ("{ url: \"https://...\" }", T.FG),
                           ("→ { code: \"4c93\" }", T.SUCCESS)], mono=True, size=24, width=6.2).move_to(UP * 3.0)
        get = text_panel([("GET /4c93", T.PROGRESS), ("→ 301 redirect to long URL", T.SUCCESS)],
                         mono=True, size=24, width=6.2).move_to(UP * 0.8)
        with self.voiceover("a1"):
            self.play(Write(h), run_time=0.5)
            self.play(FadeIn(post), run_time=0.7)
            self.until(0.5)
            self.play(FadeIn(get), run_time=0.7)
        self.clear()


class Codes(Reel):
    def construct(self):
        h = heading("3. The short code")
        slots = VGroup(*[Square(0.7, stroke_color=T.SUCCESS, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
                         for _ in range(7)]).arrange(RIGHT, buff=0.1).move_to(UP * 3.6)
        sets = VGroup(tag("a–z", T.NORMAL, 26), tag("A–Z", T.NORMAL, 26), tag("0–9", T.NORMAL, 26)).arrange(RIGHT, buff=0.3)
        sets.move_to(UP * 2.5)
        total = tag("62⁷ ≈ 3.5 lakh crore codes", T.SUCCESS, 28).move_to(UP * 1.5)
        with self.voiceover("c1"):
            self.play(Write(h), LaggedStart(*[FadeIn(s) for s in slots], lag_ratio=0.1), run_time=0.9)
            self.until(0.25)
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in sets], lag_ratio=0.3), run_time=0.9)
            self.until(0.55)
            self.play(FadeIn(total), run_time=0.6)

        hashx = tag("hash(link): can collide", T.FAILURE, 24).move_to(UP * 0.4)
        conv = text_panel([("id 1000001  →  base62  →  4c93", T.SUCCESS)], mono=True, size=22, width=6.4).move_to(DOWN * 0.6)
        with self.voiceover("c2"):
            self.play(FadeIn(hashx), run_time=0.5)
            self.until(0.4)  # "a counter"
            self.play(FadeIn(conv), run_time=0.6)
            letters = "4c93"
            fills = VGroup(*[label(ch, size=34, color=T.SUCCESS).move_to(slots[3 + i]) for i, ch in enumerate(letters)])
            self.play(LaggedStart(*[FadeIn(f) for f in fills], lag_ratio=0.2), run_time=0.8)

        ranges = VGroup(*[VGroup(Server(None).scale(0.55), tag(r, T.PROGRESS, 22)).arrange(DOWN, buff=0.1)
                          for r in ("1 – 1M", "1M – 2M", "2M – 3M")]).arrange(RIGHT, buff=0.35).move_to(UP * 0.0)
        with self.voiceover("c3"):
            self.play(FadeOut(hashx), FadeOut(conv), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in ranges], lag_ratio=0.3), run_time=1.0)
            own = label("each hands out its own range", size=24, color=T.PROGRESS).move_to(DOWN * 1.2)
            self.play(FadeIn(own), run_time=0.4)
        self.clear()


class Arch(Reel):
    def construct(self):
        user = Client("Clicker").scale(0.75).move_to(UP * 4.5)
        user.label_side(RIGHT)
        lb = LoadBalancer(None).scale(0.8).move_to(UP * 3.45)
        app = VGroup(*[Server(None) for _ in range(3)]).scale(0.6).arrange(RIGHT, buff=0.4).move_to(UP * 2.25)
        cache = Cache("Redis").scale(1.0).move_to(UP * 0.75 + LEFT * 1.8)
        kv = Database(None).scale(0.75).move_to(UP * 0.75 + RIGHT * 1.8)
        kv.name_label = label("Key-value store", size=24).next_to(kv.body, DOWN, buff=0.12)
        kv.add(kv.name_label)
        a1 = varrow(user, lb)
        a2 = varrow(lb, app, start=lb.body.get_bottom(), end=app.get_top())
        a3 = varrow(app, cache, start=app.get_bottom() + LEFT * 0.3, end=cache.body.get_top())
        a4 = varrow(app, kv, start=app.get_bottom() + RIGHT * 0.3, end=kv.body.get_top())
        with self.voiceover("s1"):
            self.play(FadeIn(kv), run_time=0.5)
            from common.reel import Table
            pairs = Table(["code", "long link"], [["4c93", "shop.example.com/..."], ["9xQ", "news.site/..."]],
                          col_w=[1.2, 3.0], size=22).move_to(DOWN * 1.3)
            self.play(FadeIn(pairs), run_time=0.6)
            self.play(FadeIn(user), FadeIn(lb), FadeIn(app), GrowArrow(a1), GrowArrow(a2), GrowArrow(a4), run_time=0.8)

        with self.voiceover("s2"):
            self.play(FadeIn(cache), GrowArrow(a3), FadeOut(pairs), run_time=0.6)
            self.play(send(a1, T.NORMAL, run_time=0.5))
            self.play(send(a2, T.NORMAL, run_time=0.5))
            self.play(send(a3, T.SUCCESS, run_time=0.5), cache.flash(True))
            hit = tag("Hot links: cache hit", T.SUCCESS, 24).move_to(DOWN * 1.3)
            self.play(FadeIn(hit), run_time=0.4)

        r301 = tag("301: permanent (browser remembers)", T.NORMAL, 22)
        r302 = tag("302: temporary (count every click)", T.PROGRESS, 22)
        rr = VGroup(r301, r302).arrange(DOWN, buff=0.15).move_to(DOWN * 1.35)
        with self.voiceover("s3"):
            self.play(FadeOut(hit), send(a1, T.SUCCESS, run_time=0.6, reverse=True))
            self.play(FadeIn(r301), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(r302), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Counter ranges → base62 codes", T.SUCCESS), ("Key-value store", T.NORMAL),
                          ("Cache for hot links", T.PROGRESS), ("301 / 302 redirects", T.MUTED)],
                   "Design WhatsApp", 26)
