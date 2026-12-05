"""System Design Playlist #16: Polling vs WebSockets vs SSE (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, send, label, heading
from common.reel import Reel, Lifelines, big_text, tag

T.apply(vertical=True)

TOP, BOTTOM = 3.9, -1.5


def lanes():
    return Lifelines(["App", "Server"], xs=[-2.0, 2.0], top=TOP, bottom=BOTTOM, colors=[T.NORMAL, T.SUCCESS])


def show(scene, m, color=None, run_time=0.5):
    scene.play(GrowArrow(m.arrow), *[FadeIn(x) for x in m[1:]], run_time=run_time)


class Hook(Reel):
    def construct(self):
        score = VGroup(RoundedRectangle(width=5.2, height=1.6, corner_radius=0.2, stroke_color=T.NORMAL,
                                        stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1),
                       label("IND  142 / 3   (17.2)", size=34))
        score[1].move_to(score[0])
        score.move_to(UP * 3.0)
        wkt = tag("WICKET!", T.FAILURE, 40).move_to(UP * 1.2)
        q = big_text("How does the phone know?", T.PROGRESS, 32).move_to(DOWN * 0.4)
        with self.voiceover("h1"):
            self.play(FadeIn(score), run_time=0.6)
            self.until(0.25)
            new = label("IND  142 / 4   (17.3)", size=34, color=T.FAILURE).move_to(score[1])
            self.play(Transform(score[1], new), FadeIn(wkt, scale=1.3), run_time=0.7)
            self.until(0.5)
            self.play(Write(q), run_time=0.8)
        self.clear()


class Polling(Reel):
    def construct(self):
        h = heading("1. Polling")
        L = lanes()
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(L), run_time=0.7)
            ys = [3.2, 1.9, 0.6]
            for y in ys:
                q = L.msg(0, 1, y, "new?", T.NORMAL)
                a = L.msg(1, 0, y - 0.6, "no", T.MUTED)
                show(self, q, run_time=0.35)
                show(self, a, run_time=0.35)
        with self.voiceover("p2"):
            waste = tag("Mostly “no”", T.FAILURE, 26).move_to(DOWN * 0.55)
            self.play(FadeIn(waste), run_time=0.4)
            self.until(0.55)  # "seconds late"
            late = tag("Updates arrive late", T.FAILURE, 26).move_to(DOWN * 1.3)
            self.play(FadeIn(late), run_time=0.4)

        h2 = heading("Long polling")
        L2 = lanes()
        with self.voiceover("p3"):
            self.clear(run_time=0.4)
            self.play(FadeIn(h2), FadeIn(L2), run_time=0.5)
            q = L2.msg(0, 1, 3.2, "new?", T.NORMAL)
            show(self, q, run_time=0.4)
            hold = Rectangle(width=0.25, height=2.6, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.5)
            hold.move_to([L2.x(1), 3.15 - 1.3, 0]).align_to(UP * 3.2, UP)
            held = label("held open...", size=22, color=T.PROGRESS).next_to(hold, LEFT, buff=0.15)
            self.play(GrowFromEdge(hold, UP), FadeIn(held), run_time=1.6)
            self.until(0.7)  # "until something actually happens"
            a = L2.msg(1, 0, 0.5, "WICKET!", T.FAILURE)
            show(self, a, run_time=0.5)
        self.clear()


class Sockets(Reel):
    def construct(self):
        h = heading("2. WebSockets")
        L = lanes()
        pipe = Rectangle(width=4.0, height=3.6, stroke_color=T.SUCCESS, stroke_width=2, fill_color=T.SUCCESS,
                         fill_opacity=0.08).move_to([0, 1.2, 0])
        open_l = label("one open connection", size=22, color=T.SUCCESS).next_to(pipe, DOWN, buff=0.1)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(L), run_time=0.7)
            self.until(0.2)
            self.play(FadeIn(pipe), FadeIn(open_l), run_time=0.7)
            self.until(0.6)  # "either side can send"
            msgs = [(0, 1, 2.6, "hi"), (1, 0, 2.0, "hello"), (1, 0, 1.4, "typing..."), (0, 1, 0.8, "gg")]
            for i, j, y, t in msgs:
                m = L.msg(i, j, y, t, T.SUCCESS if i == 1 else T.NORMAL)
                show(self, m, run_time=0.35)
        uses = VGroup(*[tag(t, T.SUCCESS, 24) for t in ("Chat", "Games", "Live docs")]).arrange(RIGHT, buff=0.25)
        uses.move_to(DOWN * 1.0)
        with self.voiceover("w2"):
            self.play(FadeOut(open_l), LaggedStart(*[FadeIn(u, shift=UP * 0.2) for u in uses], lag_ratio=0.3),
                      run_time=1.0)
            self.until(0.6)  # "lakhs of connections"
            cost = tag("Server holds lakhs of open connections", T.FAILURE, 22).move_to(DOWN * 1.7)
            self.play(FadeIn(cost), run_time=0.5)
        self.clear()


class SSE(Reel):
    def construct(self):
        h = heading("3. Server-Sent Events")
        L = lanes()
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(L), run_time=0.7)
            sub = L.msg(0, 1, 3.2, "subscribe", T.NORMAL)
            show(self, sub, run_time=0.5)
            self.until(0.55)  # "only the server talks"
            for y, t in ((2.4, "4 runs"), (1.7, "dot ball"), (1.0, "WICKET!")):
                m = L.msg(1, 0, y, t, T.FAILURE if t == "WICKET!" else T.SUCCESS)
                show(self, m, run_time=0.4)
        uses = VGroup(*[tag(t, T.SUCCESS, 24) for t in ("Scores", "Stocks", "Notifications")]).arrange(RIGHT, buff=0.2)
        uses.move_to(DOWN * 0.3)
        with self.voiceover("s2"):
            self.play(LaggedStart(*[FadeIn(u, shift=UP * 0.2) for u in uses], lag_ratio=0.3), run_time=1.0)
            self.until(0.65)  # "ChatGPT streams its answer"
            gpt = tag("ChatGPT: word... by... word", T.PROGRESS, 24).move_to(DOWN * 1.2)
            self.play(FadeIn(gpt), run_time=0.5)
        self.clear()


class Pick(Reel):
    def construct(self):
        h = heading("Which one?")
        rows = VGroup(
            VGroup(tag("Polling", T.MUTED, 30), label("updates are rare", size=26)),
            VGroup(tag("SSE", T.PROGRESS, 30), label("one-way live feeds", size=26)),
            VGroup(tag("WebSockets", T.SUCCESS, 30), label("both sides talk", size=26)),
        )
        for r in rows:
            r.arrange(DOWN, buff=0.15)
        rows.arrange(DOWN, buff=0.45).move_to(UP * 2.2)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.05, 0.3, 0.65)):
                self.until(frac)
                self.play(FadeIn(rows[i], shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Polling: keeps asking", T.MUTED), ("SSE: server pushes", T.PROGRESS),
                          ("WebSockets: both talk", T.SUCCESS)],
                   "Message queues (and UPI)", 17)
