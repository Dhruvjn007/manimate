"""Backend Dev Playlist #27: Sessions vs JWT (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, CodeBlock, send, label, heading
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)


def pair(y=3.4):
    c = Client("Browser").move_to([-2.4, y, 0])
    s = Server("Server").scale(0.7).move_to([2.4, y, 0])
    s.shift(UP * (c.body.get_center()[1] - s.body.get_center()[1]))
    a = Arrow(c.body.get_right(), s.body.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE,
              max_tip_length_to_length_ratio=0.12)
    return c, s, a


class Hook(Reel):
    def construct(self):
        c, s, a = pair(3.2)
        q = big_text("Still you?", T.PROGRESS, 40).move_to(UP * 1.4)
        pw = mono_tag("password every time? no", T.FAILURE, 26).move_to(UP * 0.2)
        with self.voiceover("h1"):
            self.play(FadeIn(c), FadeIn(s), GrowArrow(a), run_time=0.6)
            for _ in range(3):
                self.play(send(a, T.NORMAL, 0.6), run_time=0.6)
            self.play(Write(q), run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(pw, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Session(Reel):
    def construct(self):
        h = heading("Sessions")
        c, s, a = pair()
        redis = Database("Redis").scale(0.6).move_to(UP * 1.5 + RIGHT * 2.4)
        row = mono_tag("ab12 -> user 42", T.PROGRESS, 24).move_to(UP * 1.5 + LEFT * 0.6)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(c), FadeIn(s), GrowArrow(a), run_time=0.6)
            self.play(send(a, T.NORMAL, 0.8), run_time=0.8)
            self.until(0.5)
            self.play(FadeIn(redis), FadeIn(row, shift=RIGHT * 0.2), run_time=0.6)
        cookie = mono_tag("Cookie: session=ab12", T.NORMAL, 24).move_to(UP * 0.0)
        look = tag("lookup every request", T.PROGRESS, 26).move_to(DOWN * 1.1)
        with self.voiceover("s2"):
            self.play(FadeIn(cookie, shift=UP * 0.2), run_time=0.5)
            self.until(0.35)
            self.play(send(a, T.NORMAL, 0.7), run_time=0.7)
            self.play(Indicate(row, color=T.SUCCESS), Indicate(redis.body, color=T.SUCCESS), run_time=0.7)
            self.play(FadeIn(look, shift=UP * 0.2), run_time=0.4)
        self.clear()


class JWT(Reel):
    def construct(self):
        h = heading("JWT: a signed token")
        c, s, a = pair()
        tok = mono_tag("{ sub: 42, exp: 10:15 } + signature", T.SUCCESS, 22).move_to(UP * 1.6)
        with self.voiceover("j1"):
            self.play(Write(h), FadeIn(c), FadeIn(s), GrowArrow(a), run_time=0.6)
            self.play(send(a, T.NORMAL, 0.8), run_time=0.8)
            self.until(0.45)
            self.play(FadeIn(tok, shift=DOWN * 0.2), run_time=0.6)
        bearer = mono_tag("Authorization: Bearer eyJ...", T.NORMAL, 22).move_to(UP * 0.3)
        nodb = tag("verify signature: no DB lookup", T.SUCCESS, 26).move_to(DOWN * 0.9)
        with self.voiceover("j2"):
            self.play(FadeIn(bearer, shift=UP * 0.2), run_time=0.5)
            self.play(send(a, T.SUCCESS, 0.7), run_time=0.7)
            self.until(0.35)
            self.play(FadeIn(nodb, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Anatomy(Reel):
    def construct(self):
        h = heading("Inside a JWT")
        parts = VGroup(*[Text(t, font="DejaVu Sans Mono", font_size=30, color=c) for t, c in
                         (("eyJhbGci", T.FAILURE), (".", T.FG), ("eyJzdWIi", "#B07CFF"), (".", T.FG), ("SflKxw", T.NORMAL))])
        parts.arrange(RIGHT, buff=0.05).move_to(UP * 3.4)
        names = VGroup(label("header", size=24, color=T.FAILURE).next_to(parts[0], DOWN, buff=0.3),
                       label("payload", size=24, color="#B07CFF").next_to(parts[2], DOWN, buff=0.3),
                       label("signature", size=24, color=T.NORMAL).next_to(parts[4], DOWN, buff=0.3))
        decoded = mono_tag('{"sub": 42, "role": "customer"}', "#B07CFF", 24).move_to(UP * 1.6)
        warn = tag("encoded, not encrypted: anyone can read", T.FAILURE, 24).move_to(UP * 0.5)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(parts), run_time=0.6)
            self.until(0.15)
            self.play(LaggedStart(*[FadeIn(n) for n in names], lag_ratio=0.4), run_time=1.4)
            self.until(0.6)
            self.play(FadeIn(decoded, shift=DOWN * 0.2), run_time=0.5)
            self.play(FadeIn(warn, shift=UP * 0.2), run_time=0.5)
        self.clear()


class SignVerify(Reel):
    def construct(self):
        h = heading("Sign and verify")
        sign = CodeBlock('const token = jwt.sign(\n  { sub: user.id },\n  KEY,\n  { expiresIn: "15m" });',
                         language="javascript", filename="login.js", size=26).move_to(UP * 3.0)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(sign), run_time=0.6)
            self.until(0.6)
            self.play(Create(sign.mark(3, color=T.PROGRESS)), run_time=0.4)
        ver = CodeBlock('try {\n  const p = jwt.verify(tok, KEY);\n} catch {\n  return res.sendStatus(401);\n}',
                        language="javascript", filename="auth.js", size=26).move_to(UP * 0.2)
        with self.voiceover("c2"):
            self.play(FadeIn(ver, shift=UP * 0.2), run_time=0.6)
            self.until(0.5)
            self.play(Create(ver.mark(3, color=T.FAILURE)), run_time=0.4)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Logout and bans")
        st = tag("session", T.NORMAL, 30).move_to(UP * 3.8 + LEFT * 1.8)
        jt = tag("JWT", T.SUCCESS, 30).move_to(UP * 3.8 + RIGHT * 1.8)
        row = mono_tag("ab12 -> 42", T.PROGRESS, 24).move_to(UP * 2.7 + LEFT * 1.8)
        out = label("out instantly", size=26, color=T.SUCCESS).move_to(UP * 1.9 + LEFT * 1.8)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(st), FadeIn(jt), FadeIn(row), run_time=0.6)
            self.until(0.5)
            self.play(Create(Cross(row, stroke_color=T.FAILURE, stroke_width=5)), FadeIn(out), run_time=0.6)
        tok = mono_tag("valid till 10:15", T.FAILURE, 24).move_to(UP * 2.7 + RIGHT * 1.8)
        fixes = VGroup(tag("short expiry", T.PROGRESS, 24), tag("refresh tokens", T.PROGRESS, 24),
                       tag("deny list (a lookup again)", T.PROGRESS, 24)).arrange(DOWN, buff=0.25).move_to(UP * 0.3)
        with self.voiceover("f2"):
            self.play(FadeIn(tok), run_time=0.4)
            self.play(Wiggle(tok), run_time=0.7)
            self.until(0.35)
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.2) for f in fixes], lag_ratio=0.5), run_time=2.0)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Which one?")
        a = tag("typical web app: sessions", T.NORMAL, 28).move_to(UP * 3.2)
        b = tag("many services, mobile, 3rd parties: JWT", T.SUCCESS, 24).move_to(UP * 2.2)
        c = tag("never put secrets in the payload", T.FAILURE, 26).move_to(UP * 1.0)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
            self.until(0.75)
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Sessions: server state, easy logout", T.NORMAL), ("JWT: signed, no lookup", T.SUCCESS),
                          ("JWT: hard to revoke", T.FAILURE)], "OAuth 2.0 visualized", 28)
