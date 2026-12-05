"""Backend Dev Playlist #31: SQL injection, XSS, CSRF (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, CodeBlock, send, label, heading, text_panel
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        attacks = VGroup(*[tag(t, T.FAILURE, 32) for t in ("SQL injection", "XSS", "CSRF")]).arrange(DOWN, buff=0.4)
        attacks.move_to(UP * 3.0)
        root = VGroup(tag("input treated as code", T.PROGRESS, 26), tag("browser trusted blindly", T.PROGRESS, 26))
        root.arrange(DOWN, buff=0.25).move_to(UP * 0.4)
        with self.voiceover("h1"):
            self.play(LaggedStart(*[FadeIn(a, shift=UP * 0.2) for a in attacks], lag_ratio=0.3), run_time=1.2)
            self.until(0.5)
            self.play(FadeIn(root[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.8)
            self.play(FadeIn(root[1], shift=UP * 0.2), run_time=0.5)
        self.clear()


class SQLi(Reel):
    def construct(self):
        h = heading("1. SQL injection")
        code = CodeBlock('q = ("SELECT * FROM users "\n     f"WHERE email = \'{email}\'")', language="python",
                         filename="login.py (vulnerable)", size=26).move_to(UP * 3.3)
        with self.voiceover("q1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.5)
            self.play(Create(code.mark(1, color=T.FAILURE)), run_time=0.5)
        inp = mono_tag("email: ' OR '1'='1", T.FAILURE, 28).move_to(UP * 1.8)
        res = text_panel([("SELECT * FROM users", T.FG), ("WHERE email = ''", T.FG), ("   OR '1'='1'", T.FAILURE)],
                         T.FAILURE, mono=True, size=26).move_to(UP * 0.3)
        admin = tag("always true: logged in as admin", T.FAILURE, 26).move_to(DOWN * 1.3)
        with self.voiceover("q2"):
            self.play(FadeIn(inp, shift=DOWN * 0.2), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(res), run_time=0.6)
            self.play(Indicate(res[1][2], color=T.FAILURE), run_time=0.7)
            self.until(0.7)
            self.play(FadeIn(admin, shift=UP * 0.2), run_time=0.5)
        self.clear()


class SQLiFix(Reel):
    def construct(self):
        h = heading("Fix: parameterised queries")
        code = CodeBlock("db.query(`SELECT * FROM users\n  WHERE email = $1`, [email]);", language="javascript",
                         filename="login.js (safe)", size=26).move_to(UP * 3.0)
        data = tag("input stays data, never code", T.SUCCESS, 28).move_to(UP * 1.3)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.35)
            self.play(Create(code.mark(1, color=T.SUCCESS)), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(data, shift=UP * 0.2), run_time=0.5)
        self.clear()


class XSS(Reel):
    def construct(self):
        h = heading("2. Cross-site scripting")
        rev = text_panel([("Review:", T.MUTED), ("Great biryani!", T.FG), ("<script>steal(cookie)</script>", T.FAILURE)],
                         T.FAILURE, mono=True, size=24).move_to(UP * 3.2)
        with self.voiceover("x1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(rev[0]), FadeIn(rev[1][:2]), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(rev[1][2]), run_time=0.5)
        visitors = VGroup(*[Client(None).scale(0.6) for _ in range(4)]).arrange(RIGHT, buff=0.4).move_to(UP * 1.3)
        atk = tag("attacker gets sessions", T.FAILURE, 26).move_to(DOWN * 0.2)
        with self.voiceover("x2"):
            self.play(FadeIn(visitors), run_time=0.4)
            self.until(0.3)
            self.play(*[v.frame.animate.set_stroke(T.FAILURE) for v in visitors], run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(atk, shift=UP * 0.2), run_time=0.5)
        self.clear()


class XSSFix(Reel):
    def construct(self):
        h = heading("Fix: escape output")
        code = CodeBlock("el.innerHTML = r;   // runs it\nel.textContent = r; // just text",
                         language="javascript", size=26).move_to(UP * 3.3)
        extras = VGroup(tag("HttpOnly cookies", T.PROGRESS, 26), tag("Content-Security-Policy", T.PROGRESS, 26))
        extras.arrange(DOWN, buff=0.3).move_to(UP * 1.2)
        with self.voiceover("y1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.play(Create(code.mark(0, color=T.FAILURE)), run_time=0.4)
            self.until(0.25)
            self.play(Create(code.mark(1, color=T.SUCCESS)), run_time=0.4)
            self.until(0.6)
            self.play(LaggedStart(*[FadeIn(e, shift=UP * 0.2) for e in extras], lag_ratio=0.4), run_time=1.0)
        self.clear()


class CSRF(Reel):
    def construct(self):
        h = heading("3. Cross-site request forgery")
        you = tag("logged into shop.in", T.SUCCESS, 24).move_to(UP * 3.9)
        evil = Client("evil.com tab", color=T.FAILURE).move_to(UP * 2.4 + LEFT * 2.3)
        shop = Server("shop.in").scale(0.7).move_to(UP * 2.4 + RIGHT * 2.3)
        shop.shift(UP * (evil.body.get_center()[1] - shop.body.get_center()[1]))
        a = Arrow(evil.body.get_right(), shop.body.get_left(), buff=0.15, color=T.FAILURE, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.12)
        form = mono_tag("POST /change-email (hidden form)", T.FAILURE, 22).move_to(UP * 0.7)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(you), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(evil), FadeIn(shop), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(form, shift=UP * 0.2), GrowArrow(a), run_time=0.6)
        ck = tag("+ your shop cookie", T.PROGRESS, 24).move_to(UP * 1.5 + RIGHT * 1.2)
        owned = tag("email changed to attacker's", T.FAILURE, 26).move_to(DOWN * 0.4)
        with self.voiceover("c2"):
            self.play(FadeIn(ck), send(a, T.FAILURE, 0.9), run_time=0.9)
            self.until(0.4)
            self.play(Indicate(shop.body, color=T.FAILURE), run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(owned, shift=UP * 0.2), run_time=0.5)
        self.clear()


class CSRFFix(Reel):
    def construct(self):
        h = heading("Fix: SameSite + CSRF token")
        ck = CodeBlock("Set-Cookie: session=ab12;\n  SameSite=Lax; HttpOnly; Secure", language="http", size=26).move_to(UP * 3.3)
        tok = CodeBlock('<input type="hidden"\n  name="csrf" value="9f3c...">', language="html", size=26).move_to(UP * 1.5)
        chk = tag("check the token on every write", T.SUCCESS, 26).move_to(UP * 0.1)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(ck), run_time=0.6)
            self.play(Create(ck.mark(1, color=T.SUCCESS)), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(tok, shift=UP * 0.2), run_time=0.5)
            self.until(0.8)
            self.play(FadeIn(chk, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Parameterise queries", T.NORMAL), ("Escape output", T.PROGRESS),
                          ("SameSite + CSRF tokens", T.SUCCESS)], "Rate limiting algorithms", 32)
