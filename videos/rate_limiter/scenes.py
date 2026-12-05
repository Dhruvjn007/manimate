"""Design a rate limiter (~6.5 min).

Audio:    python -m common.tts videos/rate_limiter
Preview:  python -m common.build videos/rate_limiter
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

from manim import *  # noqa: F403

from common import theme as T
from common.components import (Client, Server, Database, Queue, Step, Bucket, CodeSnippet,
                               connect, send, label, title, heading, bubble, chip, text_panel)
from common.narration import NarratedScene

T.apply()


# ---------- helpers ----------

def outline(component, color, part="frame"):
    """Animation: recolor a component part's outline by animating the whole component
    (animating the part alone would hide what's drawn on top of it)."""
    component.generate_target()
    getattr(component.target, part).set_stroke(color)
    return MoveToTarget(component)


def anchor(limiter_name="Rate limiter", n_clients=3):
    """Clients -> limiter -> servers. g.clients, g.limiter, g.servers, g.ins, g.outs."""
    clients = VGroup(*[Client(None) for _ in range(n_clients)]).scale(0.7).arrange(DOWN, buff=0.45)
    clients.move_to(LEFT * 5.4)
    limiter = Step(limiter_name, width=2.6, height=1.0).move_to(LEFT * 0.9)
    servers = VGroup(Server(None), Server(None)).scale(0.7).arrange(DOWN, buff=0.5).move_to(RIGHT * 4.4)
    mid = (n_clients - 1) / 2
    ins = VGroup(*[connect(c, limiter, end_shift=UP * 0.25 * (mid - i)) for i, c in enumerate(clients)])
    outs = VGroup(*[Arrow(limiter.get_right(), s.body.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE,
                          max_tip_length_to_length_ratio=0.12) for s in servers])
    g = VGroup(clients, limiter, servers, ins, outs)
    g.clients, g.limiter, g.servers, g.ins, g.outs = clients, limiter, servers, ins, outs
    return g


class Scene_(NarratedScene):
    def clear(self, run_time=0.6, keep=()):
        gone = [m for m in self.mobjects if m not in keep]
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)


# ---------- 1. Problem ----------

class Problem(Scene_):
    def construct(self):
        clients = VGroup(*[Client(None) for _ in range(4)]).scale(0.65).arrange(DOWN, buff=0.4).move_to(LEFT * 5.4)
        queue = Queue(6, "Queue").move_to(RIGHT * 1.0)
        server = Server("API").move_to(RIGHT * 4.8)
        ins = VGroup(*[connect(c, queue, end_shift=UP * 0.12 * (1.5 - i)) for i, c in enumerate(clients)])
        out = connect(queue, server)

        with self.voiceover("p1"):
            self.play(FadeIn(clients), FadeIn(queue), FadeIn(server), *[GrowArrow(a) for a in ins], GrowArrow(out),
                      run_time=1.0)
            self.play(LaggedStart(*[send(a, T.NORMAL, run_time=1.0) for a in ins], lag_ratio=0.2),
                      send(out, T.SUCCESS, run_time=1.4))
            self.until(0.75)  # "one client goes wild"
            bad = clients[0]
            tag = label("Buggy script", size=22, color=T.FAILURE).next_to(bad, UP, buff=0.15)
            self.play(outline(bad, T.FAILURE), FadeIn(tag), run_time=0.5)

        with self.voiceover("p2"):
            self.until(0.3)  # "hundreds of requests a second"
            flood = LaggedStart(*[send(ins[0], T.FAILURE, run_time=0.7) for _ in range(14)], lag_ratio=0.12)
            fills = Succession(*[queue.push(T.PROGRESS) for _ in range(6)], run_time=2.2)
            self.play(flood, fills, server.set_status(T.PROGRESS), run_time=2.6)
            self.until(0.75)  # "slows to a crawl"
            self.play(server.set_status(T.FAILURE), *[c.animate.set_fill(T.FAILURE, opacity=0.85) for c in queue.cells],
                      run_time=0.6)

        motto = label("One client, everyone suffers", size=32, color=T.FAILURE).to_edge(UP, buff=0.6)
        with self.voiceover("p3"):
            self.play(*[send(a, T.NORMAL, run_time=1.4, lost_at=0.75) for a in ins[1:]])
            self.until(0.5)
            self.play(Write(motto), run_time=0.8)

        self.clear()


# ---------- 2. Bouncer ----------

class Bouncer(Scene_):
    def construct(self):
        club = RoundedRectangle(width=2.6, height=3.0, corner_radius=0.15, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                                fill_color=T.PANEL, fill_opacity=1).move_to(RIGHT * 4.0)
        club_name = label("Club").next_to(club, UP, buff=0.2)
        guard = VGroup(Circle(radius=0.4, stroke_color=T.PROGRESS, stroke_width=T.STROKE, fill_color=T.PANEL,
                              fill_opacity=1), label("B", size=30, color=T.PROGRESS))
        guard[1].move_to(guard[0])
        guard.move_to(RIGHT * 1.6 + UP * 0.9)
        g_name = label("Bouncer", size=22, color=T.PROGRESS).next_to(guard, UP, buff=0.15)
        people = VGroup(*[Dot(radius=0.14, color=T.NORMAL) for _ in range(8)]).arrange(LEFT, buff=0.35)
        people.move_to(LEFT * 2.4)
        door = club.get_left()

        with self.voiceover("b1"):
            self.play(FadeIn(club), FadeIn(club_name), FadeIn(guard), FadeIn(g_name), FadeIn(people), run_time=0.8)
            self.until(0.2)  # "lets people in at a steady pace"
            for i in range(4):
                self.play(people[i].animate.move_to(club.get_center() + [(i % 2 - 0.5) * 0.8, 0.6 - 0.5 * (i // 2), 0])
                          .set_color(T.SUCCESS), run_time=0.6)
            self.until(0.65)  # "not now, come back later"
            self.play(*[people[i].animate.set_color(T.FAILURE).shift(LEFT * 1.5) for i in range(4, 8)],
                      Indicate(guard, color=T.FAILURE), run_time=0.8)

        g = anchor()
        with self.voiceover("b2"):
            self.clear(run_time=0.5)
            self.play(FadeIn(g.clients), FadeIn(g.servers), run_time=0.5)
            self.play(FadeIn(g.limiter), *[GrowArrow(a) for a in g.ins], *[GrowArrow(a) for a in g.outs], run_time=0.8)
            self.until(0.55)  # "let it through, or turn it away"
            self.play(send(g.ins[0], T.NORMAL, run_time=0.8), send(g.ins[1], T.NORMAL, run_time=0.8))
            self.play(send(g.outs[0], T.SUCCESS, run_time=0.8), send(g.ins[1], T.FAILURE, run_time=0.8, reverse=True))

        self.clear()


# ---------- 3. Requirements ----------

class Requirements(Scene_):
    def construct(self):
        head = heading("Requirements")
        chips = [chip(t, T.NORMAL, size=28) for t in
                 ("Per user, IP or API key", "Fast: under 1 ms", "Works across servers", "Says when to retry")]
        grid = VGroup(*chips).arrange_in_grid(2, 2, buff=(0.8, 0.9)).move_to(DOWN * 0.3)

        with self.voiceover("r1"):
            self.play(FadeIn(head), run_time=0.6)

        with self.voiceover("r2"):
            for c, at in zip(chips[:2], (0.05, 0.5)):
                self.until(at)
                self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)

        with self.voiceover("r3"):
            for c, at in zip(chips[2:], (0.05, 0.55)):
                self.until(at)
                self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)

        self.clear()


# ---------- 4. Token bucket ----------

class TokenBucket(Scene_):
    def construct(self):
        head = heading("Token bucket")
        client = Client("Client").move_to(LEFT * 5.4)
        bucket = Bucket(10, 5, "Token bucket").move_to(LEFT * 0.8).empty()
        server = Server("API").move_to(RIGHT * 4.6)
        a1, a2 = connect(client, bucket), connect(bucket, server)
        rate = chip("holds 10 · refills 5 / s", T.PROGRESS).next_to(bucket, UP, buff=0.4)

        def request(ok=True):
            if ok:
                return Succession(send(a1, T.NORMAL, run_time=0.7),
                                  AnimationGroup(bucket.take(), send(a2, T.SUCCESS, run_time=0.7)))
            return Succession(send(a1, T.NORMAL, run_time=0.7), send(a1, T.FAILURE, run_time=0.7, reverse=True))

        with self.voiceover("t1"):
            self.play(FadeIn(head), FadeIn(client), FadeIn(bucket), FadeIn(server), GrowArrow(a1), GrowArrow(a2),
                      run_time=0.8)
            self.until(0.3)  # "holds up to ten tokens"
            self.play(FadeIn(rate), bucket.refill(), run_time=2.0)

        with self.voiceover("t2"):
            self.play(LaggedStart(request(), request(), request(), lag_ratio=0.5), run_time=3.0)
            self.play(bucket.refill(), run_time=0.8)

        rejected = label("rejected", size=22, color=T.FAILURE).next_to(client, UP, buff=0.2)
        with self.voiceover("t3"):
            self.until(0.15)  # "a burst of twelve"
            burst = [send(a1, T.NORMAL, run_time=0.7) for _ in range(12)]
            self.play(LaggedStart(*burst, lag_ratio=0.1), run_time=1.8)
            self.until(0.35)  # "first ten each grab a token"
            self.play(LaggedStart(*[AnimationGroup(bucket.take(), send(a2, T.SUCCESS, run_time=0.6)) for _ in range(10)],
                                  lag_ratio=0.15), run_time=2.4)
            self.until(0.7)   # "the last two find the bucket empty"
            self.play(LaggedStart(*[send(a1, T.FAILURE, run_time=0.7, reverse=True) for _ in range(2)], lag_ratio=0.3),
                      FadeIn(rejected), run_time=1.0)

        moral = label("Bursts allowed, average capped", size=28, color=T.SUCCESS).to_edge(DOWN, buff=0.6)
        with self.voiceover("t4"):
            self.play(FadeOut(rejected), bucket.refill(), run_time=1.6)
            self.play(LaggedStart(request(), request(), lag_ratio=0.5), run_time=2.0)
            self.until(0.6)
            self.play(FadeIn(moral), run_time=0.5)

        self.clear()


# ---------- 5. Leaky bucket ----------

class LeakyBucket(Scene_):
    def construct(self):
        head = heading("Leaky bucket")
        client = Client("Client").move_to(LEFT * 5.4)
        queue = Queue(6, "Queue").move_to(LEFT * 0.6)
        server = Server("API").move_to(RIGHT * 4.6)
        a1, a2 = connect(client, queue), connect(queue, server)
        rate = chip("drains 5 / s", T.PROGRESS).next_to(queue, UP, buff=0.4)

        with self.voiceover("l1"):
            self.play(FadeIn(head), FadeIn(client), FadeIn(queue), FadeIn(server), GrowArrow(a1), GrowArrow(a2),
                      run_time=0.8)
            self.until(0.3)  # "pour into a queue"
            for _ in range(2):
                self.play(send(a1, T.NORMAL, run_time=0.6), queue.push(T.NORMAL), run_time=0.6)
            self.until(0.6)  # "leak out the bottom at a fixed rate"
            self.play(FadeIn(rate), run_time=0.4)
            for _ in range(2):
                self.play(queue.pop(), send(a2, T.SUCCESS, run_time=0.7), run_time=0.7)

        full = label("full: drop", size=22, color=T.FAILURE).next_to(queue, DOWN, buff=0.7)
        with self.voiceover("l2"):
            self.play(LaggedStart(*[send(a1, T.NORMAL, run_time=0.6) for _ in range(6)], lag_ratio=0.15),
                      Succession(*[queue.push(T.NORMAL) for _ in range(6)]), run_time=1.8)
            self.until(0.55)  # "once it's full"
            self.play(LaggedStart(*[send(a1, T.FAILURE, run_time=0.8, lost_at=0.85) for _ in range(3)], lag_ratio=0.25),
                      FadeIn(full), run_time=1.4)

        smooth = label("Smooth output", size=28, color=T.SUCCESS).next_to(server, UP, buff=0.4)
        with self.voiceover("l3"):
            self.play(FadeOut(full), FadeIn(smooth), run_time=0.4)
            for _ in range(6):
                self.play(queue.pop(), send(a2, T.SUCCESS, run_time=0.75), run_time=0.75)

        self.clear()


# ---------- 6. Fixed window ----------

class FixedWindow(Scene_):
    def construct(self):
        head = heading("Fixed window")
        w1 = Rectangle(width=5.6, height=1.2, stroke_color=T.NORMAL, stroke_width=2, fill_color=T.PANEL,
                       fill_opacity=1).move_to(LEFT * 3.0 + DOWN * 0.4)
        w2 = w1.copy().next_to(w1, RIGHT, buff=0)
        times = VGroup(label("12:00", size=20, color=T.MUTED).next_to(w1.get_corner(DL), DOWN, buff=0.15),
                       label("12:01", size=20, color=T.MUTED).next_to(w1.get_corner(DR), DOWN, buff=0.15),
                       label("12:02", size=20, color=T.MUTED).next_to(w2.get_corner(DR), DOWN, buff=0.15))
        limit = chip("limit: 5 per minute", T.PROGRESS).to_edge(UP, buff=1.3)

        def counter(n, window, color=T.FG):
            return label(f"{n} / 5", size=28, color=color).next_to(window, UP, buff=0.25)

        def tick(x, color=T.SUCCESS):
            return Dot([x, w1.get_center()[1], 0], radius=0.11, color=color)

        c1, c2 = counter(0, w1), counter(0, w2)
        with self.voiceover("f1"):
            self.play(FadeIn(head), FadeIn(w1), FadeIn(w2), FadeIn(times), run_time=0.8)
            self.until(0.3)
            self.play(FadeIn(c1), FadeIn(c2), run_time=0.4)
            self.until(0.75)  # "the limit is five"
            self.play(FadeIn(limit), run_time=0.4)

        ticks = VGroup()
        with self.voiceover("f2"):
            for i, x in enumerate([-5.2, -4.5, -3.8, -3.1, -2.4]):
                t = tick(x)
                ticks.add(t)
                new = counter(i + 1, w1)
                self.play(FadeIn(t, scale=2), Transform(c1, new), run_time=0.4)
            self.until(0.3)  # "the sixth request ... is rejected"
            sixth = tick(-1.6, T.FAILURE)
            ticks.add(sixth)
            self.play(FadeIn(sixth, scale=2), c1.animate.set_color(T.FAILURE), run_time=0.5)
            self.until(0.7)  # "next minute starts, the counter resets"
            self.play(Indicate(c2, color=T.SUCCESS), w2.animate.set_stroke(T.SUCCESS), run_time=0.8)

        boundary = Line(w1.get_corner(UR) + UP * 0.2, w1.get_corner(DR) + DOWN * 0.2, color=T.FAILURE, stroke_width=5)
        with self.voiceover("f3"):
            self.play(FadeOut(ticks), Transform(c1, counter(0, w1)), w2.animate.set_stroke(T.NORMAL), run_time=0.5)
            left = VGroup(*[tick(x) for x in (-1.15, -0.95, -0.75, -0.55, -0.35)])
            right = VGroup(*[tick(x) for x in (-0.05, 0.15, 0.35, 0.55, 0.75)])
            self.until(0.15)  # "five at the very end of one minute"
            self.play(LaggedStart(*[FadeIn(t, scale=2) for t in left], lag_ratio=0.2),
                      Transform(c1, counter(5, w1)), run_time=1.0)
            self.until(0.35)  # "five more right at the start of the next"
            self.play(LaggedStart(*[FadeIn(t, scale=2) for t in right], lag_ratio=0.2),
                      Transform(c2, counter(5, w2)), run_time=1.0)
            self.until(0.62)  # "ten requests in two seconds"
            brace = Brace(VGroup(left, right), DOWN, color=T.FAILURE).shift(DOWN * 0.55)
            words = label("10 in 2 seconds", size=26, color=T.FAILURE).next_to(brace, DOWN, buff=0.15)
            self.play(Create(boundary), FadeIn(brace), FadeIn(words),
                      *[t.animate.set_color(T.FAILURE) for t in [*left, *right]], run_time=0.8)

        self.clear()


# ---------- 7. Sliding window ----------

class SlidingWindow(Scene_):
    def construct(self):
        head = heading("Sliding window")
        axis = Line(LEFT * 6.0, RIGHT * 2.6, color=T.MUTED, stroke_width=2).shift(DOWN * 0.4)
        xs = [-5.6, -5.0, -4.1, -3.7, -2.9, -2.2, -1.9, -1.0, -0.4, 0.3, 1.0, 1.8]
        dots = VGroup(*[Dot([x, axis.get_center()[1], 0], radius=0.1, color=T.NORMAL) for x in xs])
        window = Rectangle(width=3.4, height=1.1, stroke_color=T.PROGRESS, stroke_width=3, fill_color=T.PROGRESS,
                           fill_opacity=0.12).move_to([-4.3, axis.get_center()[1], 0])
        count = always_redraw(lambda: label(
            f"last 60 s: {sum(abs(d.get_x() - window.get_x()) < window.width / 2 for d in dots)}",
            size=24, color=T.PROGRESS).next_to(window, UP, buff=0.2))
        stamps = ["12:00:03", "12:00:11", "12:00:26", "12:00:31", "12:00:44", "12:00:52", "12:01:05", "12:01:09"]
        log = VGroup(*[chip(s, T.NORMAL, size=18) for s in stamps]).arrange(DOWN, buff=0.12).move_to(RIGHT * 5.0 + DOWN * 0.6)
        log_name = label("Log", size=22, color=T.MUTED).next_to(log, UP, buff=0.2)

        with self.voiceover("s1"):
            self.play(FadeIn(head), Create(axis), FadeIn(dots), run_time=0.8)
            self.play(FadeIn(window), FadeIn(count), run_time=0.5)
            self.play(window.animate.move_to([0.8, axis.get_center()[1], 0]), run_time=3.0, rate_func=linear)
            self.until(0.6)  # "keeps a timestamp for every request"
            self.play(FadeIn(log_name), LaggedStart(*[FadeIn(c) for c in log[:4]], lag_ratio=0.2), run_time=0.8)

        with self.voiceover("s2"):
            self.play(LaggedStart(*[FadeIn(c) for c in log[4:]], lag_ratio=0.2), run_time=0.8)
            self.until(0.35)  # "for millions of users"
            millions = label("× millions of users", size=24, color=T.FAILURE).next_to(log_name, UP, buff=0.2)
            self.play(FadeIn(millions), log.animate.set_color(T.FAILURE), run_time=0.6)

        prev = Rectangle(width=4.0, height=1.2, stroke_color=T.NORMAL, stroke_width=2, fill_color=T.PANEL,
                         fill_opacity=1).move_to(LEFT * 2.5 + DOWN * 0.6)
        curr = prev.copy().next_to(prev, RIGHT, buff=0)
        p_lab = label("previous minute: 8", size=24).next_to(prev, DOWN, buff=0.25)
        c_lab = label("current minute: 3", size=24).next_to(curr, DOWN, buff=0.25)
        with self.voiceover("s3"):
            self.remove(count)
            self.clear(run_time=0.5, keep=[head])
            self.play(FadeIn(prev), FadeIn(curr), run_time=0.6)
            self.until(0.45)  # "just two numbers"
            self.play(FadeIn(p_lab), run_time=0.4)
            self.until(0.75)
            self.play(FadeIn(c_lab), run_time=0.4)

        now_x = curr.get_left()[0] + 0.3 * curr.width
        now = DashedLine([now_x, prev.get_top()[1] + 0.4, 0], [now_x, prev.get_bottom()[1] - 0.1, 0], color=T.FG)
        now_lab = label("now: 30% in", size=20).next_to(now, UP, buff=0.1)
        slide = Rectangle(width=prev.width, height=1.2, stroke_color=T.PROGRESS, stroke_width=3, fill_color=T.PROGRESS,
                          fill_opacity=0.15).move_to([now_x - prev.width / 2, prev.get_center()[1], 0])
        overlap = label("70% of previous", size=20, color=T.PROGRESS).move_to(
            [(prev.get_left()[0] + 0.3 * prev.width + prev.get_right()[0]) / 2, prev.get_center()[1], 0])
        formula = label("8 × 0.7 + 3 = 8.6", size=32, color=T.FG).to_edge(UP, buff=1.3)
        verdict = label("under the limit of 10: allow", size=26, color=T.SUCCESS).next_to(formula, DOWN, buff=0.2)
        with self.voiceover("s4"):
            self.play(Create(now), FadeIn(now_lab), run_time=0.5)
            self.until(0.2)  # "seventy percent of the previous count"
            self.play(FadeIn(slide), FadeIn(overlap), run_time=0.7)
            self.until(0.45)
            self.play(Write(formula), run_time=0.9)
            self.until(0.7)  # "compare that to the limit"
            self.play(FadeIn(verdict), run_time=0.5)

        self.clear()


# ---------- 8. Compare ----------

class Compare(Scene_):
    def construct(self):
        head = heading("Which one?")
        G, R, F = T.SUCCESS, T.FAILURE, T.FG
        rows = [("Algorithm", "Memory", "Bursts", "Accuracy"),
                ("Token bucket", ("Low", G), ("Allowed", G), ("Good", G)),
                ("Leaky bucket", ("Low", G), ("Smoothed out", F), ("Good", G)),
                ("Fixed window", ("Lowest", G), ("Edge bursts", R), ("Rough", R)),
                ("Sliding log", ("High", R), ("Exact", G), ("Exact", G)),
                ("Sliding counter", ("Low", G), ("Smoothed", F), ("Close", G))]
        cells = VGroup()
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                text, color = (cell, T.MUTED if r == 0 else F) if isinstance(cell, str) else cell
                cells.add(label(text, size=26 if r == 0 else 24, color=color))
        table = cells.arrange_in_grid(6, 4, buff=(0.9, 0.42), col_alignments="llll").move_to(DOWN * 0.3)
        row_groups = [VGroup(*cells[4 * r:4 * r + 4]) for r in range(6)]

        with self.voiceover("c1"):
            self.play(FadeIn(head), FadeIn(row_groups[0]), run_time=0.6)

        with self.voiceover("c2"):
            for g, at in zip(row_groups[1:], (0.0, 0.17, 0.35, 0.55, 0.72)):
                self.until(at)
                self.play(FadeIn(g, shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.85)  # "a great default"
            boxes = [SurroundingRectangle(row_groups[i], color=T.SUCCESS, buff=0.12, corner_radius=0.08) for i in (1, 5)]
            self.play(*[Create(b) for b in boxes], run_time=0.6)

        self.clear()


# ---------- 9. Where to put it ----------

class WhereToPut(Scene_):
    def construct(self):
        head = heading("Where does it live?")
        clients = VGroup(*[Client(None) for _ in range(3)]).scale(0.7).arrange(DOWN, buff=0.6).move_to(LEFT * 4.8)
        servers = VGroup(*[Server(None) for _ in range(3)]).scale(0.6).arrange(DOWN, buff=0.5).move_to(RIGHT * 2.0)
        local = VGroup(*[chip("limiter", T.PROGRESS, size=18).next_to(s, RIGHT, buff=0.2) for s in servers])
        arrows = VGroup(*[connect(c, s) for c, s in zip(clients, servers)])
        slice_ = label("each sees only a slice", size=24, color=T.FAILURE).next_to(servers, DOWN, buff=0.35)

        with self.voiceover("w1"):
            self.play(FadeIn(head), FadeIn(clients), FadeIn(servers), *[GrowArrow(a) for a in arrows], run_time=0.8)
            self.until(0.2)  # "inside each server"
            self.play(FadeIn(local), run_time=0.5)
            self.play(*[send(a, T.NORMAL, run_time=1.0) for a in arrows])
            self.until(0.7)  # "the totals are wrong"
            self.play(FadeIn(slice_), *[recolor_chip(c, T.FAILURE) for c in local], run_time=0.6)

        phone = Client("Client").scale(1.2).move_to(LEFT * 1.0)
        inside = chip("limiter", T.PROGRESS, size=20).next_to(phone, UP, buff=0.2)
        cross = VGroup(Line(UL, DR), Line(UR, DL)).scale(0.7).set_stroke(T.FAILURE, 6).move_to(phone.body)
        nope = label("Can't be trusted", size=26, color=T.FAILURE).next_to(phone, RIGHT, buff=0.6)
        with self.voiceover("w2"):
            self.clear(run_time=0.4, keep=[head])
            self.play(FadeIn(phone), FadeIn(inside), run_time=0.5)
            self.until(0.45)
            self.play(Create(cross), FadeIn(nope), run_time=0.6)

        g = anchor("API gateway")
        with self.voiceover("w3"):
            self.clear(run_time=0.4, keep=[head])
            self.play(FadeIn(g), run_time=0.8)
            self.play(g.limiter.set_state(T.SUCCESS), run_time=0.4)
            self.until(0.6)  # "one place to enforce the rules"
            self.play(*[send(a, T.NORMAL, run_time=0.9) for a in g.ins])
            self.play(*[send(a, T.SUCCESS, run_time=0.9) for a in g.outs])

        self.clear()


def recolor_chip(c, color):
    c.generate_target()
    c.target[0].set_stroke(color).set_fill(color, opacity=0.15)
    return MoveToTarget(c)


# ---------- 10. Distributed ----------

class Distributed(Scene_):
    def construct(self):
        head = heading("Many limiters")
        user = Client("User").move_to(LEFT * 5.6)
        lims = VGroup(*[Step(f"Limiter {i + 1}", width=2.2) for i in range(3)]).arrange(DOWN, buff=0.7).move_to(LEFT * 1.6)
        server = Server("API").move_to(RIGHT * 5.0 + UP * 0.8)
        ins = VGroup(*[connect(user, l, end_shift=UP * 0.0) for l in lims])
        outs = VGroup(*[Arrow(l.get_right(), server.body.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE,
                              max_tip_length_to_length_ratio=0.1) for l in lims])
        counts = VGroup(*[chip("5 / 5", T.SUCCESS, size=20).next_to(l, UP, buff=0.08) for l in lims])

        with self.voiceover("d1"):
            self.play(FadeIn(head), FadeIn(user), FadeIn(lims), FadeIn(server), *[GrowArrow(a) for a in ins],
                      *[GrowArrow(a) for a in outs], run_time=0.9)
            self.until(0.4)  # "each copy keeps its own counter"
            self.play(FadeIn(counts), run_time=0.5)
            self.play(LaggedStart(*[send(a, T.NORMAL, run_time=0.8) for a in ins for _ in range(2)], lag_ratio=0.12),
                      run_time=1.6)
            self.play(*[send(a, T.SUCCESS, run_time=0.8) for a in outs])
            self.until(0.75)  # "three times the limit"
            triple = label("15 allowed: 3× the limit", size=26, color=T.FAILURE).next_to(server, DOWN, buff=0.5)
            self.play(FadeIn(triple), run_time=0.5)

        redis = Database("Redis").scale(0.8).move_to(RIGHT * 2.2 + DOWN * 2.3)
        links = VGroup(*[DashedLine(l.get_right(), redis.body.get_left(), color=T.MUTED, stroke_width=2, buff=0.1)
                         for l in lims])
        shared = chip("count: 4", T.NORMAL, size=22).next_to(redis, RIGHT, buff=0.3)
        with self.voiceover("d2"):
            self.play(FadeOut(counts), FadeOut(triple), run_time=0.4)
            self.until(0.3)  # "usually Redis"
            self.play(FadeIn(redis), Create(links), run_time=0.8)
            self.play(FadeIn(shared), run_time=0.4)
            self.play(*[send(l, T.PROGRESS, run_time=0.8) for l in links])

        with self.voiceover("d3"):
            self.until(0.15)  # "two instances read the count"
            self.play(lims[0].set_state(T.PROGRESS), lims[1].set_state(T.PROGRESS), run_time=0.4)
            reads = VGroup(*[chip("read 4", T.PROGRESS, size=18).next_to(lims[i], LEFT, buff=0.15).shift(DOWN * 0.45)
                             for i in (0, 1)])
            self.play(send(links[0], T.PROGRESS, run_time=0.7, reverse=True),
                      send(links[1], T.PROGRESS, run_time=0.7, reverse=True), FadeIn(reads), run_time=0.7)
            self.until(0.5)  # "both write five"
            writes = VGroup(*[chip("write 5", T.FAILURE, size=18).move_to(r) for r in reads])
            self.play(ReplacementTransform(reads, writes), send(links[0], T.FAILURE, run_time=0.7),
                      send(links[1], T.FAILURE, run_time=0.7), Transform(shared, chip("count: 5", T.FAILURE, size=22)
                                                                         .move_to(shared)), run_time=0.7)
            self.until(0.8)  # "one request slipped through"
            slip = label("2 requests, count only +1", size=24, color=T.FAILURE).next_to(redis, UP, buff=0.3)
            self.play(FadeIn(slip), lims[0].set_state(T.FAILURE), lims[1].set_state(T.FAILURE), run_time=0.5)

        code = CodeSnippet("count = r.incr(key)  # atomic\nr.expire(key, 60)", size=20)
        code.to_corner(UR, buff=0.4).shift(DOWN * 0.9)  # where the server was
        with self.voiceover("d4"):
            self.play(FadeOut(writes), FadeOut(slip), lims[0].set_state(T.NORMAL), lims[1].set_state(T.NORMAL),
                      Transform(shared, chip("count: 4", T.NORMAL, size=22).move_to(shared)), run_time=0.5)
            self.until(0.12)  # "make the update atomic"
            self.play(FadeIn(code, shift=UP * 0.2), FadeOut(server), *[FadeOut(o) for o in outs], run_time=0.6)
            self.until(0.3)
            self.play(send(links[0], T.SUCCESS, run_time=0.6),
                      Transform(shared, chip("count: 5", T.SUCCESS, size=22).move_to(shared)), run_time=0.6)
            self.play(send(links[1], T.SUCCESS, run_time=0.6),
                      Transform(shared, chip("count: 6", T.SUCCESS, size=22).move_to(shared)), run_time=0.6)
            self.until(0.72)  # "a small Lua script inside Redis"
            lua = chip("token bucket? a Lua script in Redis", T.NORMAL, size=20).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(lua), run_time=0.5)

        self.clear()


# ---------- 11. Responses ----------

class Responses(Scene_):
    def construct(self):
        head = heading("Saying no, politely")
        client = Client("Client").move_to(LEFT * 5.3 + UP * 0.2)
        lim = Step("Rate limiter", width=2.6, height=1.0).move_to(LEFT * 1.4 + UP * 0.2)
        arrow = connect(client, lim)
        http = text_panel([("HTTP/1.1 429 Too Many Requests", T.FAILURE), ("Retry-After: 12", T.PROGRESS),
                           ("X-RateLimit-Limit: 100", T.FG), ("X-RateLimit-Remaining: 0", T.FG)],
                          T.FAILURE, mono=True, size=20).move_to(RIGHT * 3.6 + UP * 0.2)

        with self.voiceover("x1"):
            self.play(FadeIn(head), FadeIn(client), FadeIn(lim), GrowArrow(arrow), run_time=0.7)
            self.play(send(arrow, T.NORMAL, run_time=0.8))
            self.play(send(arrow, T.FAILURE, run_time=0.8, reverse=True), FadeIn(http[0]), FadeIn(http[1][0]),
                      run_time=0.8)
            self.until(0.3)  # "Retry-After"
            self.play(FadeIn(http[1][1]), run_time=0.4)
            self.until(0.75)  # "how many requests they have left"
            self.play(FadeIn(http[1][2:]), run_time=0.5)

        def mini(x, name):
            l = Step("Limiter", width=1.8).move_to([x - 1.5, 0.3, 0])
            s = Server(None).scale(0.6).move_to([x + 1.6, 0.3, 0])
            a = connect(l, s)
            r = Database("Redis").scale(0.55).next_to(l, DOWN, buff=0.6)
            x_ = VGroup(Line(UL, DR), Line(UR, DL)).scale(0.3).set_stroke(T.FAILURE, 5).move_to(r.body)
            n = label(name, size=28).next_to(VGroup(l, s), UP, buff=0.6)
            g = VGroup(l, s, a, r, x_, n)
            g.l, g.s, g.a, g.r, g.x, g.n = l, s, a, r, x_, n
            return g

        left, right = mini(-3.4, "Fail open"), mini(3.4, "Fail closed")
        divider = DashedLine(UP * 2.6, DOWN * 2.8, color=T.MUTED, stroke_width=2)
        with self.voiceover("x2"):
            self.clear(run_time=0.4, keep=[head])
            self.play(FadeIn(left.r), FadeIn(right.r), FadeIn(left.l), FadeIn(right.l), FadeIn(left.s),
                      FadeIn(right.s), GrowArrow(left.a), GrowArrow(right.a), Create(divider), run_time=0.7)
            self.play(Create(left.x), Create(right.x), run_time=0.5)  # "Redis itself goes down"
            self.until(0.4)  # "fail open"
            self.play(FadeIn(left.n), run_time=0.4)
            self.play(LaggedStart(*[send(left.a, T.SUCCESS, run_time=0.7) for _ in range(4)], lag_ratio=0.2))
            note = label("up, but unprotected", size=22, color=T.PROGRESS).next_to(left.s, DOWN, buff=0.9)
            self.play(FadeIn(note), run_time=0.4)

        with self.voiceover("x3"):
            self.play(FadeIn(right.n), run_time=0.4)
            self.play(LaggedStart(*[send(right.a, T.FAILURE, run_time=0.7, lost_at=0.2) for _ in range(4)],
                                  lag_ratio=0.2))
            note2 = label("safe, but you're the outage", size=22, color=T.FAILURE).next_to(right.s, DOWN, buff=0.9)
            self.play(FadeIn(note2), run_time=0.4)
            self.until(0.6)  # "most public APIs fail open"
            pick = SurroundingRectangle(VGroup(left.n, left.l, left.s, note), color=T.SUCCESS, buff=0.25,
                                        corner_radius=0.12)
            backup = chip("+ a rough local limit as backup", T.SUCCESS, size=20).to_edge(DOWN, buff=0.35).shift(LEFT * 3.4)
            self.play(Create(pick), FadeIn(backup), run_time=0.7)

        self.clear()


# ---------- 12. When not + recap ----------

class WhenNotRecap(Scene_):
    def construct(self):
        head = heading("When NOT to bother")
        rows = VGroup(
            VGroup(label("Trusted internal calls", size=28), label("→", size=28, color=T.MUTED),
                   label("backpressure", size=28, color=T.SUCCESS)).arrange(RIGHT, buff=0.4),
            VGroup(label("Huge DDoS floods", size=28), label("→", size=28, color=T.MUTED),
                   label("network edge / CDN", size=28, color=T.SUCCESS)).arrange(RIGHT, buff=0.4),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.8).move_to(DOWN * 0.2)

        with self.voiceover("n1"):
            self.play(FadeIn(head), run_time=0.5)
            self.play(FadeIn(rows[0], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.42)  # "not a DDoS shield"
            self.play(FadeIn(rows[1], shift=RIGHT * 0.2), run_time=0.5)

        g = anchor("Rate limiter").shift(UP * 0.6)
        redis = Database("Redis").scale(0.6).next_to(g.limiter, DOWN, buff=0.7)
        link = DashedLine(g.limiter.get_bottom(), redis.body.get_top(), color=T.MUTED, stroke_width=2, buff=0.08)
        recap = [chip("Token bucket or sliding counter", T.SUCCESS), chip("At the gateway", T.SUCCESS),
                 chip("Redis + atomic updates", T.SUCCESS), chip("429 + Retry-After", T.SUCCESS)]
        VGroup(*recap).arrange_in_grid(2, 2, buff=(0.4, 0.25)).to_edge(DOWN, buff=0.35)
        with self.voiceover("n2"):
            self.clear(run_time=0.4)
            self.play(FadeIn(g), run_time=0.7)
            for c, at, extra in zip(recap, (0.12, 0.42, 0.55, 0.78),
                                    ([g.limiter.set_state(T.SUCCESS)], [], [FadeIn(redis), Create(link)], [])):
                self.until(at)
                self.play(FadeIn(c, shift=UP * 0.2), *extra, run_time=0.5)
            self.play(*[send(a, T.NORMAL, run_time=0.8) for a in g.ins])
            self.play(send(g.outs[0], T.SUCCESS, run_time=0.8), send(g.outs[1], T.SUCCESS, run_time=0.8),
                      send(g.ins[2], T.FAILURE, run_time=0.8, reverse=True))
        self.wait(1.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
