"""AI/ML Playlist #74: Deploying an LLM app: FastAPI, Docker, latency and cost (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

API = """from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Ask(BaseModel):
    question: str

@app.post("/ask")
def ask(req: Ask):
    return {"answer": answer(req.question)}

# run:  uvicorn main:app --port 8000"""

DOCKER = """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]"""


class Hook(MLReel):
    def construct(self):
        badge = series_badge(74).move_to(UP * 4.9)
        nb = tag("notebook.ipynb ✓ works", T.MUTED, 24).move_to(UP * 4.0)
        steps = VGroup(tag("API", T.NORMAL, 26), tag("container", T.PROGRESS, 26), tag("server", T.SUCCESS, 26)).arrange(RIGHT, buff=0.5)
        steps.move_to(UP * 2.6)
        arrs = VGroup(*[Arrow(steps[i].get_right(), steps[i + 1].get_left(), buff=0.08, color=T.MUTED, stroke_width=3) for i in range(2)])
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(nb), run_time=0.5)
            self.until(0.35)
            link = tag("friends need a link", T.FAILURE, 24).move_to(UP * 3.3)
            self.play(FadeIn(link), run_time=0.3)
            self.until(0.6)
            self.play(FadeIn(steps[0]), run_time=0.3)
            for i in range(2):
                self.play(GrowArrow(arrs[i]), FadeIn(steps[i + 1]), run_time=0.35)
        self.clear()


class Endpoint(MLReel):
    def construct(self):
        h = heading("1. FastAPI endpoint")
        code = CodeBlock(API, size=18, title="main.py")
        code.shift(UP * (4.3 - code.get_top()[1]))
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([5, 6]), run_time=0.3)
            self.until(0.5)
            self.play(code.focus([8, 9, 10], T.SUCCESS), run_time=0.3)
        with self.voiceover("f2"):
            self.play(code.focus(12, T.PROGRESS), run_time=0.3)
            self.until(0.5)
            st = tag("stream tokens for a chat feel", T.NORMAL, 22).next_to(code, DOWN, buff=0.25)
            self.play(FadeIn(st), run_time=0.3)
        self.clear()


class Docker(MLReel):
    def construct(self):
        h = heading("2. Docker")
        code = CodeBlock(DOCKER, size=18, title="Dockerfile")
        code.shift(UP * (4.3 - code.get_top()[1]))
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            for i, f in zip((0, 3, 4, 5), (0.15, 0.35, 0.5, 0.6)):
                self.until(f)
                self.play(code.focus(i), run_time=0.25)
            same = tag("same on laptop and server", T.SUCCESS, 22).next_to(code, DOWN, buff=0.25)
            self.play(FadeIn(same), run_time=0.3)
        hosts = VGroup(*[tag(x, T.NORMAL, 20) for x in ("Render", "Railway", "Cloud Run", "a VM")]).arrange(RIGHT, buff=0.12)
        hosts.move_to(UP * 0.5)
        with self.voiceover("d2"):
            self.play(FadeIn(hosts), run_time=0.5)
            self.until(0.55)
            sec = tag("keys as secrets, never in the image", T.FAILURE, 22).move_to(DOWN * 0.3)
            self.play(FadeIn(sec), run_time=0.3)
        self.clear()


class Latency(MLReel):
    def construct(self):
        h = heading("Make it fast")
        ttft = VGroup(label("time to first token", size=24, color=T.PROGRESS), Rectangle(width=3.0, height=0.35, stroke_width=0,
                                                                                         fill_color=T.PROGRESS, fill_opacity=0.8))
        ttft.arrange(RIGHT, buff=0.25).move_to(UP * 4.0)
        tips = VGroup(*[tag(t, T.SUCCESS, 22) for t in ("stream the output", "small model for easy questions",
                                                        "cache repeated answers", "parallel retrieval")]).arrange(DOWN, buff=0.15)
        tips.move_to(UP * 2.2)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(ttft), run_time=0.5)
            for i, f in enumerate((0.2, 0.4, 0.6, 0.8)):
                self.until(f)
                self.play(FadeIn(tips[i], shift=UP * 0.1), run_time=0.3)
            self.play(ttft[1].animate.stretch_to_fit_width(0.8).align_to(ttft[1], LEFT), run_time=0.5)
        self.clear()


class Cost(MLReel):
    def construct(self):
        h = heading("Watch the cost")
        f = Text("cost = input tokens × price + output tokens × price", font=T.FONT, font_size=22, color=T.FG).move_to(UP * 4.0)
        ex = Text("10,000 questions × 3,000 tokens = 30M tokens / day", font=T.FONT, font_size=24, color=T.PROGRESS).move_to(UP * 3.2)
        for t in (f, ex):
            if t.width > 7.1:
                t.scale_to_fit_width(7.1)
        tips = VGroup(*[tag(t, T.SUCCESS, 22) for t in ("trim the context", "cap max_tokens", "route simple → cheaper model",
                                                        "prompt caching")]).arrange_in_grid(2, 2, buff=0.15).move_to(UP * 1.6)
        if tips.width > 7.1:
            tips.scale_to_fit_width(7.1)
        with self.voiceover("c1"):
            self.play(Write(h), Write(f), run_time=0.8)
            self.until(0.2)
            self.play(Write(ex), run_time=0.7)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(t) for t in tips], lag_ratio=0.25), run_time=1.0)
        self.clear()


class Monitor(MLReel):
    def construct(self):
        h = heading("Monitor everything")
        m = VGroup(*[tag(t, T.NORMAL, 24) for t in ("errors", "rate limits", "latency", "spend per day")]).arrange_in_grid(2, 2, buff=0.2)
        m.move_to(UP * 3.3)
        with self.voiceover("m1"):
            self.play(Write(h), LaggedStart(*[FadeIn(x) for x in m], lag_ratio=0.2), run_time=1.0)
            self.until(0.6)
            b = tag("set a budget alert", T.FAILURE, 26).move_to(UP * 1.7)
            self.play(FadeIn(b, scale=0.9), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("FastAPI endpoint", T.NORMAL), ("Docker container", T.PROGRESS),
                          ("Tune latency + cost", T.SUCCESS), ("Monitor + budget alerts", T.FAILURE)],
                   "o2", "Your LLM bill doubled overnight. What are\nthe first two things you'd check?",
                   "Capstone: Chat with your college PDFs", 75)
