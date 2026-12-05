"""Backend Dev Playlist #11: Idempotency and retries (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, CodeBlock, send, label, heading
from common.reel import Reel, Lifelines, Table, big_text, tag, mono_tag

T.apply(vertical=True)


def pair(y=3.3):
    app = Client("App").move_to([-2.4, y, 0])
    srv = Server("Payments").scale(0.75).move_to([2.4, y, 0])
    srv.shift(UP * (app.body.get_center()[1] - srv.body.get_center()[1]))
    c = app.body.get_center()[1]
    req = Arrow([app.body.get_right()[0], c + 0.2, 0], [srv.body.get_left()[0], c + 0.2, 0], buff=0.15,
                color=T.MUTED, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.12)
    res = Arrow([srv.body.get_left()[0], c - 0.2, 0], [app.body.get_right()[0], c - 0.2, 0], buff=0.15,
                color=T.MUTED, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.12)
    return app, srv, req, res


class Hook(Reel):
    def construct(self):
        app, srv, req, res = pair()
        pay = tag("Pay Rs 499", T.NORMAL, 28).next_to(app, DOWN, buff=0.3)
        charged = tag("charged: Rs 499", T.PROGRESS, 28).next_to(srv, DOWN, buff=0.3)
        with self.voiceover("h1"):
            self.play(FadeIn(app), FadeIn(srv), GrowArrow(req), GrowArrow(res), run_time=0.6)
            self.play(FadeIn(pay), run_time=0.4)
            self.until(0.3)
            self.play(send(req, T.NORMAL, 0.9), run_time=0.9)
            self.until(0.7)
            self.play(FadeIn(charged, scale=0.9), run_time=0.5)
        tout = tag("timeout", T.FAILURE, 26).next_to(pay, DOWN, buff=0.2)
        twice = tag("charged: Rs 998", T.FAILURE, 28).move_to(charged)
        big = big_text("Charged twice", T.FAILURE, 40).move_to(DOWN * 1.0)
        with self.voiceover("h2"):
            self.play(send(res, T.SUCCESS, 1.0, lost_at=0.5), run_time=1.0)
            self.until(0.3)
            self.play(FadeIn(tout), run_time=0.4)
            self.until(0.5)
            self.play(Indicate(pay), send(req, T.NORMAL, 0.8), run_time=0.8)
            self.until(0.8)
            self.play(ReplacementTransform(charged, twice), Write(big), run_time=0.7)
        self.clear()


class Idea(Reel):
    def construct(self):
        h = heading("Idempotent")
        panel = RoundedRectangle(width=1.4, height=2.2, corner_radius=0.15, stroke_color=T.MUTED, stroke_width=T.STROKE,
                                 fill_color=T.PANEL, fill_opacity=1).move_to(UP * 2.6 + LEFT * 1.6)
        btn = Circle(radius=0.32, stroke_color=T.PROGRESS, stroke_width=T.STROKE, fill_color=T.PROGRESS,
                     fill_opacity=0.2).move_to(panel)
        presses = tag("pressed x5", T.PROGRESS, 26).move_to(UP * 3.1 + RIGHT * 1.6)
        one = tag("1 lift comes", T.SUCCESS, 26).move_to(UP * 2.1 + RIGHT * 1.6)
        with self.voiceover("i1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(panel), FadeIn(btn), run_time=0.4)
            for _ in range(5):
                self.play(btn.animate.set_fill(opacity=0.8), run_time=0.12)
                self.play(btn.animate.set_fill(opacity=0.2), run_time=0.12)
            self.play(FadeIn(presses), run_time=0.3)
            self.play(FadeIn(one, shift=UP * 0.2), run_time=0.4)
        t = Table(["Method", "Safe to retry?"], [("GET", "yes"), ("PUT", "yes"), ("DELETE", "yes"), ("POST", "no")],
                  col_w=[2.4, 3.2], row_h=0.62, size=24).move_to(DOWN * 0.3)
        with self.voiceover("i2"):
            self.play(FadeIn(t.rows[0]), run_time=0.4)
            self.until(0.45)
            self.play(LaggedStart(*[FadeIn(r) for r in t.rows[1:4]], lag_ratio=0.3), run_time=1.0)
            self.until(0.75)
            self.play(FadeIn(t.rows[4]), run_time=0.4)
            self.play(t.highlight(4, T.FAILURE), run_time=0.5)
        self.clear()


class Key(Reel):
    def construct(self):
        h = heading("The idempotency key")
        app, srv, req, res = pair(3.0)
        k = mono_tag("Idempotency-Key: 7f3a-91c2", T.PROGRESS, 24).move_to(UP * 1.6)
        with self.voiceover("k1"):
            self.play(Write(h), FadeIn(app), FadeIn(srv), GrowArrow(req), GrowArrow(res), run_time=0.7)
            self.until(0.5)
            self.play(FadeIn(k, shift=UP * 0.2), run_time=0.5)
            self.play(send(req, T.PROGRESS, 0.9), run_time=0.9)
        t = Table(["key", "saved result"], [("7f3a-91c2", "charged Rs 499")], col_w=[2.6, 3.4], row_h=0.62,
                  size=24).move_to(UP * 0.1)
        once = tag("retry: no second charge", T.SUCCESS, 26).move_to(DOWN * 1.3)
        with self.voiceover("k2"):
            self.play(FadeIn(t), run_time=0.6)
            self.until(0.35)
            self.play(send(req, T.PROGRESS, 0.8), run_time=0.8)
            self.play(t.highlight(1, T.SUCCESS), run_time=0.5)
            self.play(send(res, T.SUCCESS, 0.8), run_time=0.8)
            self.play(FadeIn(once, shift=UP * 0.2), run_time=0.5)
        self.clear()


class CodeScene(Reel):
    def construct(self):
        h = heading("In code")
        code = CodeBlock('app.post("/pay", async (req, res) => {\n'
                         '  const k = req.get("Idempotency-Key");\n'
                         '  const saved = await db.find(k);\n'
                         '  if (saved) return res.json(saved);\n'
                         '  const r = await charge(req.body);\n'
                         '  await db.save(k, r);\n'
                         '  res.status(201).json(r);\n'
                         '});', language="javascript", filename="payments.js", size=24, max_width=7.5).move_to(UP * 2.0)
        L = code.lines
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code.block[0]), FadeIn(code.tab), FadeIn(L[0]), FadeIn(L[-1]), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(L[1]), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(L[2]), run_time=0.4)
            m = code.mark(1, 2)
            self.play(Create(m), run_time=0.4)
        with self.voiceover("c2"):
            self.play(FadeIn(L[3]), run_time=0.4)
            m2 = code.mark(3, color=T.SUCCESS)
            self.play(ReplacementTransform(m, m2), run_time=0.4)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(l) for l in L[4:7]], lag_ratio=0.4), run_time=1.4)
            m3 = code.mark(4, 6, color=T.PROGRESS)
            self.play(ReplacementTransform(m2, m3), run_time=0.4)
        self.clear()


class Race(Reel):
    def construct(self):
        h = heading("The race")
        ll = Lifelines(["Retry A", "DB", "Retry B"], xs=[-2.6, 0, 2.6], top=4.2, bottom=0.9)
        fa, fb = ll.msg(0, 1, 3.05, "find", T.NORMAL, size=20), ll.msg(2, 1, 3.05, "find", T.NORMAL, size=20)
        na, nb = ll.msg(1, 0, 2.45, "none", T.MUTED, size=20), ll.msg(1, 2, 2.45, "none", T.MUTED, size=20)
        ca = tag("charge!", T.FAILURE, 24).move_to([-2.6, 1.6, 0])
        cb = tag("charge!", T.FAILURE, 24).move_to([2.6, 1.6, 0])
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(ll), run_time=0.6)
            self.until(0.35)
            self.play(GrowArrow(fa.arrow), GrowArrow(fb.arrow), FadeIn(fa[1]), FadeIn(fb[1]), run_time=0.5)
            self.play(GrowArrow(na.arrow), GrowArrow(nb.arrow), FadeIn(na[1]), FadeIn(nb[1]), run_time=0.5)
            self.until(0.8)
            self.play(FadeIn(ca, scale=0.8), FadeIn(cb, scale=0.8), run_time=0.5)
        ia, ib = ll.msg(0, 1, 3.05, "insert key", T.NORMAL, size=20), ll.msg(2, 1, 3.05, "insert key", T.NORMAL, size=20)
        oa, ob = ll.msg(1, 0, 2.45, "ok", T.SUCCESS, size=20), ll.msg(1, 2, 2.45, "duplicate!", T.FAILURE, size=20)
        wa = tag("charge once", T.SUCCESS, 24).move_to([-2.6, 1.6, 0])
        wb = tag("in progress", T.PROGRESS, 24).move_to([2.6, 1.6, 0])
        sql = CodeBlock("CREATE UNIQUE INDEX\n  ON idem_keys (key);", language="sql", filename="migration.sql",
                        size=24).move_to(DOWN * 0.5)
        with self.voiceover("r2"):
            self.play(*[FadeOut(m) for m in (fa, fb, na, nb, ca, cb)], run_time=0.4)
            self.play(FadeIn(sql, shift=UP * 0.2), run_time=0.5)
            self.until(0.3)
            self.play(GrowArrow(ia.arrow), GrowArrow(ib.arrow), FadeIn(ia[1]), FadeIn(ib[1]), run_time=0.5)
            self.play(GrowArrow(oa.arrow), GrowArrow(ob.arrow), FadeIn(oa[1]), FadeIn(ob[1]), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(wa), FadeIn(wb), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Keep in mind")
        items = VGroup(tag("reads: already safe", T.MUTED, 28), tag("expire keys after ~24 h", T.PROGRESS, 28),
                       tag("new payment = new key", T.SUCCESS, 28)).arrange(DOWN, buff=0.5).move_to(UP * 2.0)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            for i, it in enumerate(items):
                self.until(0.05 + 0.3 * i)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Networks fail, clients retry", T.FAILURE), ("Idempotency key per action", T.PROGRESS),
                          ("Insert the key atomically", T.SUCCESS)], "Threads vs event loop", 12)
