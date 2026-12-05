"""Backend Dev Playlist #38: Message queues, Kafka / RabbitMQ basics (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, Queue, CodeBlock, Request, label, heading
from common.reel import Reel, big_text, tag, mono_tag, varrow

T.apply(vertical=True)


def down(a, b, color=T.MUTED):
    return Arrow(a.get_bottom(), b.get_top(), buff=0.08, color=color, stroke_width=T.STROKE,
                 max_tip_length_to_length_ratio=0.3)


class Hook(Reel):
    def construct(self):
        api = Step("Order API", width=2.6, height=0.75, size=26).move_to(UP * 4.15)
        chain = VGroup(*[Step(n, width=2.6, height=0.65, size=24) for n in ("SMS", "Email", "Invoice", "Analytics")])
        chain.arrange(DOWN, buff=0.35).move_to(UP * 1.55)
        arrows = VGroup(down(api, chain[0]), *[down(a, b) for a, b in zip(chain[:-1], chain[1:])])
        with self.voiceover("h1"):
            self.play(FadeIn(api), run_time=0.4)
            self.until(0.3)
            for a, c in zip(arrows, chain):
                self.play(GrowArrow(a), FadeIn(c), run_time=0.35)
        fail = tag("whole order fails", T.FAILURE, 28).move_to(DOWN * 0.95)
        with self.voiceover("h2"):
            self.play(chain[0].set_state(T.FAILURE), run_time=0.5)
            self.until(0.4)
            self.play(chain[1:].animate.set_opacity(0.3), api.set_state(T.FAILURE), run_time=0.5)
            self.play(FadeIn(fail, shift=UP * 0.2), run_time=0.5)
        self.clear()


class QueueScene(Reel):
    def construct(self):
        h = heading("Put a queue in between")
        prod = Step("Order API (producer)", width=3.6, height=0.75, size=24, color=T.PROGRESS).move_to(UP * 3.8)
        q = Queue(6, None).scale(1.2).move_to(UP * 2.5)
        ql = label("orders queue", size=22, color=T.MUTED).next_to(q, RIGHT, buff=0.25)
        q.add(ql)
        cons = VGroup(*[Step(n, width=1.9, height=0.65, size=22, color=T.SUCCESS) for n in ("SMS", "Email", "Invoice")])
        cons.arrange(RIGHT, buff=0.3).move_to(UP * 0.9)
        a1 = down(prod, q.cells)
        outs = VGroup(*[Arrow(q.cells.get_bottom(), c.get_top(), buff=0.08, color=T.MUTED, stroke_width=2,
                              max_tip_length_to_length_ratio=0.25) for c in cons])
        ok = tag("user gets a reply now", T.SUCCESS, 24).move_to(UP * 4.5 + RIGHT * 0.0)
        with self.voiceover("q1"):
            self.play(Write(h), FadeIn(prod), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(q), GrowArrow(a1), run_time=0.5)
            self.play(q.push(T.PROGRESS), run_time=0.3)
            self.until(0.7)
            self.play(FadeIn(cons), Create(outs), run_time=0.6)
        wait = tag("SMS down: messages wait", T.PROGRESS, 24).move_to(DOWN * 0.4)
        with self.voiceover("q2"):
            self.play(cons[0].set_state(T.FAILURE), run_time=0.4)
            for _ in range(4):
                self.play(q.push(T.PROGRESS), run_time=0.25)
            self.play(FadeIn(wait), run_time=0.4)
            self.until(0.65)
            self.play(cons[0].set_state(T.SUCCESS), run_time=0.4)
            for _ in range(5):
                self.play(q.pop(), run_time=0.2)
        self.clear()


class ProdCons(Reel):
    def construct(self):
        h = heading("Producer and consumer")
        prod = CodeBlock('ch.publish("orders",\n  JSON.stringify({ orderId: 71 }));', language="javascript",
                         filename="order-api.js", size=26).move_to(UP * 3.3)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(prod), run_time=0.6)
        cons = CodeBlock('ch.consume("orders", async (m) => {\n  await sendSms(m);\n  ch.ack(m);\n});',
                         language="javascript", filename="sms-worker.js", size=26).move_to(UP * 0.9)
        with self.voiceover("c2"):
            self.play(FadeIn(cons, shift=UP * 0.2), run_time=0.6)
            self.until(0.35)
            self.play(Create(m := cons.mark(1, color=T.PROGRESS)), run_time=0.4)
            self.until(0.6)
            self.play(ReplacementTransform(m, cons.mark(2, color=T.SUCCESS)), run_time=0.4)
        self.clear()


class Kinds(Reel):
    def construct(self):
        h = heading("RabbitMQ vs Kafka")
        rt = tag("RabbitMQ: a queue", T.NORMAL, 28).move_to(UP * 3.9)
        rq = Queue(6, None).scale(1.2).move_to(UP * 3.0)
        for _ in range(4):
            rq.push(T.NORMAL)
        rq.cells[:4].set_fill(T.NORMAL, opacity=0.85)
        rq.count = 4
        rl = label("acked = deleted", size=22, color=T.MUTED).next_to(rq, DOWN, buff=0.15)
        with self.voiceover("k1"):
            self.play(Write(h), FadeIn(rt), FadeIn(rq), run_time=0.6)
            self.until(0.45)
            self.play(rq.pop(), run_time=0.4)
            self.play(rq.pop(), FadeIn(rl), run_time=0.4)
        kt = tag("Kafka: a log", T.SUCCESS, 28).move_to(UP * 1.5)
        cells = VGroup(*[VGroup(Square(0.5, stroke_color=T.SUCCESS, stroke_width=2, fill_color=T.SUCCESS, fill_opacity=0.3),
                                label(str(i), size=20)) for i in range(9)]).arrange(RIGHT, buff=0.02).move_to(UP * 0.5)
        for c in cells:
            c[1].move_to(c[0])
        ga = VGroup(Arrow(UP * 0.5, ORIGIN, buff=0, color=T.PROGRESS, stroke_width=4, max_tip_length_to_length_ratio=0.4),
                    label("group A", size=20, color=T.PROGRESS))
        ga[1].next_to(ga[0], DOWN, buff=0.05)
        gb = VGroup(Arrow(UP * 0.5, ORIGIN, buff=0, color=T.NORMAL, stroke_width=4, max_tip_length_to_length_ratio=0.4),
                    label("group B", size=20, color=T.NORMAL))
        gb[1].next_to(gb[0], DOWN, buff=0.05)
        ga.next_to(cells[3], DOWN, buff=0.05)
        gb.next_to(cells[7], DOWN, buff=0.05)
        with self.voiceover("k2"):
            self.play(FadeIn(kt), LaggedStart(*[FadeIn(c) for c in cells], lag_ratio=0.08), run_time=1.0)
            self.until(0.4)
            self.play(FadeIn(ga), FadeIn(gb), run_time=0.5)
            self.until(0.75)
            self.play(ga.animate.next_to(cells[0], DOWN, buff=0.05), run_time=0.7)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Crashes and poison")
        q = Queue(5, None).scale(1.2).move_to(UP * 3.5 + LEFT * 1.2)
        w = Step("worker", width=2.0, height=0.75, size=24, color=T.SUCCESS).move_to(UP * 3.5 + RIGHT * 2.2)
        msg = Request(T.PROGRESS).move_to(q.cells[0])
        x = Cross(w, stroke_color=T.FAILURE, stroke_width=6).scale(0.8)
        again = tag("no ack: delivered again", T.PROGRESS, 24).move_to(UP * 2.3)
        idem = tag("handlers must be idempotent", T.SUCCESS, 24).move_to(UP * 1.5)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(q), FadeIn(w), FadeIn(msg), run_time=0.6)
            self.play(msg.animate.move_to(w.get_left() + LEFT * 0.3), run_time=0.5)
            self.until(0.2)
            self.play(Create(x), run_time=0.4)
            self.play(msg.animate.move_to(q.cells[0]), FadeIn(again), run_time=0.6)
            self.until(0.65)
            self.play(FadeIn(idem, shift=UP * 0.2), run_time=0.5)
        dlq = Queue(4, None, color=T.FAILURE).scale(1.1).move_to(DOWN * 0.3)
        dlq.add(label("dead-letter queue", size=22, color=T.FAILURE).next_to(dlq, DOWN, buff=0.15))
        poison = Request(T.FAILURE).move_to(UP * 0.6 + LEFT * 2.5)
        with self.voiceover("f2"):
            self.play(FadeIn(dlq), FadeIn(poison), run_time=0.5)
            self.play(poison.animate.move_to(dlq.cells[0]), run_time=0.7)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("When not to queue")
        a = tag("need an answer now: just call", T.FAILURE, 26).move_to(UP * 3.0)
        b = tag("queues add delay + moving parts", T.PROGRESS, 26).move_to(UP * 2.0)
        c = tag("use them for 'a moment later' work", T.SUCCESS, 26).move_to(UP * 1.0)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Producers drop messages", T.PROGRESS), ("Consumers go at their pace", T.SUCCESS),
                          ("Ack, redeliver, be idempotent", T.FAILURE)], "Background jobs and workers", 39)
