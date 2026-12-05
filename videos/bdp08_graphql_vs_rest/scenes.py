"""Backend Dev Playlist #08: GraphQL vs REST (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Database, Step, CodeBlock, send, label, heading
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)


def phone_screen():
    body = RoundedRectangle(width=2.8, height=4.4, corner_radius=0.3, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                            fill_color=T.PANEL, fill_opacity=1)
    rows = VGroup(label("Meghana's", size=28, color=T.FG), label("4.5 rating", size=24, color=T.PROGRESS),
                  label("Top 3 dishes", size=24, color=T.FG), label("32 min", size=24, color=T.SUCCESS))
    widgets = VGroup()
    for r in rows:
        box = RoundedRectangle(width=2.4, height=0.75, corner_radius=0.1, stroke_color=T.MUTED, stroke_width=1.5,
                               fill_color=T.BG, fill_opacity=1)
        if r.width > 2.2:
            r.scale_to_fit_width(2.2)
        widgets.add(VGroup(box, r.move_to(box)))
    widgets.arrange(DOWN, buff=0.2).move_to(body)
    g = VGroup(body, widgets)
    g.body, g.widgets = body, widgets
    return g


class Hook(Reel):
    def construct(self):
        p = phone_screen().move_to(UP * 2.2 + LEFT * 1.6)
        with self.voiceover("h1"):
            self.play(FadeIn(p.body), run_time=0.4)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(w, shift=UP * 0.1) for w in p.widgets], lag_ratio=0.35), run_time=2.0)
        a = tag("3 calls", T.FAILURE, 28).move_to(UP * 3.2 + RIGHT * 2.0)
        b = tag("40 fields", T.FAILURE, 28).move_to(UP * 2.0 + RIGHT * 2.0)
        c = tag("4 shown", T.SUCCESS, 28).move_to(UP * 0.8 + RIGHT * 2.0)
        with self.voiceover("h2"):
            self.until(0.3)
            self.play(FadeIn(a, shift=LEFT * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(b, shift=LEFT * 0.2), run_time=0.5)
            self.play(FadeIn(c, shift=LEFT * 0.2), run_time=0.5)
        self.clear()


class REST(Reel):
    def construct(self):
        h = heading("With REST")
        ph = Client("App").move_to(UP * 2.6 + LEFT * 2.7)
        eps = VGroup(mono_tag("GET /restaurants/42", T.NORMAL, 22), mono_tag("GET /restaurants/42/menu", T.NORMAL, 22),
                     mono_tag("GET /eta?restaurant=42", T.NORMAL, 22)).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        eps.move_to(UP * 2.6 + RIGHT * 1.0)
        arrows = VGroup(*[Arrow(ph.body.get_right(), e.get_left(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.15) for e in eps])
        trips = tag("3 round trips", T.FAILURE, 26).move_to(UP * 0.6)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(ph), run_time=0.5)
            for i, (e, a) in enumerate(zip(eps, arrows)):
                self.until(0.15 + 0.22 * i)
                self.play(FadeIn(e), GrowArrow(a), run_time=0.4)
                self.play(send(a, T.NORMAL, 0.5), run_time=0.5)
                self.play(send(a, T.PROGRESS, 0.5, reverse=True, scale=1.6), run_time=0.5)
            self.play(FadeIn(trips, shift=UP * 0.2), run_time=0.4)
        over = tag("over-fetching: 40 fields, 4 used", T.PROGRESS, 24).move_to(DOWN * 0.4)
        under = tag("under-fetching: many calls, 1 screen", T.PROGRESS, 24).move_to(DOWN * 1.2)
        with self.voiceover("r2"):
            self.play(FadeIn(over, shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(under, shift=UP * 0.2), run_time=0.5)
        self.clear()


class GraphQL(Reel):
    def construct(self):
        h = heading("With GraphQL")
        ep = mono_tag("POST /graphql", T.SUCCESS, 30).move_to(UP * 3.9)
        q = CodeBlock("query {\n  restaurant(id: 42) {\n    name\n    rating\n    dishes(top: 3) { name }\n"
                      "    eta\n  }\n}", language="graphql", filename="query", size=26).move_to(UP * 1.6)
        with self.voiceover("g1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(ep, shift=DOWN * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(q.block[0]), FadeIn(q.tab), FadeIn(q.lines[0]), FadeIn(q.lines[-1]), run_time=0.6)
        with self.voiceover("g2"):
            self.play(FadeIn(q.lines[1]), FadeIn(q.lines[6]), run_time=0.5)
            for i, f in zip((2, 3, 4, 5), (0.3, 0.42, 0.55, 0.85)):
                self.until(f)
                self.play(FadeIn(q.lines[i], shift=RIGHT * 0.1), run_time=0.4)
        r = CodeBlock('{"restaurant": {\n  "name": "Meghana\'s",\n  "rating": 4.5,\n'
                      '  "dishes": [{"name": "Biryani"}],\n  "eta": "32 min"\n}}', language="json",
                      filename="response", size=26).move_to(UP * 1.6)
        same = tag("same shape, 1 round trip", T.SUCCESS, 28).move_to(DOWN * 1.2)
        with self.voiceover("g3"):
            self.play(ReplacementTransform(q, r), run_time=0.9)
            self.play(FadeIn(same, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Schema(Reel):
    def construct(self):
        h = heading("Schema + resolvers")
        sc = CodeBlock("type Restaurant {\n  name: String\n  rating: Float\n  dishes(top: Int): [Dish]\n  eta: String\n}",
                       language="graphql", filename="schema.graphql", size=24).move_to(UP * 2.9)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(FadeIn(sc, shift=DOWN * 0.2), run_time=0.7)
        srv = Step("GraphQL server", width=3.4, height=0.8, size=26).move_to(UP * 0.4)
        svcs = VGroup(Database("DB").scale(0.55), Step("Menu svc", width=1.9, height=0.7, size=22),
                      Step("Delivery svc", width=2.0, height=0.7, size=22)).arrange(RIGHT, buff=0.35).move_to(DOWN * 1.1)
        links = VGroup(*[Arrow(srv.get_bottom(), getattr(s, "body", s).get_top(), buff=0.1, color=T.MUTED,
                               stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.25) for s in svcs])
        with self.voiceover("s2"):
            self.play(FadeIn(srv), run_time=0.5)
            self.until(0.3)
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(l), FadeIn(s)) for l, s in zip(links, svcs)],
                                  lag_ratio=0.4), run_time=1.5)
            self.play(*[send(l, T.PROGRESS, 0.6) for l in links], run_time=0.6)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("The costs")
        q = mono_tag("restaurants(first: 50) { dishes }", T.PROGRESS, 24).move_to(UP * 3.9)
        srv = Step("GraphQL server", width=3.2, height=0.8, size=26).move_to(UP * 2.6)
        db = Database("DB").scale(0.7).move_to(UP * 0.7)
        a = Arrow(srv.get_bottom(), db.body.get_top(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.2)
        n = tag("1 query", T.PROGRESS, 28).move_to(UP * 1.4 + RIGHT * 2.2)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(q), FadeIn(srv), FadeIn(db), GrowArrow(a), FadeIn(n), run_time=0.8)
            self.until(0.35)
            self.play(LaggedStart(*[send(a, T.FAILURE, 0.5) for _ in range(14)], lag_ratio=0.25),
                      Transform(n, tag("51 queries", T.FAILURE, 28).move_to(n)), run_time=3.0)
        c1 = tag("one URL, all POST: no HTTP cache", T.FAILURE, 24).move_to(DOWN * 0.6)
        c2 = mono_tag("friends{friends{friends{...}}}", T.FAILURE, 22).move_to(DOWN * 1.3)
        lim = label("needs depth + cost limits", size=24, color=T.PROGRESS).next_to(c2, DOWN, buff=0.15)
        with self.voiceover("f2"):
            self.play(FadeIn(c1, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(c2, shift=UP * 0.2), run_time=0.5)
            self.until(0.8)
            self.play(FadeIn(lim), run_time=0.4)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Which one?")
        rt = tag("REST", T.NORMAL, 32).move_to(UP * 3.8 + LEFT * 1.8)
        gt = tag("GraphQL", T.SUCCESS, 32).move_to(UP * 3.8 + RIGHT * 1.8)
        rest = VGroup(*[label(t, size=26) for t in ("simple CRUD", "public + cacheable", "file uploads")])
        rest.arrange(DOWN, buff=0.35).next_to(rt, DOWN, buff=0.5)
        gql = VGroup(*[label(t, size=26) for t in ("many apps", "different screens", "connected data")])
        gql.arrange(DOWN, buff=0.35).next_to(gt, DOWN, buff=0.5)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(rt), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in rest], lag_ratio=0.3), run_time=1.2)
            self.until(0.55)
            self.play(FadeIn(gt), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(g, shift=UP * 0.1) for g in gql], lag_ratio=0.3), run_time=1.2)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("REST: many URLs, fixed shapes", T.NORMAL), ("GraphQL: one URL, you pick fields", T.SUCCESS),
                          ("Watch N+1 and caching", T.PROGRESS)], "gRPC and Protocol Buffers", 9)
