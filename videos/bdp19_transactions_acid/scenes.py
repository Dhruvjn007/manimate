"""Backend Dev Playlist #19: Transactions and ACID (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Step, CodeBlock, Request, label, heading
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)


def account(name, amount, x, y):
    box = RoundedRectangle(width=2.6, height=1.3, corner_radius=0.15, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                           fill_color=T.PANEL, fill_opacity=1).move_to([x, y, 0])
    n = label(name, size=26, color=T.MUTED).move_to(box.get_top() + DOWN * 0.3)
    a = Text(f"Rs {amount}", font=T.FONT, font_size=36, color=T.FG, weight="BOLD").move_to(box.get_center() + DOWN * 0.15)
    g = VGroup(box, n, a)
    g.box, g.amt = box, a
    return g


def set_amt(acc, amount, color=T.FG):
    new = Text(f"Rs {amount}", font=T.FONT, font_size=36, color=color, weight="BOLD").move_to(acc.amt)
    return Transform(acc.amt, new)


class Hook(Reel):
    def construct(self):
        a = account("Asha", 2000, -1.8, 3.4)
        r = account("Ravi", 500, 1.8, 3.4)
        s1 = Step("1. Asha -500", width=3.2, height=0.75, size=26).move_to(UP * 1.75)
        s2 = Step("2. Ravi +500", width=3.2, height=0.75, size=26).move_to(UP * 0.75)
        with self.voiceover("h1"):
            self.play(FadeIn(a), FadeIn(r), run_time=0.6)
            self.until(0.4)
            self.play(FadeIn(s1), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(s2), run_time=0.4)
        x = Cross(s2, stroke_color=T.FAILURE, stroke_width=6).scale(0.9)
        gone = tag("Rs 500 vanished", T.FAILURE, 30).move_to(DOWN * 0.6)
        with self.voiceover("h2"):
            self.play(s1.set_state(T.SUCCESS), set_amt(a, 1500, T.PROGRESS), run_time=0.7)
            self.until(0.25)
            self.play(s2.set_state(T.FAILURE), Create(x), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(gone, scale=0.9), run_time=0.5)
        self.clear()


class Txn(Reel):
    def construct(self):
        h = heading("A transaction")
        code = CodeBlock("BEGIN;\nUPDATE accounts SET bal = bal - 500\n  WHERE id = 'asha';\n"
                         "UPDATE accounts SET bal = bal + 500\n  WHERE id = 'ravi';\nCOMMIT;", language="sql",
                         filename="transfer.sql", size=26).move_to(UP * 2.4)
        L = code.lines
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(code.block[0]), FadeIn(code.tab), run_time=0.5)
            self.play(FadeIn(L[1:5]), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(L[0], shift=DOWN * 0.1), FadeIn(L[5], shift=UP * 0.1), run_time=0.5)
            self.play(Indicate(L[0]), Indicate(L[5]), run_time=0.7)
        box = code.mark(1, 4, color=T.SUCCESS)
        aon = tag("all or nothing", T.SUCCESS, 30).move_to(DOWN * 0.6)
        with self.voiceover("t2"):
            self.play(Create(box), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(aon, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Rollback(Reel):
    def construct(self):
        h = heading("Crash? Roll back")
        a = account("Asha", 1500, -1.8, 3.3)
        r = account("Ravi", 500, 1.8, 3.3)
        steps = VGroup(*[Step(t, width=1.6, height=0.65, size=22) for t in ("BEGIN", "debit", "crash", "ROLLBACK")])
        steps.arrange(RIGHT, buff=0.15).move_to(UP * 1.6)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(a), FadeIn(r), run_time=0.6)
            self.play(FadeIn(steps[0]), steps[0].set_state(T.SUCCESS), run_time=0.4)
            self.play(FadeIn(steps[1]), steps[1].set_state(T.SUCCESS), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(steps[2]), steps[2].set_state(T.FAILURE), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(steps[3]), steps[3].set_state(T.PROGRESS), run_time=0.5)
        safe = tag("safe to retry", T.SUCCESS, 28).move_to(UP * 0.2)
        with self.voiceover("r2"):
            self.play(set_amt(a, 2000, T.SUCCESS), run_time=0.7)
            self.until(0.5)
            self.play(FadeIn(safe, shift=UP * 0.2), run_time=0.5)
        self.clear()


class ACID(Reel):
    def construct(self):
        h = heading("ACID")
        rows = [("A", "Atomic", "all or nothing", T.NORMAL), ("C", "Consistent", "CHECK (bal >= 0)", T.PROGRESS),
                ("I", "Isolated", "no half-done work seen", "#B07CFF"), ("D", "Durable", "write-ahead log on disk", T.SUCCESS)]
        built = []
        for (l, w, d, c), y in zip(rows, (3.6, 2.45, 1.3, 0.15)):
            letter = Text(l, font=T.FONT, font_size=60, color=c, weight="BOLD").move_to([-3.0, y, 0])
            word = label(w, size=30, color=T.FG).next_to(letter, RIGHT, buff=0.35).shift(UP * 0.2)
            desc = label(d, size=24, color=T.MUTED).next_to(word, DOWN, buff=0.08, aligned_edge=LEFT)
            built.append(VGroup(letter, word, desc))
        with self.voiceover("a1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(b[0]) for b in built], lag_ratio=0.2), run_time=0.8)
            self.until(0.6)
            self.play(FadeIn(built[0][1:]), run_time=0.5)
        with self.voiceover("a2"):
            self.play(FadeIn(built[1][1:]), run_time=0.5)
        with self.voiceover("a3"):
            self.play(FadeIn(built[2][1:]), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(built[3][1:]), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Long transactions hurt")
        steps = VGroup(Step("BEGIN", width=1.6, height=0.7, size=22, color=T.SUCCESS),
                       Step("payment API: 3 s", width=3.0, height=0.7, size=22, color=T.FAILURE),
                       Step("COMMIT", width=1.6, height=0.7, size=22, color=T.SUCCESS)).arrange(RIGHT, buff=0.12)
        steps.move_to(UP * 3.6)
        lock = tag("row locked: asha", T.PROGRESS, 26).move_to(UP * 2.4)
        waiting = VGroup(*[Request(T.PROGRESS) for _ in range(7)]).arrange(RIGHT, buff=0.3).move_to(UP * 1.2)
        wl = label("requests waiting", size=24, color=T.PROGRESS).next_to(waiting, DOWN, buff=0.15)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(steps), run_time=0.6)
            self.until(0.25)
            self.play(Indicate(steps[1], color=T.FAILURE), run_time=0.7)
            self.play(FadeIn(lock), run_time=0.4)
            self.until(0.6)
            self.play(LaggedStart(*[FadeIn(w, shift=LEFT * 0.3) for w in waiting], lag_ratio=0.2), FadeIn(wl),
                      run_time=1.4)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Limits")
        d1 = Database("orders DB").scale(0.7).move_to(UP * 3.1 + LEFT * 1.8)
        d2 = Database("payments DB").scale(0.7).move_to(UP * 3.1 + RIGHT * 1.8)
        span = DashedVMobject(RoundedRectangle(width=6.6, height=2.2, corner_radius=0.2).move_to(UP * 3.0),
                              num_dashes=40).set_stroke(T.FAILURE, 3)
        saga = tag("needs sagas (later)", T.PROGRESS, 26).move_to(UP * 1.4)
        rules = VGroup(*[tag(t, T.SUCCESS, 26) for t in ("short", "local", "no network calls")]).arrange(RIGHT, buff=0.25)
        rules.move_to(UP * 0.1)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(d1), FadeIn(d2), run_time=0.6)
            self.play(Create(span), run_time=0.6)
            self.play(Create(Cross(span, stroke_color=T.FAILURE, stroke_width=5).scale(0.25)), run_time=0.4)
            self.until(0.35)
            self.play(FadeIn(saga), run_time=0.4)
            self.until(0.6)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in rules], lag_ratio=0.3), run_time=1.0)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Transaction = all or nothing", T.NORMAL), ("ACID is the promise", T.SUCCESS),
                          ("Keep them short", T.PROGRESS)], "Isolation levels and race conditions", 20)
