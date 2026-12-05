"""Backend Dev Playlist #10: WebSockets vs polling vs SSE (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Step, CodeBlock, send, label, heading
from common.reel import Reel, Lifelines, Meter, crowd, big_text, tag, mono_tag

T.apply(vertical=True)


def show_msg(scene, m, rt=0.45):
    scene.play(GrowArrow(m.arrow), *([FadeIn(m[1])] if len(m) > 1 else []), run_time=rt)


class Hook(Reel):
    def construct(self):
        score = mono_tag("CSK 182/6  19.5 ov", T.PROGRESS, 34).move_to(UP * 3.9)
        fans = crowd(120, 15, T.NORMAL, r=0.06, buff=0.14).move_to(UP * 2.2)
        fl = label("50 lakh fans", size=26, color=T.MUTED).next_to(fans, DOWN, buff=0.2)
        with self.voiceover("h1"):
            self.play(FadeIn(score, shift=DOWN * 0.2), run_time=0.5)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(d) for d in fans], lag_ratio=0.01), FadeIn(fl), run_time=1.2)
        ph = Client("Phone").scale(0.8).move_to(DOWN * 1.0 + LEFT * 2.2)
        sv = Server("Server").scale(0.6).move_to(DOWN * 1.0 + RIGHT * 2.2)
        a = Arrow(sv.body.get_left(), ph.body.get_right(), buff=0.15, color=T.FAILURE, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.12)
        x = Cross(VGroup(a), stroke_color=T.FAILURE, stroke_width=5).scale(0.4)
        cant = label("server can't call you", size=24, color=T.FAILURE).next_to(a, UP, buff=0.4)
        with self.voiceover("h2"):
            self.play(FadeIn(ph), FadeIn(sv), run_time=0.5)
            self.until(0.3)
            self.play(GrowArrow(a), FadeIn(cant), run_time=0.6)
            self.play(Create(x), run_time=0.4)
        self.clear()


class Polling(Reel):
    def construct(self):
        h = heading("Polling")
        ll = Lifelines(["App", "Server"], top=3.9, bottom=-0.3)
        pairs = []
        for i, y in enumerate((3.25, 2.3, 1.35, 0.4)):
            last = i == 3
            q = ll.msg(0, 1, y, "any update?" if i == 0 else None, T.NORMAL, size=20)
            r = ll.msg(1, 0, y - 0.42, "4 runs!" if last else ("no" if i == 0 else None),
                       T.SUCCESS if last else T.MUTED, size=20)
            pairs.append((q, r))
        every = label("every 2 s", size=22, color=T.PROGRESS).rotate(PI / 2).move_to([-3.25, 1.8, 0])
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(ll), run_time=0.6)
            for i, (q, r) in enumerate(pairs[:3]):
                self.until(0.3 + 0.2 * i)
                show_msg(self, q, 0.35)
                show_msg(self, r, 0.35)
            self.play(FadeIn(every), run_time=0.3)
        waste = tag("mostly no: wasted requests", T.FAILURE, 26).move_to(DOWN * 0.95)
        late = tag("still up to 2 s late", T.PROGRESS, 26).move_to(DOWN * 1.65)
        with self.voiceover("p2"):
            show_msg(self, pairs[3][0], 0.35)
            show_msg(self, pairs[3][1], 0.35)
            self.until(0.2)
            self.play(FadeIn(waste, shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(late, shift=UP * 0.2), run_time=0.5)
        self.clear()


class LongPoll(Reel):
    def construct(self):
        h = heading("Long polling")
        ll = Lifelines(["App", "Server"], top=3.9, bottom=-0.3)
        q1 = ll.msg(0, 1, 3.25, "any update?", T.NORMAL, size=20)
        hold1 = Line([ll.x(1), 3.2, 0], [ll.x(1), 1.75, 0], color=T.PROGRESS, stroke_width=10)
        hl = label("holding...", size=22, color=T.PROGRESS).next_to(hold1, LEFT, buff=0.15)
        r1 = ll.msg(1, 0, 1.7, "SIX!", T.SUCCESS, size=22)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(ll), run_time=0.6)
            self.until(0.15)
            show_msg(self, q1)
            self.until(0.4)
            self.play(Create(hold1), FadeIn(hl), run_time=2.0, rate_func=linear)
        q2 = ll.msg(0, 1, 1.15, "any update?", T.NORMAL, size=20)
        hold2 = Line([ll.x(1), 1.1, 0], [ll.x(1), 0.0, 0], color=T.PROGRESS, stroke_width=10)
        again = tag("new request after every update", T.PROGRESS, 26).move_to(DOWN * 1.1)
        with self.voiceover("l2"):
            show_msg(self, r1)
            self.until(0.2)
            show_msg(self, q2)
            self.play(Create(hold2), run_time=0.8)
            self.until(0.55)
            self.play(FadeIn(again, shift=UP * 0.2), run_time=0.5)
        self.clear()


class SSE(Reel):
    def construct(self):
        h = heading("Server-Sent Events")
        ll = Lifelines(["App", "Server"], top=3.9, bottom=1.0)
        q = ll.msg(0, 1, 3.3, "GET /score (once)", T.NORMAL, size=20)
        evs = [ll.msg(1, 0, y, t, T.SUCCESS, size=20) for y, t in ((2.75, "data: 4"), (2.2, "data: W"),
                                                                     (1.65, "data: 6"))]
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(ll), run_time=0.6)
            self.until(0.2)
            show_msg(self, q)
            self.until(0.5)
            for e in evs:
                show_msg(self, e, 0.4)
                self.wait(0.3)
        js = CodeBlock('const es = new EventSource("/score");\nes.onmessage = (e) => show(e.data);',
                       language="javascript", filename="app.js", size=24).move_to(DOWN * 0.1)
        wire = mono_tag('data: {"runs": 186}', T.SUCCESS, 24).move_to(DOWN * 1.45)
        with self.voiceover("s2"):
            self.play(FadeIn(js, shift=UP * 0.2), run_time=0.6)
            self.until(0.45)
            self.play(FadeIn(wire, shift=UP * 0.2), run_time=0.5)
            self.until(0.8)
            self.play(Indicate(wire, color=T.SUCCESS), run_time=0.6)
        self.clear()


class WebSocket(Reel):
    def construct(self):
        h = heading("WebSockets")
        ll = Lifelines(["App", "Server"], top=3.9, bottom=1.1)
        up = ll.msg(0, 1, 3.3, "Upgrade: websocket", T.NORMAL, size=20)
        ok = ll.msg(1, 0, 2.75, "101 Switching", T.SUCCESS, size=20)
        pipe = Line([ll.x(0), 1.8, 0], [ll.x(1), 1.8, 0], color=T.SUCCESS, stroke_width=14, stroke_opacity=0.5)
        pl = label("two-way pipe", size=22, color=T.SUCCESS).next_to(pipe, UP, buff=0.15)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(ll), run_time=0.6)
            self.until(0.25)
            show_msg(self, up)
            show_msg(self, ok)
            self.until(0.65)
            self.play(Create(pipe), FadeIn(pl), run_time=0.7)
        js = CodeBlock('const ws = new WebSocket("wss://ipl");\nws.onmessage = (e) => show(e.data);\n'
                       'ws.send("cheer!");', language="javascript", filename="app.js",
                       size=24).move_to(DOWN * 0.3)
        with self.voiceover("w2"):
            self.play(LaggedStart(*[send(pipe, T.SUCCESS, 0.8, reverse=True) for _ in range(3)], lag_ratio=0.4),
                      LaggedStart(*[send(pipe, T.NORMAL, 0.8) for _ in range(3)], lag_ratio=0.4), run_time=1.8)
            self.play(FadeIn(js, shift=UP * 0.2), run_time=0.6)
            m = js.mark(2, color=T.NORMAL)
            self.play(Create(m), run_time=0.4)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Always-open costs")
        conns = crowd(160, 16, T.NORMAL, r=0.05, buff=0.13).move_to(UP * 3.2)
        cl = label("50 lakh open connections", size=24, color=T.MUTED).next_to(conns, DOWN, buff=0.15)
        servers = VGroup(*[Server(None).scale(0.6) for _ in range(3)]).arrange(RIGHT, buff=0.9).move_to(UP * 0.8)
        mem = Meter("memory", width=3.2).move_to(DOWN * 0.4 + RIGHT * 0.4)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(servers), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d) for d in conns], lag_ratio=0.005), FadeIn(cl), run_time=1.5)
            self.play(FadeIn(mem), run_time=0.3)
            self.play(mem.set(0.8), run_time=1.0)
        storm = tag("reconnect storm", T.FAILURE, 26).move_to(DOWN * 1.1)
        fix = tag("fix: random backoff", T.SUCCESS, 26).move_to(DOWN * 1.75)
        with self.voiceover("f2"):
            self.play(servers[0].set_status(T.FAILURE), conns[:60].animate.set_color(T.FAILURE), run_time=0.6)
            self.play(conns[:60].animate.arrange_in_grid(cols=12, buff=0.06).move_to(servers[1:]).scale(0.8),
                      servers[1].set_status(T.PROGRESS), servers[2].set_status(T.PROGRESS), run_time=1.0)
            self.play(FadeIn(storm, shift=UP * 0.2), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(fix, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Choose(Reel):
    def construct(self):
        h = heading("Which one?")
        rows = [("every few minutes", "Polling", T.MUTED, 3.3), ("server -> client only", "SSE", T.NORMAL, 2.0),
                ("both ways (chat)", "WebSocket", T.SUCCESS, 0.7)]
        built = []
        for need, pick, c, y in rows:
            n = label(need, size=26).next_to([0.6, y, 0], LEFT, buff=0)
            p = tag(pick, c, 28).next_to([1.3, y, 0], RIGHT, buff=0)
            a = Arrow(n.get_right(), p.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE,
                      max_tip_length_to_length_ratio=0.3)
            built.append((n, a, p))
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            for (n, a, p), f in zip(built, (0.1, 0.35, 0.65)):
                self.until(f)
                self.play(FadeIn(n), run_time=0.4)
                self.play(GrowArrow(a), FadeIn(p, shift=LEFT * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Polling: ask repeatedly", T.MUTED), ("SSE: server streams one way", T.NORMAL),
                          ("WebSocket: both ways", T.SUCCESS)], "Idempotency and retries", 11)
