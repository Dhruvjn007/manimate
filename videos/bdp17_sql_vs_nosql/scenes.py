"""Backend Dev Playlist #17: SQL vs NoSQL (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Database, Step, CodeBlock, label, heading
from common.reel import Reel, Table, big_text, tag, mono_tag

T.apply(vertical=True)


def doc_pile(name, color):
    pages = VGroup(*[RoundedRectangle(width=1.2, height=1.5, corner_radius=0.1, stroke_color=color, stroke_width=2,
                                      fill_color=T.PANEL, fill_opacity=1).shift(RIGHT * 0.12 * i + UP * 0.12 * i)
                     for i in range(3)])
    return VGroup(pages, label(name, size=24, color=color).next_to(pages, DOWN, buff=0.15))


class Hook(Reel):
    def construct(self):
        db = Database("NoSQL").move_to(UP * 3.2)
        sc = tag("it scales!", T.SUCCESS, 28).next_to(db, RIGHT, buff=0.4)
        with self.voiceover("h1"):
            self.play(FadeIn(db), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(sc, shift=LEFT * 0.2), run_time=0.5)
        o = doc_pile("orders", T.NORMAL).move_to(UP * 0.9 + LEFT * 2.0)
        p = doc_pile("payments", T.PROGRESS).move_to(UP * 0.9 + RIGHT * 2.0)
        app = Step("app-code join", width=2.6, height=0.8, size=24, color=T.FAILURE).move_to(DOWN * 0.9)
        a1 = Arrow(o.get_bottom(), app.get_left(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE)
        a2 = Arrow(p.get_bottom(), app.get_right(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE)
        bad = tag("slow + buggy", T.FAILURE, 26).move_to(DOWN * 1.75)
        with self.voiceover("h2"):
            self.play(FadeOut(sc), db.animate.scale(0.7).shift(UP * 0.4), FadeIn(o), FadeIn(p), run_time=0.7)
            self.until(0.45)
            self.play(FadeIn(app), GrowArrow(a1), GrowArrow(a2), run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(bad, shift=UP * 0.2), Wiggle(app), run_time=0.8)
        self.clear()


class SQL(Reel):
    def construct(self):
        h = heading("SQL: tables + relations")
        users = Table(["id", "name"], [("1", "Asha"), ("2", "Ravi")], col_w=[1.0, 1.8], row_h=0.5, size=22)
        orders = Table(["id", "user_id", "total"], [("71", "1", "420"), ("72", "2", "260")], col_w=[1.0, 1.6, 1.4],
                       row_h=0.5, size=22)
        users.move_to(UP * 3.45 + LEFT * 1.6)
        orders.move_to(UP * 1.65 + RIGHT * 0.9)
        ul = label("users", size=22, color=T.MUTED).next_to(users, LEFT, buff=0.2)
        ol = label("orders", size=22, color=T.MUTED).next_to(orders, LEFT, buff=0.2)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(users), FadeIn(ul), run_time=0.6)
            self.play(FadeIn(orders), FadeIn(ol), run_time=0.6)
        fk = CurvedArrow(orders.cells[1][1].get_top(), users.cells[2][0].get_right(), angle=PI / 3, color=T.PROGRESS,
                         stroke_width=T.STROKE)
        q = CodeBlock("SELECT u.name, o.total\nFROM orders o\nJOIN users u ON u.id = o.user_id;", language="sql",
                      size=24).move_to(DOWN * 0.5)
        with self.voiceover("s2"):
            self.play(orders.highlight(1, T.PROGRESS), users.highlight(1, T.PROGRESS), run_time=0.5)
            self.play(Create(fk), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(q, shift=UP * 0.2), run_time=0.6)
        acid = tag("transactions keep it consistent", T.SUCCESS, 26).move_to(DOWN * 1.75)
        with self.voiceover("s3"):
            self.play(FadeIn(acid, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Kinds(Reel):
    def construct(self):
        h = heading("NoSQL is 4 families")
        rows = [("Document", "MongoDB", T.NORMAL), ("Key-value", "Redis", T.SUCCESS),
                ("Wide-column", "Cassandra", T.PROGRESS), ("Graph", "Neo4j", "#B07CFF")]
        built = VGroup()
        for (k, ex, c), y in zip(rows, (3.4, 2.3, 1.2, 0.1)):
            t = tag(k, c, 28).move_to([-1.4, y, 0])
            e = label(ex, size=28, color=T.MUTED).move_to([1.9, y, 0])
            built.add(VGroup(t, e))
        with self.voiceover("k1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(built[0], shift=RIGHT * 0.2), run_time=0.5)
        with self.voiceover("k2"):
            for b, f in zip(built[1:], (0.0, 0.35, 0.75)):
                self.until(f)
                self.play(FadeIn(b, shift=RIGHT * 0.2), run_time=0.5)
        self.clear()


class Document(Reel):
    def construct(self):
        h = heading("A document")
        doc = CodeBlock('{\n  "name": "Meghana\'s",\n  "rating": 4.5,\n  "menu": [\n    {"dish": "Biryani", "rs": 320},\n'
                        '    {"dish": "Kebab", "rs": 260}\n  ]\n}', language="json", filename="restaurants/42",
                        size=26).move_to(UP * 2.6)
        with self.voiceover("d1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(doc, shift=DOWN * 0.2), run_time=0.7)
            self.play(Create(doc.mark(3, 6)), run_time=0.5)
        page = Client("restaurant page").scale(0.8).move_to(DOWN * 0.3 + LEFT * 1.8)
        one = tag("1 read, no joins", T.SUCCESS, 28).move_to(DOWN * 0.4 + RIGHT * 1.5)
        a = Arrow(doc.get_bottom() + LEFT * 1.8, page.body.get_top(), buff=0.1, color=T.SUCCESS, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.25)
        with self.voiceover("d2"):
            self.play(FadeIn(page), GrowArrow(a), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(one, shift=LEFT * 0.2), run_time=0.5)
        self.clear()


class Tradeoffs(Reel):
    def construct(self):
        h = heading("The trade-off")
        st = tag("SQL", T.NORMAL, 32).move_to(UP * 3.8 + LEFT * 1.8)
        nt = tag("NoSQL", T.SUCCESS, 32).move_to(UP * 3.8 + RIGHT * 1.8)
        s = VGroup(*[label(t, size=24) for t in ("joins, any query", "strong consistency", "schema keeps it clean")])
        s.arrange(DOWN, buff=0.35).next_to(st, DOWN, buff=0.45)
        n = VGroup(*[label(t, size=24) for t in ("scales out easily", "flexible shapes", "design for access")])
        n.arrange(DOWN, buff=0.35).next_to(nt, DOWN, buff=0.45)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(st), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(x) for x in s], lag_ratio=0.4), run_time=1.6)
        with self.voiceover("t2"):
            self.play(FadeIn(nt), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(x) for x in n], lag_ratio=0.4), run_time=1.6)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Schemaless drift")
        docs = VGroup(mono_tag('{"phone": "98290..."}', T.NORMAL, 24), mono_tag('{"phone_number": "98290..."}', T.PROGRESS, 24),
                      mono_tag('{"mobile": "98290..."}', T.FAILURE, 24)).arrange(DOWN, buff=0.4).move_to(UP * 2.6)
        every = tag("every read handles all 3", T.FAILURE, 28).move_to(UP * 0.4)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            for d, f in zip(docs, (0.15, 0.28, 0.42)):
                self.until(f)
                self.play(FadeIn(d, shift=UP * 0.2), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(every, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("A sane default")
        pg = Database("Postgres").move_to(UP * 3.1)
        d = tag("start here", T.SUCCESS, 26).next_to(pg, RIGHT, buff=0.4)
        extra = VGroup(tag("Redis: sessions, cache", T.SUCCESS, 24), tag("Mongo: flexible catalog", T.NORMAL, 24),
                       tag("Cassandra: event firehose", T.PROGRESS, 24)).arrange(DOWN, buff=0.25).move_to(UP * 0.4)
        both = tag("most apps use both", T.PROGRESS, 28).move_to(DOWN * 1.4)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(pg), run_time=0.5)
            self.play(FadeIn(d), run_time=0.4)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(e, shift=UP * 0.2) for e in extra], lag_ratio=0.3), run_time=1.2)
            self.until(0.8)
            self.play(FadeIn(both, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("SQL: relations + consistency", T.NORMAL), ("NoSQL: shapes + scale", T.SUCCESS),
                          ("Default: Postgres", T.PROGRESS)], "How indexes work (B-trees)", 18)
