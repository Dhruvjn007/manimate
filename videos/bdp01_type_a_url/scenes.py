"""Backend Dev Playlist #01: What happens when you type a URL (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Cache, Step, send, label, heading, bubble, text_panel
from common.reel import Reel, Lifelines, big_text, tag

T.apply(vertical=True)

STEPS = ["DNS", "TCP", "TLS", "HTTP"]


def url_bar(text):
    t = Text(text, font="DejaVu Sans Mono", font_size=34, color=T.FG)
    box = RoundedRectangle(width=max(5.6, t.width + 0.8), height=0.9, corner_radius=0.45, stroke_color=T.NORMAL,
                           stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    return VGroup(box, t.move_to(box))


def rail(current):
    """The four steps as a row of small chips under the heading; the current one lit."""
    chips = VGroup()
    for i, s in enumerate(STEPS):
        c = T.PROGRESS if i == current else (T.SUCCESS if i < current else T.MUTED)
        chips.add(tag(s, c, 22))
    return chips.arrange(RIGHT, buff=0.25).move_to(UP * 4.05)


def padlock(color=T.SUCCESS, s=1.0):
    body = RoundedRectangle(width=0.6, height=0.46, corner_radius=0.08, stroke_color=color, stroke_width=T.STROKE,
                            fill_color=color, fill_opacity=0.3)
    shackle = Arc(radius=0.2, start_angle=0, angle=PI, color=color, stroke_width=T.STROKE)
    shackle.next_to(body, UP, buff=-0.02)
    return VGroup(shackle, body).scale(s)


class Hook(Reel):
    def construct(self):
        bar = url_bar("zomato.com").move_to(UP * 4.0)
        screen = RoundedRectangle(width=4.4, height=3.0, corner_radius=0.2, stroke_color=T.NORMAL,
                                  stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1).move_to(UP * 1.6 + LEFT * 0.7)
        items = VGroup(*[VGroup(RoundedRectangle(width=0.6, height=0.45, corner_radius=0.08, stroke_width=0,
                                                 fill_color=T.FAILURE, fill_opacity=0.6),
                                RoundedRectangle(width=2.6, height=0.22, corner_radius=0.05, stroke_width=0,
                                                 fill_color=T.MUTED, fill_opacity=0.6)).arrange(RIGHT, buff=0.3)
                         for _ in range(3)]).arrange(DOWN, buff=0.35).move_to(screen)
        timer = tag("0.3 s", T.SUCCESS, 30).next_to(screen, RIGHT, buff=0.25)
        with self.voiceover("h1"):
            self.play(FadeIn(bar), run_time=0.5)
            self.play(AddTextLetterByLetter(bar[1]), run_time=1.0)
            self.play(Indicate(bar, color=T.SUCCESS, scale_factor=1.04), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(screen), LaggedStart(*[FadeIn(i, shift=UP * 0.1) for i in items], lag_ratio=0.2),
                      run_time=1.0)
            self.play(FadeIn(timer, scale=0.8), run_time=0.4)
        big = big_text("4 hidden steps", T.PROGRESS, 44).move_to(DOWN * 0.75)
        chips = VGroup(*[tag(s, T.PROGRESS, 26) for s in STEPS]).arrange(RIGHT, buff=0.3).move_to(DOWN * 1.55)
        with self.voiceover("h2"):
            self.play(Write(big), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in chips], lag_ratio=0.25), run_time=1.2)
        self.clear()


class Analogy(Reel):
    def construct(self):
        h = heading("Think: sending a courier")
        acts = ["Find the address", "Call ahead", "Lock the parcel", "Hand over the letter"]
        ys = [3.4, 2.2, 1.0, -0.2]
        lefts = VGroup(*[bubble(a, T.FG, 26).move_to([-1.5, y, 0]) for a, y in zip(acts, ys)])
        rights = VGroup(*[tag(s, T.NORMAL, 30).move_to([2.6, y, 0]) for s, y in zip(STEPS, ys)])
        arrows = VGroup(*[Arrow(l.get_right(), r.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.3) for l, r in zip(lefts, rights)])
        with self.voiceover("a1"):
            self.play(Write(h), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(lefts[0], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(lefts[1], shift=RIGHT * 0.2), run_time=0.5)
        with self.voiceover("a2"):
            self.play(FadeIn(lefts[2], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.25)
            self.play(FadeIn(lefts[3], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.55)
            for a, r in zip(arrows, rights):
                self.play(GrowArrow(a), FadeIn(r, shift=LEFT * 0.2), run_time=0.45)
        self.clear()


class DNS(Reel):
    def construct(self):
        h = heading("1 · DNS: find the address")
        r = rail(0)
        phone = Client("Phone").move_to(UP * 2.4 + LEFT * 2.3)
        resolver = Step("Resolver (Jio)", width=2.6, height=0.9, size=24)
        resolver.move_to([2.0, phone.body.get_center()[1], 0])
        ask = Arrow(phone.body.get_right() + UP * 0.2, resolver.get_left() + UP * 0.2, buff=0.12, color=T.MUTED,
                    stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.15)
        back = Arrow(resolver.get_left() + DOWN * 0.2, phone.body.get_right() + DOWN * 0.2, buff=0.12,
                     color=T.MUTED, stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.15)
        name = bubble("zomato.com", T.FG, 28).move_to(UP * 0.6 + LEFT * 1.4)
        q = label("= ?", size=34, color=T.PROGRESS).next_to(name, RIGHT, buff=0.25)
        ip = tag("IP 13.227.4.10", T.SUCCESS, 28).move_to(q).align_to(q, LEFT)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(r), run_time=0.6)
            self.play(FadeIn(phone), run_time=0.5)
            self.until(0.25)
            self.play(FadeIn(name, shift=UP * 0.2), run_time=0.5)
            self.until(0.6)
            self.play(Write(q), run_time=0.5)
        cache = Cache(None).scale(0.6).move_to(DOWN * 0.9 + LEFT * 2.3)
        cl = label("cached: instant", size=24, color=T.SUCCESS).next_to(cache, RIGHT, buff=0.25)
        with self.voiceover("d2"):
            self.play(FadeIn(resolver), GrowArrow(ask), run_time=0.6)
            self.play(send(ask, T.NORMAL, 0.8), run_time=0.8)
            self.play(GrowArrow(back), run_time=0.4)
            self.play(send(back, T.SUCCESS, 0.8), run_time=0.8)
            self.play(ReplacementTransform(q, ip), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(cache), run_time=0.4)
            self.play(cache.flash(True), FadeIn(cl), run_time=0.8)
        self.clear()


class TCP(Reel):
    def construct(self):
        h = heading("2 · TCP: call ahead")
        r = rail(1)
        ll = Lifelines(["Phone", "Server"], top=3.2, bottom=-0.6)
        msgs = [ll.msg(0, 1, 2.2, "SYN"), ll.msg(1, 0, 1.2, "SYN-ACK", T.PROGRESS), ll.msg(0, 1, 0.2, "ACK")]
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(r), run_time=0.6)
            self.play(FadeIn(ll), run_time=0.6)
            for frac, m in zip((0.6, 0.75, 0.88), msgs):
                self.until(frac)
                self.play(GrowArrow(m.arrow), FadeIn(m[1]), run_time=0.5)
        brace = Brace(VGroup(*msgs[:2]), LEFT, color=T.PROGRESS)
        rt = label("1 round trip", size=26, color=T.PROGRESS).next_to(brace, LEFT, buff=0.1)
        rt.rotate(PI / 2).next_to(brace, LEFT, buff=0.1)
        ready = tag("both ready", T.SUCCESS, 28).move_to(DOWN * 1.3)
        with self.voiceover("t2"):
            self.play(GrowFromCenter(brace), FadeIn(rt), run_time=0.7)
            self.until(0.5)
            self.play(*[h_.animate.set_color(T.SUCCESS) for h_ in [ll.heads[0][0], ll.heads[1][0]]],
                      FadeIn(ready, shift=UP * 0.2), run_time=0.7)
        self.clear()


class TLS(Reel):
    def construct(self):
        h = heading("3 · TLS: lock the parcel")
        r = rail(2)
        ll = Lifelines(["Phone", "Server"], top=3.2, bottom=-0.9)
        cert = ll.msg(1, 0, 2.2, "certificate", T.PROGRESS)
        card = VGroup(RoundedRectangle(width=3.0, height=1.0, corner_radius=0.1, stroke_color=T.PROGRESS,
                                       stroke_width=2, fill_color=T.PANEL, fill_opacity=1),
                      VGroup(label("ID: zomato.com", size=26), label("verified", size=24, color=T.SUCCESS))
                      .arrange(DOWN, buff=0.06))
        card[1].move_to(card[0])
        card.move_to(UP * 1.6)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(r), FadeIn(ll), run_time=0.7)
            self.until(0.2)
            self.play(GrowArrow(cert.arrow), FadeIn(cert[1]), run_time=0.6)
            self.play(FadeIn(card, shift=DOWN * 0.2), run_time=0.5)
            self.until(0.75)
            self.play(Indicate(card[1][1], color=T.SUCCESS), run_time=0.7)
        k1, k2 = ll.msg(0, 1, 0.15, "key share"), ll.msg(1, 0, -0.4, None, T.NORMAL)
        tunnel = Line([ll.x(0), -1.4, 0], [ll.x(1), -1.4, 0], color=T.SUCCESS, stroke_width=10)
        lock = padlock().move_to([0, -1.4, 0]).set_z_index(2)
        lock_bg = Circle(radius=0.45, stroke_width=0, fill_color=T.BG, fill_opacity=1).move_to(lock).set_z_index(1)
        enc = label("encrypted", size=26, color=T.SUCCESS).next_to(tunnel, UP, buff=0.55)
        with self.voiceover("s2"):
            self.play(GrowArrow(k1.arrow), FadeIn(k1[1]), run_time=0.6)
            self.play(GrowArrow(k2.arrow), run_time=0.5)
            self.until(0.4)
            self.play(Create(tunnel), FadeIn(lock_bg), FadeIn(lock, scale=0.6), FadeIn(enc), run_time=0.8)
            self.until(0.7)
            self.play(Indicate(lock, color=T.SUCCESS, scale_factor=1.3), run_time=0.7)
        self.clear()


class HTTP(Reel):
    def construct(self):
        h = heading("4 · HTTP: hand over the letter")
        r = rail(3)
        phone = Client("Phone").move_to(UP * 2.7 + LEFT * 2.3)
        server = Server("Zomato").scale(0.8).move_to(UP * 2.6 + RIGHT * 2.3)
        server.shift(UP * (phone.body.get_center()[1] - server.body.get_center()[1]))
        a = Arrow(phone.body.get_right(), server.body.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.12)
        req = text_panel([("GET / HTTP/1.1", T.NORMAL), ("Host: zomato.com", T.FG)], T.NORMAL, mono=True,
                         size=24).move_to(UP * 0.9)
        res = text_panel([("HTTP/1.1 200 OK", T.SUCCESS), ("Content-Type: text/html", T.FG),
                          ("<html>... menu ...</html>", T.MUTED)], T.SUCCESS, mono=True, size=24).move_to(DOWN * 0.9)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(r), run_time=0.6)
            self.play(FadeIn(phone), FadeIn(server), GrowArrow(a), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(req, shift=DOWN * 0.2), send(a, T.NORMAL, 1.0), run_time=1.0)
        with self.voiceover("p2"):
            self.play(send(a, T.SUCCESS, 1.0, reverse=True), run_time=1.0)
            self.play(FadeIn(res, shift=UP * 0.2), run_time=0.6)
            self.until(0.7)
            self.play(phone.frame.animate.set_stroke(T.SUCCESS), Indicate(phone.body, color=T.SUCCESS), run_time=0.8)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Which step broke?")
        ys = [3.3, 2.1, 0.9, -0.3]
        steps = VGroup(*[Step(s, width=1.7, height=0.8, size=26).move_to([-2.6, y, 0]) for s, y in zip(STEPS, ys)])
        errs = [("Site can't be reached", T.FAILURE), ("Connection timed out", T.FAILURE),
                ("Not secure", T.FAILURE), ("404 / 500: server said no", T.PROGRESS)]
        err_m = VGroup()
        for (e, c), s in zip(errs, steps):
            t = label(e, size=24, color=c)
            if t.width > 4.6:
                t.scale_to_fit_width(4.6)
            err_m.add(t.next_to(s, RIGHT, buff=0.4))
        with self.voiceover("f1"):
            self.play(Write(h), LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.15), run_time=1.0)
            self.until(0.5)
            self.play(steps[0].set_state(T.FAILURE), FadeIn(err_m[0], shift=LEFT * 0.2), run_time=0.6)
            self.until(0.78)
            self.play(steps[0].set_state(T.SUCCESS), steps[1].set_state(T.FAILURE),
                      FadeIn(err_m[1], shift=LEFT * 0.2), run_time=0.6)
        with self.voiceover("f2"):
            self.play(steps[1].set_state(T.SUCCESS), steps[2].set_state(T.FAILURE),
                      FadeIn(err_m[2], shift=LEFT * 0.2), run_time=0.6)
            self.until(0.4)
            self.play(steps[2].set_state(T.SUCCESS), steps[3].set_state(T.PROGRESS),
                      FadeIn(err_m[3], shift=LEFT * 0.2), run_time=0.6)
            self.until(0.75)
            self.play(Indicate(err_m[3], color=T.PROGRESS), run_time=0.8)
        self.clear()


class Cost(Reel):
    def construct(self):
        h = heading("The hidden cost")

        def block(text, color, w=1.6):
            box = RoundedRectangle(width=w, height=0.8, corner_radius=0.1, stroke_color=color, stroke_width=T.STROKE,
                                   fill_color=color, fill_opacity=0.25)
            t = label(text, size=24)
            if t.width > w - 0.15:
                t.scale_to_fit_width(w - 0.15)
            return VGroup(box, t.move_to(box))

        row = VGroup(block("DNS", T.PROGRESS), block("TCP", T.PROGRESS), block("TLS", T.PROGRESS),
                     block("menu", T.SUCCESS)).arrange(RIGHT, buff=0.12).move_to(UP * 3.2)
        brace = Brace(row[:3], DOWN, color=T.PROGRESS)
        wait = label("waiting, no data yet", size=24, color=T.PROGRESS).next_to(brace, DOWN, buff=0.1)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.5)
            self.until(0.15)
            self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.2) for b in row[:3]], lag_ratio=0.3), run_time=1.2)
            self.play(FadeIn(row[3], shift=RIGHT * 0.2), run_time=0.4)
            self.play(GrowFromCenter(brace), FadeIn(wait), run_time=0.6)
        fixes = VGroup(*[tag(t, T.SUCCESS, 26) for t in ("DNS cache", "keep-alive", "TLS resume", "HTTP/3")])
        fixes.arrange_in_grid(rows=2, cols=2, buff=(0.4, 0.35)).move_to(UP * 0.9)
        fast = VGroup(block("cached", T.SUCCESS, 1.2), block("1 trip", T.PROGRESS, 1.3),
                      block("menu", T.SUCCESS)).arrange(RIGHT, buff=0.12).move_to(UP * 3.2)
        scale = tag("ms per page... huge at scale", T.PROGRESS, 26).move_to(DOWN * 1.2)
        with self.voiceover("c2"):
            for i, f in enumerate(fixes):
                self.until(0.08 + 0.13 * i)
                self.play(FadeIn(f, scale=0.85), run_time=0.4)
            self.play(FadeOut(brace), FadeOut(wait), ReplacementTransform(row, fast), run_time=0.9)
            self.until(0.7)
            self.play(FadeIn(scale, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("DNS: find the address", T.NORMAL), ("TCP: connect", T.NORMAL),
                          ("TLS: secure", T.SUCCESS), ("HTTP: talk", T.PROGRESS)],
                   "The request lifecycle", 2)
