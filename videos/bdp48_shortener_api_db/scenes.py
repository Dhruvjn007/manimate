"""Backend Dev Playlist #48: URL shortener part 1, API and database (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import CodeBlock, label, heading
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)


def row(left, right, lc=T.NORMAL, rc=T.SUCCESS, size=22):
    a = mono_tag(left, lc, size)
    b = mono_tag(right, rc, size)
    ar = Arrow(LEFT * 0.3, RIGHT * 0.3, buff=0, color=T.MUTED, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.4)
    return VGroup(a, ar, b).arrange(RIGHT, buff=0.15)


class Hook(Reel):
    def construct(self):
        cap = tag("Capstone 1/3", T.PROGRESS, 26).move_to(UP * 4.2)
        long_ = mono_tag("flipkart.com/boat-141?pid=ACCG8ZYH&lid=LST...", T.MUTED, 24).move_to(UP * 3.0)
        a = Arrow(UP * 2.6, UP * 1.8, buff=0, color=T.MUTED, stroke_width=T.STROKE)
        short = mono_tag("sho.rt/aZ3k9x2", T.SUCCESS, 40).move_to(UP * 1.2)
        with self.voiceover("h1"):
            self.play(FadeIn(cap), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(long_), run_time=0.5)
            self.until(0.6)
            self.play(GrowArrow(a), FadeIn(short, scale=0.8), run_time=0.7)
        self.clear()


class API(Reel):
    def construct(self):
        h = heading("Two endpoints")
        r1 = row("POST /urls {url}", "201 {code}").move_to(UP * 3.4)
        r2 = row("GET /aZ3k9x2", "302 -> long link").move_to(UP * 2.3)
        for r in (r1, r2):
            if r.width > 7.2:
                r.scale_to_fit_width(7.2)
        with self.voiceover("a1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(r1, shift=UP * 0.2), run_time=0.6)
        ratio = VGroup(Rectangle(width=6.0, height=0.5, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.6),
                       Rectangle(width=0.08, height=0.5, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.9)).arrange(RIGHT, buff=0)
        ratio.move_to(UP * 0.9)
        rl = label("reads 100 : 1 writes", size=24, color=T.SUCCESS).next_to(ratio, DOWN, buff=0.15)
        with self.voiceover("a2"):
            self.play(FadeIn(r2, shift=UP * 0.2), run_time=0.6)
            self.until(0.4)
            self.play(GrowFromEdge(ratio, LEFT), FadeIn(rl), run_time=0.8)
        self.clear()


class Schema(Reel):
    def construct(self):
        h = heading("One table")
        code = CodeBlock("CREATE TABLE urls (\n  id BIGSERIAL PRIMARY KEY,\n  code VARCHAR(10) UNIQUE,\n"
                         "  long_url TEXT NOT NULL,\n  created_at TIMESTAMPTZ\n    DEFAULT now()\n);", language="sql",
                         filename="001_create_urls.sql", size=26).move_to(UP * 2.4)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
        idx = tag("unique = indexed = fast lookups", T.SUCCESS, 26).move_to(DOWN * 0.4)
        with self.voiceover("s2"):
            self.play(Create(code.mark(2, color=T.SUCCESS)), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(idx, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Codes(Reel):
    def construct(self):
        h = heading("Making short codes")
        r = row("id 125", "base62: \"21\"", T.NORMAL, T.SUCCESS, 26).move_to(UP * 3.5)
        alpha = label("0-9  a-z  A-Z  = 62 symbols", size=26, color=T.MUTED).move_to(UP * 2.6)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(alpha), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(r, shift=UP * 0.2), run_time=0.6)
        big = tag("7 chars: 3.5 trillion codes", T.SUCCESS, 26).move_to(UP * 1.5)
        guess = tag("sequential ids are guessable", T.FAILURE, 24).move_to(UP * 0.6)
        fix = tag("shuffle the id, or random + retry", T.PROGRESS, 24).move_to(DOWN * 0.2)
        with self.voiceover("c2"):
            self.play(FadeIn(big, shift=UP * 0.2), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(guess, shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(fix, shift=UP * 0.2), run_time=0.5)
        self.clear()


class CreateLink(Reel):
    def construct(self):
        h = heading("Create a link")
        code = CodeBlock('r.post("/urls", async (req, res) => {\n  const url = req.body.url;\n  if (!isHttpUrl(url))\n'
                         '    return res.sendStatus(400);\n  const id = await db.insert(url);\n  const code = toBase62(id);\n'
                         '  await db.setCode(id, code);\n  res.status(201).json({ code });\n});', language="javascript",
                         filename="routes.js", size=26, max_width=7.5).move_to(UP * 2.2)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.35)
            self.play(Create(m := code.mark(2, 3, color=T.FAILURE)), run_time=0.5)
        with self.voiceover("p2"):
            self.play(ReplacementTransform(m, m2 := code.mark(4, 6, color=T.PROGRESS)), run_time=0.5)
            self.until(0.65)
            self.play(ReplacementTransform(m2, code.mark(7, color=T.SUCCESS)), run_time=0.4)
        self.clear()


class Redirect(Reel):
    def construct(self):
        h = heading("Redirect")
        code = CodeBlock('r.get("/:code", async (req, res) => {\n  const row = await db.byCode(\n    req.params.code);\n'
                         '  if (!row) return res.sendStatus(404);\n  res.redirect(302, row.long_url);\n});', language="javascript",
                         filename="routes.js", size=26, max_width=7.5).move_to(UP * 3.0)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.4)
            self.play(Create(m := code.mark(3, color=T.FAILURE)), run_time=0.4)
            self.until(0.7)
            self.play(ReplacementTransform(m, code.mark(4, color=T.SUCCESS)), run_time=0.4)
        a = tag("301: cached forever by browsers", T.FAILURE, 24).move_to(UP * 1.1)
        b = tag("302: count clicks, change target", T.SUCCESS, 24).move_to(UP * 0.2)
        with self.voiceover("r2"):
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("2 endpoints, 1 table", T.NORMAL), ("Base62 codes", T.PROGRESS),
                          ("302 redirects", T.SUCCESS)], "Shortener 2: cache + rate limits", 49)
