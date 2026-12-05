"""Backend Dev Playlist #28: OAuth 2.0 visualized (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Step, label, heading
from common.reel import Reel, Lifelines, big_text, tag, mono_tag

T.apply(vertical=True)


def lanes():
    return Lifelines(["Browser", "App", "Google"], xs=[-2.6, 0, 2.6], top=4.1, bottom=-0.2,
                     colors=[T.NORMAL, T.PROGRESS, T.SUCCESS])


def show(scene, m, rt=0.45):
    scene.play(GrowArrow(m.arrow), *([FadeIn(m[1])] if len(m) > 1 else []), run_time=rt)


class Hook(Reel):
    def construct(self):
        app = Client("Contacts app").scale(1.2).move_to(UP * 3.3)
        field = mono_tag("Google password: ********", T.FAILURE, 26).move_to(UP * 1.6)
        with self.voiceover("h1"):
            self.play(FadeIn(app), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(field, shift=UP * 0.2), run_time=0.5)
        bad = VGroup(*[tag(t, T.FAILURE, 26) for t in ("read all email", "change password", "forever")])
        bad.arrange(DOWN, buff=0.25).move_to(DOWN * 0.3)
        with self.voiceover("h2"):
            for b, f in zip(bad, (0.1, 0.3, 0.5)):
                self.until(f)
                self.play(FadeIn(b, shift=UP * 0.2), run_time=0.4)
        self.clear()


class Valet(Reel):
    def construct(self):
        h = heading("Think: a valet key")
        ring = Circle(radius=0.35, color=T.PROGRESS, stroke_width=6).move_to(UP * 3.2 + LEFT * 1.0)
        shaft = Rectangle(width=1.6, height=0.18, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=1)
        shaft.next_to(ring, RIGHT, buff=0)
        teeth = VGroup(*[Rectangle(width=0.12, height=0.22, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=1)
                         .next_to(shaft, DOWN, buff=0).shift(RIGHT * dx) for dx in (0.3, 0.6)])
        key = VGroup(ring, shaft, teeth)
        can = tag("can: drive", T.SUCCESS, 26).move_to(UP * 1.9 + LEFT * 1.7)
        cant = tag("can't: open the boot", T.FAILURE, 26).move_to(UP * 1.9 + RIGHT * 1.6)
        with self.voiceover("v1"):
            self.play(Write(h), FadeIn(key), run_time=0.6)
            self.until(0.35)
            self.play(FadeIn(can), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(cant), run_time=0.4)
        tok = tag("token: read calendar, 1 hour", T.SUCCESS, 28).move_to(UP * 0.5)
        pw = tag("password stays at Google", T.NORMAL, 26).move_to(DOWN * 0.5)
        with self.voiceover("v2"):
            self.play(FadeIn(tok, shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(pw, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Flow1(Reel):
    def construct(self):
        ll = lanes()
        m1 = ll.msg(0, 1, 3.4, "click", T.NORMAL, size=20)
        m2 = ll.msg(1, 0, 2.95, "redirect", T.PROGRESS, size=20)
        m3 = ll.msg(0, 2, 2.4, "client_id, scope=calendar", T.NORMAL, size=20)
        with self.voiceover("a1"):
            self.play(FadeIn(ll), run_time=0.6)
            self.until(0.2)
            show(self, m1)
            show(self, m2)
            self.until(0.5)
            show(self, m3)
        consent = VGroup(RoundedRectangle(width=3.2, height=1.0, corner_radius=0.12, stroke_color=T.SUCCESS,
                                          stroke_width=2, fill_color=T.PANEL, fill_opacity=1),
                         VGroup(label("Allow: read calendar?", size=22), label("[ Allow ]", size=22, color=T.SUCCESS))
                         .arrange(DOWN, buff=0.1))
        consent[1].move_to(consent[0])
        consent.move_to([1.3, 1.6, 0])
        m4 = ll.msg(0, 2, 0.35, "login + allow", T.SUCCESS, size=20)
        with self.voiceover("a2"):
            self.play(FadeIn(consent, shift=DOWN * 0.2), run_time=0.6)
            self.until(0.6)
            show(self, m4)
        self.wait(0.3)


class Flow2(Reel):
    def construct(self):
        ll = lanes()
        self.add(ll)
        m1 = ll.msg(2, 0, 3.2, "?code=x", T.SUCCESS, size=20)
        m2 = ll.msg(0, 1, 2.7, "code=x", T.NORMAL, size=20)
        with self.voiceover("b1"):
            self.until(0.15)
            show(self, m1)
            show(self, m2)
            self.until(0.6)
            self.play(Indicate(m1[1], color=T.PROGRESS), run_time=0.6)
        back = ll.msg(1, 2, 2.1, "code + secret (back channel)", T.PROGRESS, size=18)
        back.arrow.set_stroke(width=7)
        tok = ll.msg(2, 1, 1.5, "access token", T.SUCCESS, size=20)
        with self.voiceover("b2"):
            self.until(0.15)
            show(self, back)
            self.until(0.75)
            show(self, tok)
        api = ll.msg(1, 2, 0.8, "GET /calendar + token", T.NORMAL, size=20)
        ev = ll.msg(2, 1, 0.3, "events", T.SUCCESS, size=20)
        only = tag("events, nothing else", T.SUCCESS, 26).move_to(DOWN * 0.9)
        with self.voiceover("b3"):
            show(self, api)
            show(self, ev)
            self.until(0.5)
            self.play(FadeIn(only, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Why(Reel):
    def construct(self):
        h = heading("Why a code first?")
        url = mono_tag("app.com/callback?code=x", T.PROGRESS, 26).move_to(UP * 3.6)
        leaks = VGroup(*[tag(t, T.FAILURE, 22) for t in ("history", "logs", "extensions")]).arrange(RIGHT, buff=0.3)
        leaks.move_to(UP * 2.6)
        app = Step("App server", width=2.4, height=0.8, size=24, color=T.PROGRESS).move_to(UP * 1.3 + LEFT * 1.9)
        g = Step("Google", width=2.0, height=0.8, size=24, color=T.SUCCESS).move_to(UP * 1.3 + RIGHT * 2.1)
        ch = Arrow(app.get_right(), g.get_left(), buff=0.1, color=T.SUCCESS, stroke_width=7)
        tl = label("token: back channel", size=22, color=T.SUCCESS).next_to(VGroup(app, g), DOWN, buff=0.2)
        with self.voiceover("y1"):
            self.play(Write(h), FadeIn(url), run_time=0.5)
            self.until(0.2)
            self.play(LaggedStart(*[FadeIn(l, shift=UP * 0.1) for l in leaks], lag_ratio=0.3), run_time=0.9)
            self.until(0.6)
            self.play(FadeIn(app), FadeIn(g), GrowArrow(ch), FadeIn(tl), run_time=0.7)
        pk = tag("PKCE: proof tied to the app", T.NORMAL, 26).move_to(DOWN * 0.4)
        with self.voiceover("y2"):
            self.until(0.4)
            self.play(FadeIn(pk, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Classic mistakes")
        a = tag("no state check: attacker's code", T.FAILURE, 26).move_to(UP * 3.2)
        b = tag("any redirect URL: code stolen", T.FAILURE, 26).move_to(UP * 2.2)
        fix = tag("check state + exact redirect URL", T.SUCCESS, 26).move_to(UP * 0.9)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.1)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
            self.until(0.85)
            self.play(FadeIn(fix, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Access vs identity")
        a = tag("OAuth = access", T.NORMAL, 28).move_to(UP * 3.2)
        b = tag("OIDC adds an ID token = identity", T.SUCCESS, 26).move_to(UP * 2.2)
        c = tag("use a tested library", T.PROGRESS, 28).move_to(UP * 1.0)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(a), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("A limited, expiring key", T.SUCCESS), ("Code via the browser", T.PROGRESS),
                          ("Token via the back channel", T.NORMAL)], "Password hashing with bcrypt", 29)
