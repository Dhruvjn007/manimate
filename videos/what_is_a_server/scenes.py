"""Sample video: What is a server?  (~20 s)

Preview:  python -m common.build videos/what_is_a_server
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, connect, send
from common.narration import NarratedScene

T.apply()


class Ask(NarratedScene):
    def construct(self):
        client = Client("Your phone").shift(LEFT * 3.5)
        server = Server("Server").shift(RIGHT * 3.5)
        arrow = connect(client, server)

        with self.voiceover("ask") as seg:
            self.play(FadeIn(client, shift=UP * 0.3), run_time=1)
            self.wait(seg.duration * 0.3)
            self.play(GrowArrow(arrow), run_time=0.8)
            self.play(send(arrow, T.NORMAL, run_time=1.2))

        with self.voiceover("answer"):
            self.play(FadeIn(server, shift=UP * 0.3), run_time=1)       # "That other computer is a server"
            self.play(send(arrow, T.NORMAL, run_time=1.2))               # "waits for a request"
            self.play(server.set_status(T.PROGRESS), run_time=0.4)      # "does the work"
            self.wait(0.8)
            self.play(server.set_status(T.SUCCESS), run_time=0.3)
            self.play(send(arrow, T.SUCCESS, run_time=1.2, reverse=True))  # "sends back an answer"

        self.play(FadeOut(VGroup(client, server, arrow)), run_time=0.6)


class Crowd(NarratedScene):
    def construct(self):
        server = Server("Server").shift(RIGHT * 3.5)
        clients = VGroup(*[Client(None) for _ in range(5)]).arrange(DOWN, buff=0.35)
        clients.scale(0.7).shift(LEFT * 3.5)
        arrows = VGroup(*[connect(c, server, end_shift=UP * 0.25 * (2 - i)) for i, c in enumerate(clients)])

        with self.voiceover("crowd"):
            self.play(FadeIn(server), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.3) for c in clients], lag_ratio=0.2),
                      run_time=1.2)
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.1), run_time=0.8)

        with self.voiceover("overload") as seg:
            # waves of requests; the server goes yellow, then red
            for status in (T.PROGRESS, T.FAILURE):
                self.play(*[send(a, T.NORMAL, run_time=1.0) for a in arrows],
                          server.set_status(status), run_time=1.0)
            self.play(Wiggle(server, scale_value=1.05), run_time=0.8)
            self.play(*[send(a, T.FAILURE, run_time=1.0) for a in arrows], run_time=1.0)
        self.wait(0.5)
