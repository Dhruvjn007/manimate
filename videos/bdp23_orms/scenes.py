"""Backend Dev Playlist #23: ORMs, what they hide from you (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Step, CodeBlock, Request, label, heading
from common.reel import Reel, Meter, crowd, big_text, tag, mono_tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        line = mono_tag("len(user.orders)", T.NORMAL, 34).move_to(UP * 3.9)
        cheap = label("looks cheap", size=26, color=T.SUCCESS).next_to(line, DOWN, buff=0.2)
        with self.voiceover("h1"):
            self.play(FadeIn(line, shift=DOWN * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(cheap), run_time=0.4)
        db = Database("DB").scale(0.7).move_to(UP * 1.9 + LEFT * 2.4)
        app = Step("app memory", width=2.4, height=0.9, size=24).move_to(UP * 1.9 + RIGHT * 2.0)
        rows = crowd(60, 10, T.FAILURE, r=0.05, buff=0.1).move_to(db.body)
        mem = Meter("memory", width=3.2).move_to(DOWN * 0.35 + RIGHT * 0.4)
        n = tag("10,000 objects", T.FAILURE, 26).move_to(DOWN * 1.15)
        with self.voiceover("h2"):
            self.play(FadeOut(cheap), FadeIn(db), FadeIn(app), FadeIn(mem), run_time=0.5)
            self.play(FadeIn(rows), run_time=0.3)
            self.play(rows.animate.next_to(app, DOWN, buff=0.15).scale(0.9), mem.set(0.9), run_time=1.6)
            self.until(0.7)
            self.play(FadeIn(n, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Map(Reel):
    def construct(self):
        h = heading("What an ORM does")
        cls = mono_tag("class Order", T.NORMAL, 26).move_to(UP * 3.6)
        orm = Step("ORM", width=2.0, height=0.8, size=28, color=T.PROGRESS).move_to(UP * 2.4)
        sql = mono_tag("SELECT ... FROM orders", T.MUTED, 24).move_to(UP * 1.2)
        db = Database("orders table").scale(0.6).move_to(DOWN * 0.1)
        db.label_side(RIGHT)
        chain = VGroup(cls, orm, sql, db)
        arrows = VGroup(*[Arrow(a.get_bottom(), getattr(b, "body", b).get_top(), buff=0.08, color=T.MUTED,
                                stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.35)
                          for a, b in zip(chain[:-1], chain[1:])])
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(cls), run_time=0.5)
            self.until(0.4)
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(c)) for a, c in zip(arrows, chain[1:])],
                                  lag_ratio=0.4), run_time=1.6)
        names = VGroup(*[tag(t, T.NORMAL, 22) for t in ("Prisma", "SQLAlchemy", "Django", "Hibernate")])
        names.arrange(RIGHT, buff=0.15).move_to(DOWN * 1.4)
        with self.voiceover("m2"):
            self.play(Indicate(sql, color=T.PROGRESS), run_time=0.7)
            self.until(0.55)
            self.play(LaggedStart(*[FadeIn(n, shift=UP * 0.2) for n in names], lag_ratio=0.2), run_time=1.0)
        self.clear()


class Same(Reel):
    def construct(self):
        h = heading("ORM vs the SQL it sends")
        pr = CodeBlock("await prisma.order.findMany({\n  where: { userId: 42, status: \"paid\" },\n  take: 20,\n})",
                       language="typescript", filename="Prisma", size=24).move_to(UP * 3.1)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(pr), run_time=0.7)
        sq = CodeBlock("SELECT * FROM \"Order\"\nWHERE \"userId\" = 42\n  AND status = 'paid'\nLIMIT 20;", language="sql",
                       filename="generated SQL", size=24).move_to(UP * 0.2)
        ok = tag("simple queries: great", T.SUCCESS, 26).move_to(DOWN * 1.55)
        with self.voiceover("s2"):
            self.play(FadeIn(sq, shift=UP * 0.2), run_time=0.7)
            self.until(0.6)
            self.play(FadeIn(ok), run_time=0.5)
        self.clear()


class Hidden(Reel):
    def construct(self):
        h = heading("What stays hidden")
        items = [("SELECT * : every column", T.FAILURE), ("lazy loads: N+1", T.FAILURE),
                 ("work done in app memory", T.PROGRESS), ("implicit transactions", T.PROGRESS)]
        tags = VGroup(*[tag(t, c, 28) for t, c in items]).arrange(DOWN, buff=0.45).move_to(UP * 2.1)
        with self.voiceover("x1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(tags[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(tags[1], shift=UP * 0.2), run_time=0.5)
        with self.voiceover("x2"):
            self.play(FadeIn(tags[2], shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(tags[3], shift=UP * 0.2), run_time=0.5)
        self.clear()


class Fix(Reel):
    def construct(self):
        h = heading("Push work to the database")
        bad = CodeBlock("len(user.orders)  # 10k rows", language="python", size=26).move_to(UP * 3.8)
        good = CodeBlock("(db.query(Order)\n   .filter_by(user_id=42)\n   .count())", language="python", size=26).move_to(UP * 2.35)
        sql = mono_tag("SELECT count(*) ... -> 1 number", T.SUCCESS, 24).move_to(UP * 1.05)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(bad), run_time=0.5)
            self.play(Create(bad.mark(0, color=T.FAILURE)), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(good, shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(sql, shift=UP * 0.2), run_time=0.5)
        echo = CodeBlock("engine = create_engine(URL, echo=True)", language="python", filename="dev settings",
                         size=24).move_to(DOWN * 0.25)
        read = tag("read what your ORM sends", T.PROGRESS, 26).move_to(DOWN * 1.45)
        with self.voiceover("f2"):
            self.play(FadeIn(echo, shift=UP * 0.2), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(read, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Use both")
        ot = tag("ORM", T.NORMAL, 32).move_to(UP * 3.7 + LEFT * 1.8)
        rt = tag("raw SQL", T.PROGRESS, 32).move_to(UP * 3.7 + RIGHT * 1.8)
        o = label("everyday CRUD", size=26).next_to(ot, DOWN, buff=0.4)
        r = VGroup(*[label(t, size=26) for t in ("reports", "bulk updates", "tricky queries")]).arrange(DOWN, buff=0.3)
        r.next_to(rt, DOWN, buff=0.4)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(ot), FadeIn(o), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(rt), LaggedStart(*[FadeIn(x) for x in r], lag_ratio=0.3), run_time=1.2)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("ORMs write SQL for you", T.NORMAL), ("...and hide its cost", T.FAILURE),
                          ("Read the SQL, push work down", T.SUCCESS)], "Connection pooling", 24)
