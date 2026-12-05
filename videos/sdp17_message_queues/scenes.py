"""System Design Playlist #17: Message queues (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Step, send, label, heading
from common.reel import Reel, person, varrow, big_text, tag

T.apply(vertical=True)


def svc(name, color=T.NORMAL, w=2.0):
    return Step(name, width=w, height=0.75, size=24, color=color)


class Hook(Reel):
    def construct(self):
        pay = svc("Payment", T.PROGRESS, 2.4).move_to(UP * 2.3 + LEFT * 2.0)
        deps = VGroup(*[svc(n, w=2.4) for n in ("Debit bank", "Credit shop", "Send SMS", "History")])
        deps.arrange(DOWN, buff=0.35).move_to(UP * 2.3 + RIGHT * 2.0)
        arrows = VGroup(*[Arrow(pay.get_right(), d.get_left(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.15) for d in deps])
        with self.voiceover("h1"):
            self.play(FadeIn(pay), run_time=0.5)
            amt = tag("₹200 paid", T.SUCCESS, 26).next_to(pay, DOWN, buff=0.25)
            self.play(FadeIn(amt), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(d, shift=UP * 0.2) for d in deps], lag_ratio=0.2),
                      *[GrowArrow(a) for a in arrows], run_time=1.2)
            self.play(*[send(a, T.PROGRESS, run_time=0.8) for a in arrows])
        with self.voiceover("h2"):
            self.play(deps[2].set_state(T.FAILURE), run_time=0.5)
            self.play(send(arrows[2], T.FAILURE, lost_at=0.7, run_time=1.0))
            self.until(0.55)
            q = big_text("Payment lost?", T.FAILURE, 38).move_to(DOWN * 0.8)
            self.play(Write(q), Wiggle(pay), run_time=0.8)
        self.clear()


class PostBox(Reel):
    def construct(self):
        h = heading("Think: a post box")
        box = VGroup(RoundedRectangle(width=1.4, height=2.0, corner_radius=0.5, stroke_color=T.FAILURE,
                                      stroke_width=T.STROKE, fill_color=T.FAILURE, fill_opacity=0.3),
                     Rectangle(width=0.8, height=0.12, stroke_width=0, fill_color=T.BG, fill_opacity=1))
        box[1].move_to(box[0].get_top() + DOWN * 0.5)
        box.move_to(UP * 1.9)
        you = person("You", T.NORMAL).move_to(UP * 2.0 + LEFT * 2.5)
        post = person("Postman", T.PROGRESS).move_to(UP * 2.0 + RIGHT * 2.5)
        letter = Rectangle(width=0.5, height=0.32, stroke_color=T.FG, stroke_width=2, fill_color=T.FG,
                           fill_opacity=0.9).next_to(you.body, RIGHT, buff=0.1)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(box), FadeIn(you), FadeIn(letter), run_time=0.8)
            self.play(letter.animate.move_to(box[1]), run_time=0.7)
            self.play(you.animate.shift(LEFT * 0.6).set_opacity(0.4), run_time=0.5)
            self.until(0.5)  # "the postman picks it up later"
            self.play(FadeIn(post), run_time=0.5)
            self.play(letter.animate.next_to(post.body, LEFT, buff=0.1), run_time=0.7)
            later = tag("later, at its own pace", T.PROGRESS, 26).move_to(DOWN * 0.3)
            self.play(FadeIn(later), run_time=0.4)
        self.clear()


class Queue(Reel):  # noqa: F811  (scene name in script.json; shadows components.Queue on purpose)
    def construct(self):
        from common.components import Queue as Q
        prod = svc("Payment", T.PROGRESS, 2.2).move_to(UP * 4.1)
        prod_l = label("producer", size=22, color=T.MUTED).next_to(prod, RIGHT, buff=0.2)
        q = Q(7, None).scale(1.3).move_to(UP * 2.5)
        q_l = label("queue,\non disk", size=22, color=T.MUTED).next_to(q, RIGHT, buff=0.2)
        cons = VGroup(*[svc(n, T.SUCCESS, 1.9) for n in ("SMS", "History", "Rewards")]).arrange(RIGHT, buff=0.25)
        cons.move_to(UP * 0.5)
        cons_l = label("consumers", size=22, color=T.MUTED).next_to(cons, DOWN, buff=0.15)
        p_q = varrow(prod, q, start=prod.get_bottom(), end=q.get_top())
        q_c = VGroup(*[varrow(q, c, start=q.get_bottom(), end=c.get_top()) for c in cons])
        with self.voiceover("r1"):
            self.play(FadeIn(prod), FadeIn(prod_l), run_time=0.5)
            self.play(FadeIn(q), FadeIn(q_l), GrowArrow(p_q), run_time=0.6)
            self.until(0.45)  # "drops a message"
            msg = tag("payment done", T.PROGRESS, 20).next_to(p_q, LEFT, buff=0.15)
            self.play(FadeIn(msg), send(p_q, T.PROGRESS, run_time=0.7), q.push(T.PROGRESS))
            self.play(q.push(T.PROGRESS), q.push(T.PROGRESS), run_time=0.5)
            self.play(Indicate(prod, color=T.SUCCESS), run_time=0.5)

        with self.voiceover("r2"):
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cons], lag_ratio=0.2), FadeIn(cons_l),
                      *[GrowArrow(a) for a in q_c], run_time=1.0)
            for a in q_c:
                self.play(send(a, T.SUCCESS, run_time=0.6))

        with self.voiceover("r3"):
            self.play(Indicate(q_l, color=T.NORMAL), run_time=0.6)
            self.until(0.3)  # "if a consumer crashes"
            self.play(cons[0].set_state(T.FAILURE), run_time=0.5)
            self.play(q.push(T.PROGRESS), q.push(T.PROGRESS), run_time=0.6)
            wait = label("message waits", size=22, color=T.PROGRESS).move_to(DOWN * 0.9)
            self.play(FadeIn(wait), run_time=0.4)
            self.until(0.7)  # "when it comes back"
            self.play(cons[0].set_state(T.SUCCESS), run_time=0.5)
            self.play(send(q_c[0], T.SUCCESS, run_time=0.5), q.pop(), run_time=0.5)
            self.play(send(q_c[0], T.SUCCESS, run_time=0.5), q.pop(), run_time=0.5)
        self.clear()


class Benefits(Reel):
    def construct(self):
        h = heading("Three superpowers")
        items = [("Decoupling", "services don't know each other", T.NORMAL),
                 ("Buffering", "spikes just make the queue longer", T.PROGRESS),
                 ("Reliability", "removed only after processing", T.SUCCESS)]
        rows = VGroup(*[VGroup(tag(a, c, 30), label(b, size=24, color=T.FG)).arrange(DOWN, buff=0.12)
                        for a, b, c in items]).arrange(DOWN, buff=0.45).move_to(UP * 2.2)
        with self.voiceover("b1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(rows[0], shift=UP * 0.2), run_time=0.6)
        with self.voiceover("b2"):
            self.play(FadeIn(rows[1], shift=UP * 0.2), run_time=0.6)
        with self.voiceover("b3"):
            self.play(FadeIn(rows[2], shift=UP * 0.2), run_time=0.6)
        self.clear()


class Tools(Reel):
    def construct(self):
        from common.components import Queue as Q
        h = heading("RabbitMQ vs Kafka")
        rmq_t = tag("RabbitMQ: a queue", T.PROGRESS, 28).move_to(UP * 4.0)
        rq = Q(5, None).scale(1.2).move_to(UP * 3.0)
        for _ in range(5):
            rq.push(T.PROGRESS)
        worker = svc("Worker", T.SUCCESS, 1.8).move_to(UP * 3.0 + RIGHT * 2.6)
        kafka_t = tag("Kafka: a log", T.NORMAL, 28).move_to(UP * 1.4)
        log = VGroup(*[Square(0.5, stroke_color=T.NORMAL, stroke_width=2, fill_color=T.NORMAL, fill_opacity=0.4)
                       for _ in range(8)]).arrange(RIGHT, buff=0).move_to(UP * 0.5)
        teams = VGroup(*[tag(t, T.SUCCESS, 22) for t in ("Fraud", "Analytics", "Rewards")]).arrange(RIGHT, buff=0.2)
        teams.move_to(DOWN * 0.6)
        with self.voiceover("k1"):
            self.play(FadeIn(h), FadeIn(rmq_t), FadeIn(rq), FadeIn(worker), run_time=0.7)
            for _ in range(3):
                self.play(rq.pop(), Indicate(worker, color=T.SUCCESS, scale_factor=1.05), run_time=0.45)
            self.until(0.45)  # "Kafka is a log"
            self.play(FadeIn(kafka_t), FadeIn(log), run_time=0.6)
            self.play(FadeIn(teams), run_time=0.5)
            ptrs = VGroup(*[Triangle(fill_color=T.SUCCESS, fill_opacity=1, stroke_width=0).scale(0.12).rotate(PI)
                            .next_to(log[0], UP, buff=0.05).shift(RIGHT * 0.1 * i) for i in range(3)])
            self.play(FadeIn(ptrs), run_time=0.3)
            self.play(ptrs[0].animate.next_to(log[6], UP, buff=0.05), ptrs[1].animate.next_to(log[3], UP, buff=0.05),
                      ptrs[2].animate.next_to(log[5], UP, buff=0.05), run_time=1.2)
            stay = label("messages stay for days", size=22, color=T.NORMAL).next_to(teams, DOWN, buff=0.15)
            self.play(FadeIn(stay), run_time=0.4)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("When NOT to queue")
        bal = tag("“What's my balance?”", T.NORMAL, 30).move_to(UP * 3.0)
        need = tag("Needs an answer now", T.FAILURE, 28).move_to(UP * 1.8)
        ev = tag("Queues = eventual, not instant", T.PROGRESS, 26).move_to(UP * 0.4)
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.25)
            self.play(FadeIn(bal), run_time=0.5)
            self.play(FadeIn(need), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(ev), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Producers drop messages", T.PROGRESS), ("Consumers process later", T.SUCCESS),
                          ("Nothing gets lost", T.NORMAL)],
                   "Microservices vs monolith", 18)
