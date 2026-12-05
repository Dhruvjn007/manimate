"""System Design Playlist #30: Design UPI (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Database, Step, send, label, heading
from common.reel import Reel, Lifelines, Table, big_text, tag

T.apply(vertical=True)

LANES = ["App", "NPCI", "Your bank", "Shop bank"]
XS = [-2.75, -0.92, 0.92, 2.75]


def lanes(top=4.3, bottom=-1.6):
    return Lifelines(LANES, xs=XS, top=top, bottom=bottom, size=22,
                     colors=[T.NORMAL, T.PROGRESS, T.SUCCESS, T.SUCCESS])


def show(scene, m, run_time=0.45):
    scene.play(GrowArrow(m.arrow), *[FadeIn(x) for x in m[1:]], run_time=run_time)


class Hook(Reel):
    def construct(self):
        qr = VGroup(*[Square(0.22, stroke_width=0, fill_color=T.FG, fill_opacity=1 if (i * 7 + i // 7) % 3 else 0)
                      for i in range(49)]).arrange_in_grid(rows=7, cols=7, buff=0.03).move_to(UP * 3.4)
        frame = SurroundingRectangle(qr, color=T.FG, buff=0.15)
        pay = tag("Pay ₹20", T.NORMAL, 30).move_to(UP * 1.6)
        rec = tag("Shop: ₹20 received", T.SUCCESS, 30).move_to(UP * 0.6)
        with self.voiceover("h1"):
            self.play(FadeIn(qr), Create(frame), run_time=0.7)
            self.play(FadeIn(pay, shift=UP * 0.2), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(rec, shift=UP * 0.2), run_time=0.5)
            self.until(0.7)
            q = big_text("Two banks. Two seconds. How?", T.PROGRESS, 30).move_to(DOWN * 0.7)
            self.play(Write(q), run_time=0.8)
        self.clear()


class Players(Reel):
    def construct(self):
        switch = Step("NPCI switch", width=2.8, height=0.9, size=28, color=T.PROGRESS).move_to(UP * 2.2)
        apps = VGroup(*[tag(t, T.NORMAL, 22) for t in ("PhonePe", "GPay", "Paytm")]).arrange(RIGHT, buff=0.2)
        apps.move_to(UP * 4.0)
        banks = VGroup(*[tag(t, T.SUCCESS, 22) for t in ("SBI", "HDFC", "ICICI", "Axis")]).arrange(RIGHT, buff=0.2)
        banks.move_to(UP * 0.4)
        up = VGroup(*[Line(a.get_bottom(), switch.get_top(), color=T.MUTED, stroke_width=2) for a in apps])
        down = VGroup(*[Line(switch.get_bottom(), b.get_top(), color=T.MUTED, stroke_width=2) for b in banks])
        with self.voiceover("r1"):
            self.play(FadeIn(switch), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(apps), FadeIn(banks), Create(up), Create(down), run_time=1.0)
        with self.voiceover("r2"):
            self.play(Indicate(apps[0]), run_time=0.5)
            self.play(Indicate(banks[0], color=T.SUCCESS), run_time=0.5)
            self.play(Indicate(banks[1], color=T.SUCCESS), run_time=0.5)
            self.play(Indicate(switch, color=T.PROGRESS), run_time=0.6)
        vpa = Table(["UPI ID", "bank account"], [["ravi@sbi", "SBI ···4821"], ["chaiwala@hdfc", "HDFC ···0937"]],
                    col_w=[2.6, 2.6], size=22).move_to(DOWN * 1.0)
        with self.voiceover("v1"):
            self.play(FadeIn(vpa), run_time=0.6)
            self.until(0.55)
            self.play(vpa.highlight(2, T.PROGRESS), run_time=0.6)
        self.clear()


class Flow(Reel):
    def construct(self):
        L = lanes()
        with self.voiceover("f1"):
            self.play(FadeIn(L), run_time=0.6)
            m1 = L.msg(0, 1, 3.4, "pay ₹20", T.NORMAL)
            show(self, m1)
            self.until(0.3)
            m2 = L.msg(1, 2, 2.7, "debit ₹20", T.PROGRESS)
            show(self, m2)
            self.until(0.65)
            chk = tag("PIN + balance OK", T.SUCCESS, 20).move_to([XS[2], 2.15, 0])
            self.play(FadeIn(chk), run_time=0.4)
            m3 = L.msg(2, 1, 1.35, "debited", T.SUCCESS)
            show(self, m3)
        with self.voiceover("f2"):
            m4 = L.msg(1, 3, 0.7, "credit ₹20", T.PROGRESS)
            show(self, m4)
            m5 = L.msg(3, 1, 0.05, "credited", T.SUCCESS)
            show(self, m5)
            self.until(0.6)
            m6 = L.msg(1, 0, -0.6, "success", T.SUCCESS)
            show(self, m6)
            shop = tag("+ shop notified", T.SUCCESS, 20).move_to([XS[3] - 0.4, -1.2, 0])
            self.play(FadeIn(shop), run_time=0.4)
        self.clear()


class Safety(Reel):
    def construct(self):
        h = heading("Making it safe")
        txn = tag("txn id: UPI7f3a91", T.PROGRESS, 28).move_to(UP * 3.8)
        r1 = tag("retry with same id → no double debit", T.SUCCESS, 22).move_to(UP * 2.9)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(txn), run_time=0.7)
            self.until(0.4)
            self.play(FadeIn(r1), run_time=0.5)
        states = VGroup(tag("debited", T.SUCCESS, 24), tag("credit failed", T.FAILURE, 24),
                        tag("PENDING", T.PROGRESS, 24)).arrange(RIGHT, buff=0.2).move_to(UP * 1.8)
        recon = Step("Reconciliation", width=3.0, height=0.75, size=26, color=T.PROGRESS).move_to(UP * 0.7)
        outs = VGroup(tag("complete it", T.SUCCESS, 22), tag("or refund you", T.NORMAL, 22)).arrange(RIGHT, buff=0.3)
        outs.move_to(DOWN * 0.2)
        with self.voiceover("p1"):
            self.play(LaggedStart(*[FadeIn(s) for s in states[:2]], lag_ratio=0.4), run_time=0.8)
            self.play(FadeIn(states[2]), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(recon), run_time=0.5)
            self.play(FadeIn(outs, shift=UP * 0.2), run_time=0.5)
        dcs = VGroup(*[Database(None).scale(0.45) for _ in range(3)]).arrange(RIGHT, buff=0.5).move_to(DOWN * 1.6)
        with self.voiceover("s2"):
            scale = tag("10 billion payments / month", T.PROGRESS, 22).next_to(dcs, UP, buff=0.12)
            self.play(FadeIn(scale), FadeIn(dcs, lag_ratio=0.2), run_time=0.8)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Apps ↔ central switch", T.PROGRESS), ("Banks debit + credit", T.SUCCESS),
                          ("Unique ids: safe retries", T.NORMAL), ("Reconciliation", T.MUTED)],
                   "IRCTC Tatkal booking", 31)
