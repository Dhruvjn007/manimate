"""Backend Dev Playlist #03: HTTP deep dive (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import Reel, Table, person, big_text, tag

T.apply(vertical=True)
MONO = "DejaVu Sans Mono"


def raw(lines, color=T.NORMAL, size=22, width=6.8):
    """Raw HTTP text. lines = [(text, color)] with None for the blank line.
    Returns a VGroup(frame, rows); rows[i] is line i (blank lines are invisible spacers)."""
    rows = VGroup()
    for item in lines:
        if item is None:
            rows.add(Rectangle(width=0.1, height=0.18, stroke_width=0, fill_opacity=0))
        else:
            rows.add(Text(item[0], font=MONO, font_size=size, color=item[1]))
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
    if rows.width > width - 0.5:
        rows.scale_to_fit_width(width - 0.5)
    frame = RoundedRectangle(width=width, height=rows.height + 0.6, corner_radius=0.12, stroke_color=color,
                             stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
    rows.move_to(frame).align_to(frame, LEFT).shift(RIGHT * 0.3)
    g = VGroup(frame, rows)
    g.frame, g.rows = frame, rows
    return g


def cart(n_items):
    box = RoundedRectangle(width=1.5, height=1.1, corner_radius=0.12, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                           fill_color=T.PANEL, fill_opacity=1)
    items = VGroup(*[Square(0.28, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.8) for _ in range(n_items)])
    items.arrange(RIGHT, buff=0.12).move_to(box)
    g = VGroup(box, items)
    g.box, g.items = box, items
    return g


def strike(m):
    return Line(m.get_left() + LEFT * 0.1, m.get_right() + RIGHT * 0.1, color=T.FAILURE, stroke_width=5)


class Hook(Reel):
    def construct(self):
        lt = Text("GET /cart/delete?id=7", font=MONO, font_size=28, color=T.FG)
        link = VGroup(RoundedRectangle(width=lt.width + 0.5, height=lt.height + 0.35, corner_radius=0.12,
                                       stroke_color=T.NORMAL, stroke_width=2, fill_color=T.NORMAL, fill_opacity=0.15),
                      lt)
        lt.move_to(link[0])
        link.move_to(UP * 4.0)
        carts = VGroup(*[cart(n) for n in (3, 2, 3)]).arrange(RIGHT, buff=0.4).move_to(UP * 1.3)
        names = VGroup(*[label(f"cart {i}", size=22, color=T.MUTED).next_to(c, DOWN, buff=0.1)
                         for i, c in enumerate(carts, 1)])
        with self.voiceover("h1"):
            self.play(FadeIn(link, shift=DOWN * 0.2), run_time=0.6)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(c) for c in carts], lag_ratio=0.2), FadeIn(names), run_time=1.0)
        bot = Step("Crawler bot", width=2.4, height=0.75, size=24, color=T.FAILURE).move_to(UP * 2.8)
        big = big_text("Wrong HTTP method", T.FAILURE, 40).move_to(DOWN * 1.0)
        with self.voiceover("h2"):
            self.play(FadeIn(bot), run_time=0.4)
            self.until(0.2)
            for c in carts:
                self.play(Indicate(link, color=T.FAILURE, scale_factor=1.05),
                          FadeOut(c.items, scale=0.3), c.box.animate.set_stroke(T.FAILURE), run_time=0.6)
            self.until(0.7)
            self.play(Write(big), run_time=0.8)
        self.clear()


class Anatomy(Reel):
    def construct(self):
        h = heading("A request is just text")
        p = raw([("POST /cart/items HTTP/1.1", T.NORMAL), ("Host: flipkart.com", T.FG),
                 ("Authorization: Bearer eyJ...", T.FG), ("Content-Type: application/json", T.FG), None,
                 ('{"item_id": 7, "qty": 1}', T.PROGRESS)]).move_to(UP * 2.2)
        r = p.rows

        def box(group, color):
            return SurroundingRectangle(group, color=color, buff=0.08, corner_radius=0.06)

        def name(text, color):
            return tag(text, color, 28).move_to(DOWN * 0.9)

        b1, n1 = box(r[0], T.NORMAL), name("request line: method, path, version", T.NORMAL)
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(p.frame), run_time=0.6)
            self.until(0.3)
            self.play(AddTextLetterByLetter(r[0]), run_time=0.9)
            self.play(Create(b1), FadeIn(n1, shift=UP * 0.2), run_time=0.5)
        b2, n2 = box(r[1:4], T.FG), name("headers: name: value", T.FG)
        with self.voiceover("a2"):
            self.play(LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in r[1:4]], lag_ratio=0.3), run_time=1.2)
            self.play(ReplacementTransform(b1, b2), ReplacementTransform(n1, n2), run_time=0.5)
        b3, n3 = box(r[5], T.PROGRESS), name("blank line, then the body", T.PROGRESS)
        with self.voiceover("a3"):
            self.until(0.35)
            self.play(FadeIn(r[5], shift=UP * 0.1), run_time=0.5)
            self.play(ReplacementTransform(b2, b3), ReplacementTransform(n2, n3), run_time=0.5)
        self.clear()


class Methods(Reel):
    def construct(self):
        h = heading("The method: what you want")
        t = Table(["Method", "Means"], [("GET", "read"), ("POST", "create new"), ("PUT", "replace whole"),
                                        ("PATCH", "change part"), ("DELETE", "remove")],
                  col_w=[2.2, 3.6], row_h=0.7, size=26).move_to(UP * 2.0)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(t.rows[0]), run_time=0.6)
            self.until(0.45)
            self.play(FadeIn(t.rows[1], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(t.rows[2], shift=RIGHT * 0.2), run_time=0.5)
        with self.voiceover("m2"):
            for i, f in zip((3, 4, 5), (0.0, 0.35, 0.7)):
                self.until(f)
                self.play(FadeIn(t.rows[i], shift=RIGHT * 0.2), run_time=0.5)
        safe = tag("GET is safe: never changes data", T.SUCCESS, 28).move_to(DOWN * 1.1)
        with self.voiceover("m3"):
            self.until(0.2)
            self.play(t.highlight(1, T.SUCCESS), run_time=0.6)
            self.play(FadeIn(safe, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Status(Reel):
    def construct(self):
        h = heading("The status code: how it went")
        fams = [("1xx info", T.MUTED), ("2xx success", T.SUCCESS), ("3xx go elsewhere", T.NORMAL),
                ("4xx client error", T.PROGRESS), ("5xx server error", T.FAILURE)]
        ys = [3.4, 2.4, 1.4, 0.4, -0.6]
        chips = VGroup(*[tag(n, c, 24).move_to([-1.9, y, 0]) for (n, c), y in zip(fams, ys)])
        for c in chips:
            c.align_to([-3.6, 0, 0], LEFT)
        ex = ["", "200 OK, 201 Created", "301 Moved, 304 use cache", "400 401 403 404 429", "500, 503"]
        exs = VGroup(*[label(e, size=22, color=c).move_to([1.8, y, 0]) if e else VGroup()
                       for e, (_, c), y in zip(ex, fams, ys)])
        for e in exs:
            if len(e):
                e.align_to([-0.2, 0, 0], LEFT)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in chips], lag_ratio=0.15), run_time=1.2)
        with self.voiceover("s2"):
            self.play(FadeIn(exs[1]), Indicate(chips[1], color=T.SUCCESS), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(exs[2]), Indicate(chips[2], color=T.NORMAL), run_time=0.6)
        with self.voiceover("s3"):
            self.play(FadeIn(exs[3]), Indicate(chips[3], color=T.PROGRESS), run_time=0.6)
        rule = tag("4 = you  ·  5 = us", T.PROGRESS, 32).move_to(DOWN * 1.5)
        with self.voiceover("s4"):
            self.play(FadeIn(exs[4]), Indicate(chips[4], color=T.FAILURE), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(rule, scale=0.9), run_time=0.5)
        self.clear()


class Headers(Reel):
    def construct(self):
        h = heading("Response headers")
        p = raw([("HTTP/1.1 200 OK", T.SUCCESS), ("Content-Type: application/json", T.FG),
                 ("Cache-Control: max-age=60", T.FG), ("Set-Cookie: session=ab12...", T.FG), None,
                 ('{"items": [ ... ]}', T.PROGRESS)], T.SUCCESS).move_to(UP * 2.2)
        notes = ["it's JSON, not a page", "reuse it for 60 s", "remember me next time"]
        boxes = [SurroundingRectangle(p.rows[i], color=T.PROGRESS, buff=0.08, corner_radius=0.06) for i in (1, 2, 3)]
        tags = [tag(n, T.PROGRESS, 28).move_to(DOWN * 0.9) for n in notes]
        with self.voiceover("e1"):
            self.play(Write(h), FadeIn(p), run_time=0.7)
            self.until(0.4)
            self.play(Create(boxes[0]), FadeIn(tags[0], shift=UP * 0.2), run_time=0.6)
        with self.voiceover("e2"):
            self.play(ReplacementTransform(boxes[0], boxes[1]), ReplacementTransform(tags[0], tags[1]), run_time=0.6)
            self.until(0.5)
            self.play(ReplacementTransform(boxes[1], boxes[2]), ReplacementTransform(tags[1], tags[2]), run_time=0.6)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("The 200-with-error trap")
        p = raw([("HTTP/1.1 200 OK", T.SUCCESS), ('{"error": "out of stock"}', T.FAILURE)], T.SUCCESS,
                size=26).move_to(UP * 3.3)
        dash = VGroup(*[Dot(radius=0.14, color=T.SUCCESS) for _ in range(8)]).arrange(RIGHT, buff=0.25)
        dl = label("Dashboard: all OK", size=24, color=T.SUCCESS)
        board = VGroup(dl, dash).arrange(DOWN, buff=0.2).move_to(UP * 1.6)
        users = VGroup(*[person(None, T.NORMAL, size=0.7) for _ in range(5)]).arrange(RIGHT, buff=0.3)
        users.move_to(DOWN * 0.1)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(p.frame), FadeIn(p.rows[1]), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(p.rows[0], shift=DOWN * 0.1), run_time=0.5)
        fix = tag("Use the real status code", T.SUCCESS, 30).move_to(DOWN * 1.4)
        with self.voiceover("f2"):
            self.play(FadeIn(board), run_time=0.5)
            self.play(LaggedStart(*[Indicate(d, color=T.SUCCESS) for d in dash], lag_ratio=0.1), run_time=0.8)
            self.until(0.4)
            self.play(FadeIn(users), run_time=0.4)
            self.play(*[u.body.animate.set_stroke(T.FAILURE) for u in users], run_time=0.6)
            self.until(0.75)
            self.play(FadeIn(fix, shift=UP * 0.2), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Don't overdo it")
        a = tag("custom code 299", T.FAILURE, 28).move_to(UP * 3.0)
        b = tag("1 hour: 400 or 422?", T.FAILURE, 28).move_to(UP * 1.8)
        good = tag("pick the obvious one", T.SUCCESS, 32).move_to(UP * 0.2)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.2)
            self.play(FadeIn(a), run_time=0.4)
            self.play(Create(strike(a)), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(b), run_time=0.4)
            self.play(Create(strike(b)), run_time=0.4)
            self.until(0.75)
            self.play(FadeIn(good, scale=0.9), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Method: what you want", T.NORMAL), ("Status: how it went", T.SUCCESS),
                          ("Headers: the details", T.PROGRESS)], "HTTP/1.1 vs 2 vs 3", 4)
