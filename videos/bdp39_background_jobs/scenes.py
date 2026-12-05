"""Backend Dev Playlist #39: Background jobs and workers (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Step, Queue, CodeBlock, Request, label, heading
from common.reel import Reel, Meter, big_text, tag, mono_tag

T.apply(vertical=True)


def down(a, b, color=T.MUTED):
    return Arrow(a.get_bottom(), b.get_top(), buff=0.08, color=color, stroke_width=T.STROKE,
                 max_tip_length_to_length_ratio=0.3)


class Hook(Reel):
    def construct(self):
        seller = Client("seller").move_to(UP * 3.6)
        up = tag("200 photos", T.NORMAL, 26).next_to(seller, RIGHT, buff=0.4)
        api = Step("API: resizing...", width=3.2, height=0.8, size=24, color=T.PROGRESS).move_to(UP * 1.9)
        spin = Arc(radius=0.3, angle=1.5 * PI, color=T.PROGRESS, stroke_width=6).next_to(api, RIGHT, buff=0.3)
        tout = tag("40 s... timeout", T.FAILURE, 28).move_to(UP * 0.5)
        with self.voiceover("h1"):
            self.play(FadeIn(seller), FadeIn(up), run_time=0.5)
            self.until(0.25)
            self.play(FadeIn(api), FadeIn(spin), run_time=0.4)
            self.play(Rotate(spin, -6 * PI), run_time=2.5, rate_func=linear)
            self.until(0.8)
            self.play(api.set_state(T.FAILURE), FadeIn(tout), run_time=0.5)
        self.clear()


class Idea(Reel):
    def construct(self):
        h = heading("Reply now, work later")
        api = Step("API", width=1.8, height=0.75, size=26).move_to(UP * 3.7 + LEFT * 2.0)
        r = mono_tag("202 processing (50 ms)", T.SUCCESS, 22).next_to(api, RIGHT, buff=0.3)
        q = Queue(6, None).scale(1.2).move_to(UP * 2.5)
        ql = label("job queue", size=22, color=T.MUTED).next_to(q, RIGHT, buff=0.25)
        a = Arrow(api.get_bottom(), q.cells.get_left() + LEFT * 0.05, buff=0.08, color=T.MUTED, stroke_width=T.STROKE)
        with self.voiceover("i1"):
            self.play(Write(h), FadeIn(api), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(q), FadeIn(ql), GrowArrow(a), run_time=0.5)
            for _ in range(4):
                self.play(q.push(T.PROGRESS), run_time=0.2)
            self.until(0.75)
            self.play(FadeIn(r), run_time=0.4)
        workers = VGroup(*[Step("worker", width=1.6, height=0.65, size=22, color=T.SUCCESS) for _ in range(3)])
        workers.arrange(RIGHT, buff=0.3).move_to(UP * 1.0)
        lines = VGroup(*[Arrow(q.cells.get_bottom(), w.get_top(), buff=0.08, color=T.MUTED, stroke_width=2,
                               max_tip_length_to_length_ratio=0.25) for w in workers])
        more = Step("worker", width=1.6, height=0.65, size=22, color=T.SUCCESS).move_to(DOWN * 0.1)
        ml = label("+ add more", size=22, color=T.SUCCESS).next_to(more, RIGHT, buff=0.2)
        with self.voiceover("i2"):
            self.play(FadeIn(workers), Create(lines), run_time=0.6)
            for _ in range(3):
                self.play(q.pop(), run_time=0.25)
            self.until(0.6)
            self.play(FadeIn(more), FadeIn(ml), run_time=0.5)
        self.clear()


class CeleryCode(Reel):
    def construct(self):
        h = heading("With Celery")
        task = CodeBlock("@app.task(max_retries=3)\ndef resize(photo_id):\n    img = load(photo_id)\n    save_thumbs(img)",
                         language="python", filename="tasks.py", size=26).move_to(UP * 3.0)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(task), run_time=0.6)
            self.until(0.4)
            self.play(Create(task.mark(0, color=T.PROGRESS)), run_time=0.4)
        call = CodeBlock("resize.delay(photo_id)  # instant", language="python", filename="api.py", size=26).move_to(UP * 0.9)
        bull = tag("Node: BullMQ, same idea", T.NORMAL, 24).move_to(DOWN * 0.4)
        with self.voiceover("c2"):
            self.play(FadeIn(call, shift=UP * 0.2), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(bull, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Lifecycle(Reel):
    def construct(self):
        h = heading("Job lifecycle")
        states = VGroup(*[Step(s, width=1.6, height=0.65, size=22, color=c) for s, c in
                          (("queued", T.MUTED), ("running", T.PROGRESS), ("done", T.SUCCESS))]).arrange(RIGHT, buff=0.35)
        states.move_to(UP * 3.5)
        arrows = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.05, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.4) for a, b in zip(states[:-1], states[1:])])
        failed = Step("failed", width=1.6, height=0.65, size=22, color=T.FAILURE).move_to(UP * 2.2 + RIGHT * 0.0)
        fa = Arrow(states[1].get_bottom(), failed.get_top(), buff=0.05, color=T.FAILURE, stroke_width=T.STROKE)
        retry = CurvedArrow(failed.get_left(), states[0].get_bottom(), angle=-PI / 3, color=T.PROGRESS, stroke_width=3)
        rl = label("retry: 1 s, 4 s, 16 s", size=22, color=T.PROGRESS).move_to(UP * 1.5 + LEFT * 1.9)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(states), Create(arrows), run_time=0.7)
            self.until(0.4)
            self.play(GrowArrow(fa), FadeIn(failed), run_time=0.5)
            self.until(0.6)
            self.play(Create(retry), FadeIn(rl), run_time=0.6)
        poll = mono_tag("GET /jobs/91 -> done", T.SUCCESS, 24).move_to(UP * 0.3)
        note = tag("Your photos are ready", T.SUCCESS, 26).move_to(DOWN * 0.7)
        with self.voiceover("l2"):
            self.play(FadeIn(poll, shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(note, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Schedule(Reel):
    def construct(self):
        h = heading("Scheduled jobs")
        a = VGroup(mono_tag("0 2 * * *", T.PROGRESS, 26), label("nightly sales report", size=26)).arrange(RIGHT, buff=0.3)
        b = VGroup(mono_tag("*/10 * * * *", T.PROGRESS, 26), label("clear old carts", size=26)).arrange(RIGHT, buff=0.3)
        a.move_to(UP * 3.2)
        b.move_to(UP * 2.1)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Watch out")
        twice = tag("timed out but finished: runs twice", T.FAILURE, 24).move_to(UP * 3.5)
        idem = tag("make jobs idempotent", T.SUCCESS, 26).move_to(UP * 2.6)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.15)
            self.play(FadeIn(twice, shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(idem, shift=UP * 0.2), run_time=0.5)
        backlog = Meter("queue length", width=3.2).move_to(UP * 1.2 + RIGHT * 0.5)
        alert = tag("alert + add workers", T.PROGRESS, 26).move_to(UP * 0.2)
        with self.voiceover("f2"):
            self.play(FadeIn(backlog), run_time=0.3)
            self.play(backlog.set(0.9), run_time=1.5)
            self.until(0.65)
            self.play(FadeIn(alert, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Don't queue everything")
        a = tag("takes milliseconds: inline", T.MUTED, 26).move_to(UP * 3.0)
        b = tag("needed in this response: inline", T.MUTED, 26).move_to(UP * 2.0)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Reply fast (202)", T.SUCCESS), ("Workers do slow work", T.PROGRESS),
                          ("Retries + idempotent jobs", T.FAILURE)], "Monolith vs microservices", 40)
