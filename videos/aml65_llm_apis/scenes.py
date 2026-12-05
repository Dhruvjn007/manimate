"""AI/ML Playlist #65: Calling LLM APIs and structured outputs (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

CALL = """import anthropic

client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY

msg = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=300,
    messages=[{"role": "user",
               "content": "Extract dish, rating, issues: ..."}],
)
print(msg.content[0].text)"""

PYD = """from pydantic import BaseModel

class Review(BaseModel):
    dish: str
    rating: int
    issues: list[str]

review = Review.model_validate_json(msg.content[0].text)"""


class Hook(MLReel):
    def construct(self):
        badge = series_badge(65).move_to(UP * 4.9)
        revs = VGroup(*[tag(t, T.MUTED, 18) for t in ("\"Biryani cold, 2/5\"", "\"Loved the dosa! 5/5\"", "\"Late delivery, paneer ok, 3/5\"",
                                                      "...12,000 more")]).arrange(DOWN, buff=0.12).move_to(UP * 3.3)
        api = tag("→ call the model from code (API)", T.SUCCESS, 24).move_to(UP * 1.9)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), LaggedStart(*[FadeIn(r) for r in revs], lag_ratio=0.2), run_time=1.0)
            self.until(0.7)
            self.play(FadeIn(api), run_time=0.4)
        self.clear()


class Request(MLReel):
    def construct(self):
        h = heading("An API call")
        app = Client("your code").scale(0.8).move_to(UP * 3.3 + LEFT * 2.3)
        srv = Server("LLM API").scale(0.8).move_to(UP * 3.3 + RIGHT * 2.3)
        req = VGroup(*[mono_tag(t, T.NORMAL, 18) for t in ("api key", "model", "messages", "max_tokens, temperature")]).arrange(DOWN, buff=0.08)
        req.move_to(UP * 1.5 + LEFT * 1.6)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(app), FadeIn(srv), run_time=0.6)
            a = Arrow(app.get_right(), srv.get_left(), buff=0.2, color=T.NORMAL, stroke_width=3).shift(UP * 0.15)
            self.play(GrowArrow(a), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(r) for r in req], lag_ratio=0.2), run_time=0.9)
        res = VGroup(mono_tag("text", T.SUCCESS, 18), mono_tag("input_tokens: 412", T.SUCCESS, 18),
                     mono_tag("output_tokens: 88", T.SUCCESS, 18)).arrange(DOWN, buff=0.08).move_to(UP * 1.5 + RIGHT * 1.7)
        with self.voiceover("a2"):
            b = Arrow(srv.get_left(), app.get_right(), buff=0.2, color=T.SUCCESS, stroke_width=3).shift(DOWN * 0.15)
            self.play(GrowArrow(b), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(r) for r in res], lag_ratio=0.2), run_time=0.8)
            self.until(0.6)
            p = tag("pay per million tokens", T.PROGRESS, 24).move_to(UP * 0.0)
            self.play(FadeIn(p), run_time=0.4)
        self.clear()


class Code(MLReel):
    def construct(self):
        h = heading("Anthropic Python SDK")
        code = CodeBlock(CALL, size=18, title="extract.py").move_to(UP * 2.6)
        code.shift(UP * min(0, 4.3 - code.get_top()[1]))
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(2, T.PROGRESS), run_time=0.3)
            self.until(0.6)
            k = tag("never hard-code keys", T.FAILURE, 22).next_to(code, DOWN, buff=0.25)
            self.play(FadeIn(k), run_time=0.3)
        with self.voiceover("c2"):
            self.play(code.focus([4, 5, 6, 7, 8, 9]), run_time=0.4)
            self.until(0.65)
            self.play(code.focus(10, T.SUCCESS), run_time=0.3)
        self.clear()


class Structured(MLReel):
    def construct(self):
        h = heading("Structured output")
        free = mono_tag("The dish was biryani, which they rated 2...", T.FAILURE, 18).move_to(UP * 3.9)
        js = mono_tag('{"dish": "biryani", "rating": 2, "issues": ["cold"]}', T.SUCCESS, 20).move_to(UP * 2.7)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(free), run_time=0.6)
            self.until(0.4)
            self.play(FadeIn(js), run_time=0.6)
        opts = VGroup(tag("ask for JSON in the prompt", T.PROGRESS, 22), tag("JSON schema via tools / structured mode", T.SUCCESS, 22))
        opts.arrange(DOWN, buff=0.15).move_to(UP * 0.6)
        with self.voiceover("s2"):
            self.play(FadeIn(opts[0]), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(opts[1]), run_time=0.4)
        self.clear()


class Pydantic(MLReel):
    def construct(self):
        h = heading("Validate with Pydantic")
        code = CodeBlock(PYD, size=20, title="schema.py").move_to(UP * 3.0)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([2, 3, 4, 5]), run_time=0.3)
            self.until(0.5)
            self.play(code.focus(7, T.SUCCESS), run_time=0.3)
            self.until(0.7)
            e = tag("mismatch → catch the error, not garbage", T.FAILURE, 22).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(e), run_time=0.3)
        self.clear()


class Robust(MLReel):
    def construct(self):
        h = heading("Production tips")
        tips = VGroup(*[tag(t, c, 24) for t, c in (("retry with backoff on rate limits", T.NORMAL), ("timeouts", T.NORMAL),
                                                   ("stream the output", T.SUCCESS), ("log token usage", T.PROGRESS))])
        tips.arrange(DOWN, buff=0.2).move_to(UP * 3.0)
        with self.voiceover("r1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.1, 0.35, 0.5, 0.75)):
                self.until(f)
                self.play(FadeIn(tips[i], shift=UP * 0.1), run_time=0.35)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Call the API from code", T.NORMAL), ("Keys in env variables", T.FAILURE),
                          ("Ask for structured JSON", T.SUCCESS), ("Validate + handle errors", T.PROGRESS)],
                   "o2", "Why validate the model's JSON even when\nyou asked it for JSON?",
                   "Vector databases and semantic search", 66)
