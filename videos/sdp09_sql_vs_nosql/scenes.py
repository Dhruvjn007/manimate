"""System Design Playlist #09: SQL vs NoSQL (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Server, ToolCard, label, heading, text_panel
from common.reel import Reel, Table, varrow, big_text, tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        db = Database("Your data").scale(1.3).move_to(UP * 3.2)
        db.label_side(RIGHT)
        sql = tag("SQL", T.NORMAL, 40).move_to(UP * 0.9 + LEFT * 1.6)
        nosql = tag("NoSQL", T.SUCCESS, 40).move_to(UP * 0.9 + RIGHT * 1.6)
        vs = label("vs", size=32, color=T.MUTED).move_to(UP * 0.9)
        warn = big_text("Pick wrong: pain for years", T.FAILURE, 32).move_to(DOWN * 1.0)
        with self.voiceover("h1"):
            self.play(FadeIn(db), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(sql, shift=RIGHT * 0.3), FadeIn(vs), FadeIn(nosql, shift=LEFT * 0.3), run_time=0.8)
            self.until(0.65)
            self.play(FadeIn(warn, shift=UP * 0.2), run_time=0.6)
        self.clear()


class SQL(Reel):
    def construct(self):
        h = heading("SQL: tables")
        users = Table(["id", "name", "city"], [[1, "Asha", "Pune"], [2, "Ravi", "Delhi"], [3, "Meera", "Jaipur"]],
                      col_w=[0.8, 1.6, 1.6], size=24).scale(1.2).move_to(UP * 3.05)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.5)
            self.play(FadeIn(users.rows[0]), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in users.rows[1:]], lag_ratio=0.3), run_time=1.0)
            self.until(0.7)  # "every row has the same columns"
            self.play(*[Indicate(users.cells[r][2], color=T.NORMAL) for r in range(1, 4)], run_time=0.8)

        orders = Table(["order", "user_id", "item"], [[101, 2, "Dosa"], [102, 1, "Pizza"], [103, 2, "Thali"]],
                       col_w=[1.2, 1.3, 1.5], size=24).scale(1.2).move_to(UP * 0.4)
        with self.voiceover("s2"):
            self.play(FadeIn(orders), run_time=0.6)
            self.until(0.5)  # "connected by the user's ID"
            link = CurvedArrow(orders.cells[1][1].get_left() + LEFT * 0.05, users.cells[2][0].get_left() + LEFT * 0.05,
                               angle=-PI / 2, color=T.PROGRESS, stroke_width=3)
            self.play(orders.cells[1][1].box.animate.set_fill(T.PROGRESS, opacity=0.4),
                      orders.cells[3][1].box.animate.set_fill(T.PROGRESS, opacity=0.4),
                      users.highlight(2, T.PROGRESS), Create(link), run_time=0.9)

        acct = VGroup(tag("A: 500 → 300", T.NORMAL, 26), tag("B: 200 → 400", T.NORMAL, 26)).arrange(RIGHT, buff=0.3)
        acct.move_to(DOWN * 1.3)
        with self.voiceover("s3"):
            self.play(FadeIn(acct), run_time=0.5)
            self.until(0.35)  # "either fully happens"
            self.play(*[a.animate.set_color(T.SUCCESS) for a in acct], run_time=0.5)
            self.until(0.7)
            allor = label("all or nothing", size=26, color=T.SUCCESS).next_to(acct, DOWN, buff=0.12)
            self.play(FadeIn(allor), run_time=0.4)
        self.clear()


class NoSQL(Reel):
    def construct(self):
        h = heading("NoSQL: flexible documents")
        d1 = text_panel([("{ name: \"Asha\",", T.FG), ("  city: \"Pune\" }", T.FG)], mono=True, size=22, width=4.4)
        d2 = text_panel([("{ name: \"Ravi\",", T.FG), ("  phones: [2],", T.SUCCESS), ("  pet: \"Bruno\" }", T.SUCCESS)],
                        mono=True, size=22, width=4.4)
        docs = VGroup(d1, d2).arrange(DOWN, buff=0.3).move_to(UP * 2.6)
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(d1, shift=UP * 0.2), run_time=0.6)
            self.until(0.6)  # "whatever fields it needs"
            self.play(FadeIn(d2, shift=UP * 0.2), run_time=0.6)

        nodes = VGroup(*[Database(None).scale(0.5) for _ in range(4)]).arrange(RIGHT, buff=0.45).move_to(UP * 0.3)
        with self.voiceover("n2"):
            self.play(docs.animate.scale(0.75).move_to(UP * 3.3), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(n, shift=UP * 0.2) for n in nodes], lag_ratio=0.2), run_time=1.0)
            spread = label("spread across machines", size=24, color=T.SUCCESS).next_to(nodes, DOWN, buff=0.2)
            self.play(FadeIn(spread), run_time=0.4)

        kinds = VGroup(*[tag(t, c, 24) for t, c in (("Document: MongoDB", T.SUCCESS), ("Key-value: Redis", T.NORMAL),
                                                   ("Wide-column: Cassandra", T.PROGRESS), ("Graph: Neo4j", T.MUTED))])
        kinds.arrange(DOWN, buff=0.18).move_to(UP * 1.6)
        with self.voiceover("n3"):
            self.play(FadeOut(VGroup(docs, nodes, spread)), run_time=0.4)
            for i, frac in enumerate((0.12, 0.3, 0.55, 0.82)):
                self.until(frac)
                self.play(FadeIn(kinds[i], shift=UP * 0.15), run_time=0.4)
        self.clear()


class Pick(Reel):
    def construct(self):
        sql = ToolCard("Pick SQL", pros=["Clear relationships", "Correctness matters"],
                       cons=[], width=6.4, size=26)
        sql_ex = tag("Payments · bookings · inventory", T.NORMAL, 24)
        nosql = ToolCard("Pick NoSQL", pros=["Shape keeps changing", "Massive scale"], cons=[], width=6.4, size=26)
        nosql_ex = tag("Chats · feeds · sensor data", T.SUCCESS, 24)
        col = VGroup(sql, sql_ex, nosql, nosql_ex).arrange(DOWN, buff=0.22).move_to(UP * 2.1)
        with self.voiceover("p1"):
            self.play(FadeIn(sql.header), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(r) for r in sql.pro_rows], lag_ratio=0.3), run_time=0.8)
            self.until(0.65)
            self.play(FadeIn(sql_ex, shift=UP * 0.15), run_time=0.5)
        with self.voiceover("p2"):
            self.play(FadeIn(nosql.header), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(r) for r in nosql.pro_rows], lag_ratio=0.3), run_time=0.8)
            self.until(0.6)
            self.play(FadeIn(nosql_ex, shift=UP * 0.15), run_time=0.5)
        both = tag("Real apps: use both", T.PROGRESS, 30).move_to(DOWN * 1.45)
        with self.voiceover("p3"):
            self.play(FadeIn(both, scale=0.9), run_time=0.6)
            self.play(Indicate(both, color=T.PROGRESS), run_time=0.8)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("SQL: tables + guarantees", T.NORMAL), ("NoSQL: flexible + scales out", T.SUCCESS)],
                   "Database indexing", 10)
