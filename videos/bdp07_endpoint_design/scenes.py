"""Backend Dev Playlist #07: Designing good endpoints (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, CodeBlock, send, label, heading, text_panel
from common.reel import Reel, Meter, big_text, tag

T.apply(vertical=True)
MONO = "DejaVu Sans Mono"


def mono_tag(text, color=T.NORMAL, size=26):
    t = Text(text, font=MONO, font_size=size, color=T.FG)
    box = RoundedRectangle(width=t.width + 0.45, height=t.height + 0.3, corner_radius=0.1, stroke_color=color,
                           stroke_width=2, fill_color=color, fill_opacity=0.15)
    g = VGroup(box, t.move_to(box))
    if g.width > T.STAGE_W:
        g.scale_to_fit_width(T.STAGE_W)
    return g


def strike(m):
    return Line(m.get_left() + LEFT * 0.08, m.get_right() + RIGHT * 0.08, color=T.FAILURE, stroke_width=5)


class Hook(Reel):
    def construct(self):
        req = mono_tag("GET /products", T.NORMAL, 32).move_to(UP * 3.9)
        srv = Server("API").move_to(UP * 2.0)
        a = Arrow(req.get_bottom(), srv.body.get_top(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.25)
        mem = Meter("memory", width=3.4).move_to(UP * 0.1 + RIGHT * 0.5)
        n = tag("2,000,000 items", T.FAILURE, 28).move_to(DOWN * 0.8)
        with self.voiceover("h1"):
            self.play(FadeIn(req, shift=DOWN * 0.2), run_time=0.5)
            self.play(FadeIn(srv), GrowArrow(a), FadeIn(mem), run_time=0.6)
            self.play(send(a, T.NORMAL, 0.7), run_time=0.7)
            self.until(0.55)
            self.play(mem.set(1.0), FadeIn(n), run_time=1.5)
        big = big_text("Design for growth", T.PROGRESS, 40).move_to(DOWN * 1.6)
        with self.voiceover("h2"):
            self.play(srv.set_status(T.FAILURE), Wiggle(srv), run_time=0.8)
            self.until(0.5)
            self.play(Write(big), run_time=0.7)
        self.clear()


class Naming(Reel):
    def construct(self):
        h = heading("Naming")
        pairs = [("/getProducts", "/products", 3.3), ("/Product_List", "/products", 2.3)]
        rows = []
        for bad, good, y in pairs:
            b = mono_tag(bad, T.FAILURE, 24).move_to([-1.7, y, 0])
            g = mono_tag(good, T.SUCCESS, 24).move_to([2.2, y, 0])
            ar = Arrow(b.get_right(), g.get_left(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE,
                       max_tip_length_to_length_ratio=0.3)
            rows.append((b, ar, g))
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.4)
            for i, (b, ar, g) in enumerate(rows):
                self.until(0.15 + 0.3 * i)
                self.play(FadeIn(b), run_time=0.4)
                self.play(Create(strike(b)), GrowArrow(ar), FadeIn(g, shift=LEFT * 0.2), run_time=0.6)
        bad = mono_tag("/getShoesByPrice", T.FAILURE, 24).move_to(UP * 1.1)
        good = mono_tag("/products?category=shoes&sort=price", T.SUCCESS, 24).move_to(UP * 0.0)
        many = label("one endpoint, many views", size=28, color=T.SUCCESS).move_to(DOWN * 1.0)
        with self.voiceover("n2"):
            self.play(FadeIn(bad), run_time=0.4)
            self.play(Create(strike(bad)), run_time=0.4)
            self.until(0.35)
            self.play(FadeIn(good, shift=UP * 0.2), run_time=0.6)
            self.until(0.75)
            self.play(FadeIn(many), run_time=0.5)
        self.clear()


class Versioning(Reel):
    def construct(self):
        h = heading("Versioning")
        old = Client("app v1 (old)").move_to(UP * 3.4 + LEFT * 1.9)
        new = Client("app v2").move_to(UP * 3.4 + RIGHT * 1.9)
        cant = tag("can't force updates", T.PROGRESS, 26).move_to(UP * 1.6)
        with self.voiceover("v1"):
            self.play(Write(h), FadeIn(old), run_time=0.6)
            self.play(Indicate(old.body, color=T.PROGRESS), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(cant, shift=UP * 0.2), FadeIn(new), run_time=0.6)
        before = text_panel([('{"price": 999}', T.FG)], T.MUTED, mono=True, size=26).move_to(UP * 2.0)
        after = text_panel([('{"amount": 999}', T.FAILURE)], T.FAILURE, mono=True, size=26).move_to(UP * 0.5)
        ar = Arrow(before.get_bottom(), after.get_top(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE,
                   max_tip_length_to_length_ratio=0.3)
        e1 = mono_tag("/v1/products", T.NORMAL, 26).move_to(DOWN * 0.3 + LEFT * 1.9)
        e2 = mono_tag("/v2/products", T.SUCCESS, 26).move_to(DOWN * 0.3 + RIGHT * 1.9)
        l1 = Arrow(old.name_label.get_bottom(), e1.get_top(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE,
                   max_tip_length_to_length_ratio=0.12)
        l2 = Arrow(new.name_label.get_bottom(), e2.get_top(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE,
                   max_tip_length_to_length_ratio=0.12)
        with self.voiceover("v2"):
            self.play(FadeOut(cant), FadeIn(before), run_time=0.4)
            self.play(GrowArrow(ar), FadeIn(after, shift=LEFT * 0.2), run_time=0.6)
            self.play(old.frame.animate.set_stroke(T.FAILURE), Wiggle(old.body), run_time=0.8)
            self.until(0.5)
            self.play(FadeOut(before), FadeOut(after), FadeOut(ar), run_time=0.3)
            self.play(FadeIn(e1), FadeIn(e2), GrowArrow(l1), GrowArrow(l2), run_time=0.6)
            self.play(old.frame.animate.set_stroke(T.NORMAL), send(l1, T.NORMAL, 0.7), send(l2, T.SUCCESS, 0.7),
                      run_time=0.8)
        self.clear()


class Offset(Reel):
    def construct(self):
        h = heading("Offset pagination")
        q = mono_tag("?page=3&limit=20", T.NORMAL, 26).move_to(UP * 3.9 + RIGHT * 1.2)
        rows = VGroup(*[RoundedRectangle(width=1.5, height=0.26, corner_radius=0.04, stroke_width=0,
                                         fill_color=T.MUTED, fill_opacity=0.35) for _ in range(14)])
        rows.arrange(DOWN, buff=0.08).move_to(UP * 1.75 + LEFT * 2.6)
        dbl = label("DB rows", size=22, color=T.MUTED).next_to(rows, UP, buff=0.12)
        off = tag("OFFSET 40: skip", T.MUTED, 24).move_to(UP * 2.6 + RIGHT * 1.0)
        ret = tag("LIMIT 20: return", T.SUCCESS, 24).move_to(UP * 0.4 + RIGHT * 1.0)
        with self.voiceover("o1"):
            self.play(Write(h), FadeIn(q), FadeIn(rows), FadeIn(dbl), run_time=0.7)
            self.until(0.5)
            self.play(LaggedStart(*[r.animate.set_fill(T.MUTED, opacity=0.12) for r in rows[:9]], lag_ratio=0.08),
                      FadeIn(off), run_time=1.0)
            self.play(*[r.animate.set_fill(T.SUCCESS, opacity=0.8) for r in rows[9:]], FadeIn(ret), run_time=0.6)
        deep = tag("page 10,000: walks 200,000 rows", T.FAILURE, 24).move_to(DOWN * 0.7)
        with self.voiceover("o2"):
            self.play(Transform(q, mono_tag("?page=10000&limit=20", T.FAILURE, 26).move_to(q)), run_time=0.5)
            self.play(LaggedStart(*[Indicate(r, color=T.FAILURE, scale_factor=1.05) for r in rows], lag_ratio=0.1),
                      run_time=1.6)
            self.play(FadeIn(deep, shift=UP * 0.2), run_time=0.5)
        self.clear()
        h2 = heading("Then a new item arrives")
        p1 = VGroup(*[tag(f"p{i}", T.NORMAL, 26) for i in (1, 2, 3, 4)]).arrange(RIGHT, buff=0.2)
        p1l = label("page 1", size=24, color=T.MUTED)
        g1 = VGroup(p1l, p1).arrange(DOWN, buff=0.2).move_to(UP * 3.2)
        ins = tag("new", T.PROGRESS, 26).move_to(UP * 1.8)
        p2 = VGroup(*[tag(f"p{i}", T.NORMAL, 26) for i in (4, 5, 6, 7)]).arrange(RIGHT, buff=0.2)
        p2l = label("page 2", size=24, color=T.MUTED)
        g2 = VGroup(p2l, p2).arrange(DOWN, buff=0.2).move_to(UP * 0.5)
        dup = tag("p4 again: duplicate", T.FAILURE, 26).move_to(DOWN * 0.9)
        with self.voiceover("o3"):
            self.play(Write(h2), FadeIn(g1), run_time=0.6)
            self.until(0.2)
            self.play(FadeIn(ins, scale=0.8), run_time=0.5)
            self.play(ins.animate.next_to(p1, LEFT, buff=0.2), p1.animate.shift(RIGHT * 0.3), run_time=0.6)
            self.play(FadeIn(g2, shift=UP * 0.2), run_time=0.5)
            self.until(0.7)
            self.play(p2[0].animate.set_color(T.FAILURE), p1[3].animate.set_color(T.FAILURE), FadeIn(dup), run_time=0.6)
        self.clear()


class Cursor(Reel):
    def construct(self):
        h = heading("Cursor pagination")
        q = mono_tag("?after=p_981&limit=20", T.SUCCESS, 26).move_to(UP * 3.9)
        resp = CodeBlock('{\n  "data": ["p_982", "...", "p_1001"],\n  "next_cursor": "p_1001"\n}', language="json",
                         filename="response", size=24).move_to(UP * 2.1)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.25)
            self.play(FadeIn(resp), run_time=0.6)
            self.until(0.6)
            m = resp.mark(2, color=T.SUCCESS)
            self.play(Create(m), run_time=0.5)
        sql = CodeBlock("SELECT * FROM products\nWHERE id > 'p_981'\nORDER BY id LIMIT 20;", language="sql",
                        filename="query", size=24).move_to(DOWN * 0.5)
        good = tag("fast on any page, no duplicates", T.SUCCESS, 26).move_to(DOWN * 1.8)
        with self.voiceover("c2"):
            self.play(FadeIn(q, shift=DOWN * 0.2), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(sql, shift=UP * 0.2), run_time=0.6)
            m2 = sql.mark(1, color=T.SUCCESS)
            self.play(Create(m2), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(good, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Trade-offs")
        pages = VGroup(*[tag(t, T.MUTED, 26) for t in ("1", "2", "3", "...", "50")]).arrange(RIGHT, buff=0.2)
        pages.move_to(UP * 3.4)
        x = Cross(pages[4], stroke_color=T.FAILURE, stroke_width=5)
        cl = label("cursor: no jumping", size=24, color=T.FAILURE).next_to(pages, DOWN, buff=0.2)
        admin = tag("small admin table: offset is fine", T.SUCCESS, 26).move_to(UP * 1.9)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(pages), run_time=0.5)
            self.until(0.2)
            self.play(Create(x), FadeIn(cl), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(admin, shift=UP * 0.2), run_time=0.5)
        p = text_panel([('{"price": 999,', T.FG), (' "rating": 4.5}', T.SUCCESS)], T.MUTED, mono=True,
                       size=26).move_to(UP * 0.2)
        note = tag("new field: old apps ignore it", T.SUCCESS, 26).move_to(DOWN * 1.2)
        with self.voiceover("w2"):
            self.play(FadeIn(p), run_time=0.5)
            self.play(Indicate(p[1][1], color=T.SUCCESS), run_time=0.7)
            self.play(FadeIn(note, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("x1", [("Plural nouns + query filters", T.NORMAL), ("Version only breaking changes", T.PROGRESS),
                          ("Cursors for big lists", T.SUCCESS)], "GraphQL vs REST", 8)
