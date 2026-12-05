"""Backend Dev Playlist #30: CORS explained properly (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Step, send, label, heading, text_panel
from common.reel import Reel, Lifelines, big_text, tag, mono_tag

T.apply(vertical=True)
MONO = "DejaVu Sans Mono"


def show(scene, m, rt=0.45):
    scene.play(GrowArrow(m.arrow), *([FadeIn(m[1])] if len(m) > 1 else []), run_time=rt)


class Hook(Reel):
    def construct(self):
        pm = VGroup(Step("Postman", width=2.4, height=0.8, size=26, color=T.SUCCESS), tag("200 OK", T.SUCCESS, 26))
        pm.arrange(RIGHT, buff=0.4).move_to(UP * 3.8)
        con = text_panel([("Console", T.MUTED), ("Access to fetch at api.shop.in", T.FAILURE),
                          ("from origin app.shop.in", T.FAILURE), ("has been blocked by CORS policy", T.FAILURE)],
                         T.FAILURE, mono=True, size=22).move_to(UP * 1.9)
        with self.voiceover("h1"):
            self.play(FadeIn(pm), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(con, shift=UP * 0.2), run_time=0.6)
        br = Client("Browser").scale(0.8).move_to(DOWN * 0.2 + LEFT * 2.4)
        api = Server("API").scale(0.6).move_to(DOWN * 0.2 + RIGHT * 2.4)
        api.shift(UP * (br.body.get_center()[1] - api.body.get_center()[1]))
        a = Arrow(api.body.get_left(), br.body.get_right(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.12)
        wall = Rectangle(width=0.2, height=1.1, stroke_width=0, fill_color=T.FAILURE, fill_opacity=0.7)
        wall.move_to(br.body.get_right() + RIGHT * 0.45)
        with self.voiceover("h2"):
            self.play(FadeIn(br), FadeIn(api), GrowArrow(a), FadeIn(wall), run_time=0.6)
            self.play(send(a, T.SUCCESS, 1.0, lost_at=0.8), run_time=1.0)
        self.clear()


class Origin(Reel):
    def construct(self):
        h = heading("What's an origin?")
        parts = VGroup(*[Text(t, font=MONO, font_size=34, color=c) for t, c in
                         (("https://", T.NORMAL), ("app.shop.in", T.PROGRESS), (":443", T.SUCCESS))]).arrange(RIGHT, buff=0.1)
        parts.move_to(UP * 3.4)
        names = VGroup(label("scheme", size=24, color=T.NORMAL).next_to(parts[0], DOWN, buff=0.2),
                       label("host", size=24, color=T.PROGRESS).next_to(parts[1], DOWN, buff=0.2),
                       label("port", size=24, color=T.SUCCESS).next_to(parts[2], DOWN, buff=0.2))
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(parts), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(n) for n in names], lag_ratio=0.3), run_time=1.0)
        a = mono_tag("app.shop.in", T.NORMAL, 26).move_to(UP * 1.4 + LEFT * 2.0)
        b = mono_tag("api.shop.in", T.PROGRESS, 26).move_to(UP * 1.4 + RIGHT * 2.0)
        ne = label("!=", size=32, color=T.FAILURE).move_to(UP * 1.4)
        diff = tag("different origins", T.FAILURE, 28).move_to(UP * 0.3)
        with self.voiceover("g2"):
            self.play(FadeIn(a), FadeIn(b), run_time=0.5)
            self.play(FadeIn(ne, scale=1.4), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(diff, shift=UP * 0.2), run_time=0.5)
        self.clear()


class SOP(Reel):
    def construct(self):
        h = heading("Why browsers care")
        evil = Client("evil.com tab", color=T.FAILURE).move_to(UP * 3.2 + LEFT * 2.3)
        bank = Server("Bank API").scale(0.7).move_to(UP * 3.2 + RIGHT * 2.3)
        bank.shift(UP * (evil.body.get_center()[1] - bank.body.get_center()[1]))
        c = evil.body.get_center()[1]
        req = Arrow([evil.body.get_right()[0], c + 0.2, 0], [bank.body.get_left()[0], c + 0.2, 0], buff=0.15,
                    color=T.FAILURE, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.12)
        cookie = tag("+ your bank cookie", T.PROGRESS, 24).move_to(UP * 1.9)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(bank), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(evil), run_time=0.4)
            self.until(0.5)
            self.play(GrowArrow(req), send(req, T.FAILURE, 0.8), run_time=0.8)
            self.play(FadeIn(cookie), run_time=0.4)
        res = Arrow([bank.body.get_left()[0], c - 0.2, 0], [evil.body.get_right()[0], c - 0.2, 0], buff=0.15,
                    color=T.MUTED, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.12)
        lock = tag("response locked: can't read", T.SUCCESS, 26).move_to(UP * 0.9)
        with self.voiceover("s2"):
            self.play(GrowArrow(res), send(res, T.PROGRESS, 1.0, lost_at=0.8), run_time=1.0)
            self.play(FadeIn(lock, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Headers(Reel):
    def construct(self):
        h = heading("CORS headers")
        ll = Lifelines(["Browser", "API"], top=4.1, bottom=0.6)
        m1 = ll.msg(0, 1, 3.05, "Origin: https://app.shop.in", T.NORMAL, size=20)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(ll), run_time=0.5)
            self.until(0.55)
            show(self, m1)
        m2 = ll.msg(1, 0, 2.2, "Access-Control-Allow-Origin:", T.SUCCESS, size=20)
        m2v = label("https://app.shop.in", size=20, color=T.SUCCESS).next_to(m2.arrow, DOWN, buff=0.08)
        ok = tag("your JS can read it", T.SUCCESS, 26).move_to(UP * 0.0)
        with self.voiceover("c2"):
            self.until(0.15)
            show(self, m2)
            self.play(FadeIn(m2v), run_time=0.3)
            self.until(0.7)
            self.play(FadeIn(ok, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Preflight(Reel):
    def construct(self):
        h = heading("Preflight")
        ll = Lifelines(["Browser", "API"], top=4.1, bottom=-0.3)
        m1 = ll.msg(0, 1, 3.05, "OPTIONS /orders  (may I PUT?)", T.PROGRESS, size=20)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(ll), run_time=0.5)
            self.until(0.6)
            show(self, m1)
        m2 = ll.msg(1, 0, 2.4, "Allow-Methods: PUT", T.SUCCESS, size=20)
        extra = VGroup(label("Allow-Headers: Authorization", size=18, color=T.SUCCESS),
                       label("Max-Age: 600", size=18, color=T.SUCCESS)).arrange(DOWN, buff=0.05).next_to(m2.arrow, DOWN, buff=0.08)
        m3 = ll.msg(0, 1, 0.95, "PUT /orders/7", T.NORMAL, size=20)
        m4 = ll.msg(1, 0, 0.3, "200 OK", T.SUCCESS, size=20)
        with self.voiceover("p2"):
            show(self, m2)
            self.play(FadeIn(extra), run_time=0.4)
            self.until(0.6)
            show(self, m3)
            show(self, m4)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Common mistakes")
        a = mono_tag("Allow-Origin: *  + cookies", T.FAILURE, 24).move_to(UP * 3.5)
        al = label("browsers reject it", size=24, color=T.FAILURE).next_to(a, DOWN, buff=0.12)
        b = mono_tag("echo back any Origin", T.FAILURE, 24).move_to(UP * 2.1)
        bl = label("= no protection", size=24, color=T.FAILURE).next_to(b, DOWN, buff=0.12)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.1)
            self.play(FadeIn(a), FadeIn(al), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(b), FadeIn(bl), run_time=0.5)
        c = tag("curl ignores CORS", T.PROGRESS, 26).move_to(UP * 0.5)
        d = tag("not a replacement for auth", T.SUCCESS, 26).move_to(DOWN * 0.4)
        with self.voiceover("f2"):
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(d, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Browsers lock cross-origin reads", T.NORMAL), ("CORS headers unlock them", T.SUCCESS),
                          ("Preflight checks risky requests", T.PROGRESS)], "SQL injection, XSS, CSRF", 31)
