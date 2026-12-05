"""Backend Dev Playlist #24: Connection pooling (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Step, CodeBlock, Request, Queue, label, heading
from common.reel import Reel, Lifelines, Meter, crowd, big_text, tag

T.apply(vertical=True)


def conns(n=10, cols=5):
    g = VGroup(*[RoundedRectangle(width=0.55, height=0.55, corner_radius=0.1, stroke_color=T.SUCCESS, stroke_width=2,
                                  fill_color=T.SUCCESS, fill_opacity=0.35) for _ in range(n)])
    return g.arrange_in_grid(rows=(n + cols - 1) // cols, cols=cols, buff=0.18)


def paint(sq, color):
    return sq.animate.set_stroke(color).set_fill(color, opacity=0.35)


class Hook(Reel):
    def construct(self):
        reqs = crowd(40, 10, T.NORMAL, r=0.08, buff=0.18).move_to(UP * 3.8)
        db = Database("DB").move_to(UP * 1.6)
        cnt = tag("connections: 100 / 100", T.PROGRESS, 26).move_to(UP * 0.0)
        with self.voiceover("h1"):
            self.play(FadeIn(db), run_time=0.4)
            self.until(0.2)
            self.play(LaggedStart(*[FadeIn(r) for r in reqs], lag_ratio=0.02), run_time=1.0)
            self.play(LaggedStart(*[r.animate.move_to(db.body.get_top()).set_opacity(0) for r in reqs[:30]],
                                  lag_ratio=0.03), run_time=1.6)
        err = tag("too many connections", T.FAILURE, 28).move_to(DOWN * 0.9)
        with self.voiceover("h2"):
            self.play(FadeIn(cnt), run_time=0.4)
            self.until(0.3)
            self.play(reqs[30:].animate.set_color(T.FAILURE), FadeIn(err, shift=UP * 0.2), run_time=0.6)
            self.until(0.7)
            self.play(Indicate(db.body, color=T.SUCCESS), run_time=0.7)
        self.clear()


class Cost(Reel):
    def construct(self):
        h = heading("Connections are expensive")
        ll = Lifelines(["App", "DB"], top=4.0, bottom=1.0)
        ms = [ll.msg(0, 1, y, t, c, size=20) for y, t, c in ((3.35, "TCP handshake", T.MUTED), (2.85, "TLS", T.MUTED),
                                                               (2.35, "login", T.MUTED), (1.6, "query", T.SUCCESS))]
        ms_t = tag("~30 ms before any work", T.PROGRESS, 24).move_to(UP * 0.4)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(ll), run_time=0.5)
            for m in ms:
                self.play(GrowArrow(m.arrow), FadeIn(m[1]), run_time=0.45)
            self.play(FadeIn(ms_t), run_time=0.4)
        procs = VGroup(*[Step("proc", width=0.9, height=0.45, size=18) for _ in range(6)]).arrange(RIGHT, buff=0.12)
        procs.move_to(DOWN * 0.5)
        mem = Meter("DB memory", width=3.0).move_to(DOWN * 1.3 + RIGHT * 0.5)
        with self.voiceover("c2"):
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.1) for p in procs], lag_ratio=0.2), FadeIn(mem), run_time=1.2)
            self.play(mem.set(0.7), run_time=0.8)
        self.clear()


class Pool(Reel):
    def construct(self):
        h = heading("A pool: like a taxi stand")
        box = RoundedRectangle(width=4.2, height=2.0, corner_radius=0.2, stroke_color=T.MUTED, stroke_width=2,
                               fill_color=T.PANEL, fill_opacity=0.5).move_to(UP * 2.6)
        bl = label("pool: 10 open connections", size=22, color=T.MUTED).next_to(box, UP, buff=0.1)
        sq = conns().move_to(box)
        db = Database("DB").scale(0.6).move_to(UP * 0.4 + RIGHT * 2.4)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(box), FadeIn(bl), run_time=0.5)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(s, scale=0.6) for s in sq], lag_ratio=0.08), FadeIn(db), run_time=1.2)
        r = Request(T.PROGRESS).move_to(UP * 4.3 + LEFT * 2.4)
        with self.voiceover("p2"):
            self.play(FadeIn(r), run_time=0.3)
            self.play(r.animate.move_to(sq[0]), paint(sq[0], T.PROGRESS), run_time=0.6)
            self.until(0.45)
            self.play(Indicate(db.body), run_time=0.5)
            self.play(paint(sq[0], T.SUCCESS), FadeOut(r), run_time=0.5)
            r2 = Request(T.NORMAL).move_to(UP * 4.3 + LEFT * 2.4)
            self.play(FadeIn(r2), run_time=0.2)
            self.play(r2.animate.move_to(sq[0]), paint(sq[0], T.PROGRESS), run_time=0.5)
            self.play(FadeOut(r2), paint(sq[0], T.SUCCESS), run_time=0.4)
        q = Queue(4, "waiting").move_to(UP * 0.4 + LEFT * 1.4)
        with self.voiceover("p3"):
            self.play(*[paint(s, T.PROGRESS) for s in sq], run_time=0.6)
            self.play(FadeIn(q), run_time=0.3)
            self.play(q.push(T.NORMAL), run_time=0.3)
            self.play(q.push(T.NORMAL), run_time=0.3)
            self.play(q.push(T.NORMAL), run_time=0.3)
        self.clear()


class PoolCode(Reel):
    def construct(self):
        h = heading("In Node.js")
        code = CodeBlock('const pool = new Pool({\n  max: 10,\n});\nconst res = await pool.query(sql);',
                         language="javascript", filename="db.js", size=26).move_to(UP * 2.9)
        auto = tag("borrow + return, automatically", T.SUCCESS, 26).move_to(UP * 0.6)
        with self.voiceover("k1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.play(Create(code.mark(0, 2, color=T.SUCCESS)), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(auto, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Sizing(Reel):
    def construct(self):
        h = heading("Sizing pools")
        apps = VGroup(*[tag("10", T.NORMAL, 20) for _ in range(20)]).arrange_in_grid(rows=2, cols=10, buff=0.12)
        apps.move_to(UP * 3.7)
        al = label("20 app servers x pool of 10", size=22, color=T.MUTED).next_to(apps, DOWN, buff=0.15)
        db = Database("max 100").scale(0.7).move_to(UP * 0.6)
        db.label_side(RIGHT)
        over = tag("200 > 100", T.FAILURE, 30).move_to(UP * 0.6 + LEFT * 2.2)
        with self.voiceover("s1"):
            self.play(Write(h), LaggedStart(*[FadeIn(a) for a in apps], lag_ratio=0.03), run_time=0.9)
            self.play(FadeIn(al), run_time=0.3)
            self.until(0.5)
            self.play(FadeIn(db), run_time=0.4)
            self.until(0.75)
            self.play(FadeIn(over, scale=0.8), run_time=0.5)
        pgb = Step("PgBouncer", width=2.6, height=0.8, size=26, color=T.SUCCESS).move_to(UP * 1.9)
        ins = VGroup(*[Line(a.get_bottom(), pgb.get_top(), color=T.MUTED, stroke_width=1) for a in apps[10:]])
        outs = VGroup(*[Line(pgb.get_bottom() + RIGHT * dx, db.body.get_top() + RIGHT * dx, color=T.SUCCESS,
                             stroke_width=3) for dx in (-0.2, 0, 0.2)])
        few = tag("few real DB connections", T.SUCCESS, 26).move_to(DOWN * 0.9)
        with self.voiceover("s2"):
            self.play(FadeOut(over), FadeOut(al), db.animate.shift(DOWN * 0.3), run_time=0.4)
            outs.shift(DOWN * 0.3)
            self.play(FadeIn(pgb), Create(ins), run_time=0.8)
            self.play(Create(outs), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(few, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("The leak")
        sq = conns().move_to(UP * 3.0)
        code = CodeBlock("const c = await pool.connect();\nawait c.query(sql); // throws\nc.release();       // skipped",
                         language="javascript", size=26).move_to(UP * 1.0)
        tout = tag("pool empty: requests time out", T.FAILURE, 26).move_to(DOWN * 0.8)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(sq), FadeIn(code), run_time=0.6)
            self.play(Create(code.mark(2, color=T.FAILURE)), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[paint(s, T.FAILURE) for s in sq], lag_ratio=0.25), run_time=2.5)
            self.play(FadeIn(tout, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Serverless?")
        fns = VGroup(*[Step("fn", width=0.8, height=0.5, size=20) for _ in range(12)]).arrange_in_grid(rows=2, cols=6,
                                                                                                       buff=0.2)
        fns.move_to(UP * 3.6)
        proxy = Step("proxy", width=2.2, height=0.75, size=24, color=T.SUCCESS).move_to(UP * 1.9)
        db = Database("DB").scale(0.6).move_to(UP * 0.4)
        lines = VGroup(*[Line(f.get_bottom(), proxy.get_top(), color=T.MUTED, stroke_width=1) for f in fns[6:]])
        a = Arrow(proxy.get_bottom(), db.body.get_top(), buff=0.1, color=T.SUCCESS, stroke_width=T.STROKE)
        with self.voiceover("w1"):
            self.play(Write(h), LaggedStart(*[FadeIn(f) for f in fns], lag_ratio=0.05), run_time=0.9)
            self.until(0.45)
            self.play(FadeIn(proxy), Create(lines), FadeIn(db), GrowArrow(a), run_time=0.8)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Connections are expensive", T.FAILURE), ("Pools reuse them", T.SUCCESS),
                          ("Size against the DB limit", T.PROGRESS), ("Always give them back", T.NORMAL)],
                   "Database migrations", 25)
