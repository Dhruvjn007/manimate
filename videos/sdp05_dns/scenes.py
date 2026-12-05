"""System Design Playlist #05: DNS (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Cache, Step, send, label, heading, text_panel
from common.reel import Reel, Meter, varrow, big_text, tag

T.apply(vertical=True)


def url_bar(text):
    t = Text(text, font="DejaVu Sans Mono", font_size=34, color=T.FG)
    box = RoundedRectangle(width=max(5.6, t.width + 0.8), height=0.9, corner_radius=0.45, stroke_color=T.NORMAL,
                           stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    return VGroup(box, t.move_to(box))


def line_between(a, b, color=T.MUTED):
    """Arrow from the right edge of a to the left edge of b."""
    return Arrow(a.get_right(), b.get_left(), buff=0.12, color=color, stroke_width=T.STROKE,
                 max_tip_length_to_length_ratio=0.15)


class Hook(Reel):
    def construct(self):
        bar = url_bar("swiggy.com").move_to(UP * 3.6)
        ip = tag("13.235.42.10", T.SUCCESS, 34).move_to(UP * 1.0)
        arrow = Arrow(bar.get_bottom(), ip.get_top(), buff=0.25, color=T.MUTED, stroke_width=T.STROKE)
        with self.voiceover("h1"):
            self.play(FadeIn(bar), run_time=0.5)
            self.play(AddTextLetterByLetter(bar[1]), run_time=1.0)
            self.until(0.55)  # "IP addresses"
            self.play(GrowArrow(arrow), FadeIn(ip, shift=DOWN * 0.2), run_time=0.8)
        q = big_text("Who translates?", T.PROGRESS, 40).move_to(DOWN * 0.6)
        with self.voiceover("h2"):
            self.play(Write(q), Indicate(arrow, color=T.PROGRESS), run_time=1.0)
        self.clear()


class Contacts(Reel):
    def construct(self):
        frame = RoundedRectangle(width=3.6, height=4.6, corner_radius=0.3, stroke_color=T.NORMAL,
                                 stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1).move_to(UP * 2.0)
        rows = VGroup(*[VGroup(label(n, size=28), label(num, size=22, color=T.MUTED)).arrange(DOWN, buff=0.06,
                                                                                         aligned_edge=LEFT)
                        for n, num in (("Mom", "98290 xxxxx"), ("Rahul", "70145 xxxxx"), ("Pizza", "1800 xxx xxx"))])
        rows.arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(frame)
        with self.voiceover("c1"):
            self.play(FadeIn(frame), LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.2), run_time=1.0)
            self.until(0.3)  # "You tap Mom"
            hl = SurroundingRectangle(rows[0], color=T.SUCCESS, buff=0.12, corner_radius=0.1)
            self.play(Create(hl), run_time=0.5)
            self.play(rows[0][1].animate.set_color(T.SUCCESS), run_time=0.5)
        dns = tag("DNS = the internet's contacts", T.PROGRESS, 28).move_to(DOWN * 1.1)
        with self.voiceover("c2"):
            self.play(FadeIn(dns, shift=UP * 0.2), run_time=0.6)
            self.play(Indicate(dns, color=T.PROGRESS), run_time=0.8)
        self.clear()


class Lookup(Reel):
    def construct(self):
        phone = Client("Phone").scale(0.9).move_to(UP * 4.0 + LEFT * 2.2)
        phone.label_side(DOWN, buff=0.12)
        cache = Cache(None).scale(0.6).next_to(phone.body, RIGHT, buff=0.35)
        resolver = Step("Resolver (Jio)", width=2.5, height=0.85, size=24).move_to(UP * 1.6 + LEFT * 2.1)
        root = Step("Root", width=2.1, height=0.75, size=24).move_to(UP * 3.6 + RIGHT * 2.3)
        com = Step(".com servers", width=2.1, height=0.75, size=24).move_to(UP * 1.6 + RIGHT * 2.3)
        ns = Step("Swiggy's NS", width=2.1, height=0.75, size=24).move_to(DOWN * 0.4 + RIGHT * 2.3)

        with self.voiceover("l1"):
            self.play(FadeIn(phone), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(cache), run_time=0.4)
            self.play(cache.flash(False), run_time=0.7)
            miss = label("not cached", size=22, color=T.FAILURE).next_to(cache, RIGHT, buff=0.15)
            self.play(FadeIn(miss), run_time=0.4)

        p_r = varrow(phone, resolver, start=phone.body.get_bottom() + DOWN * 0.45, end=resolver.get_top())
        with self.voiceover("l2"):
            self.play(FadeIn(resolver), GrowArrow(p_r), FadeOut(miss), run_time=0.7)
            self.play(send(p_r, T.PROGRESS, run_time=1.0))

        r_root = line_between(resolver, root)
        r_com = line_between(resolver, com)
        r_ns = line_between(resolver, ns)
        q = tag("Who has .com?", T.MUTED, 22).move_to(DOWN * 1.2)
        with self.voiceover("l3"):
            self.play(FadeIn(root), GrowArrow(r_root), FadeIn(q), run_time=0.7)
            self.play(send(r_root, T.PROGRESS, run_time=0.8))
            self.until(0.55)
            self.play(send(r_root, T.NORMAL, run_time=0.8, reverse=True), root.set_state(T.SUCCESS))
            self.play(FadeIn(com), GrowArrow(r_com), run_time=0.5)

        ans = tag("swiggy.com = 13.235.42.10", T.SUCCESS, 24).move_to(DOWN * 1.2)
        with self.voiceover("l4"):
            self.play(send(r_com, T.PROGRESS, run_time=0.7))
            self.play(send(r_com, T.NORMAL, run_time=0.7, reverse=True), com.set_state(T.SUCCESS))
            self.play(FadeIn(ns), GrowArrow(r_ns), run_time=0.5)
            self.play(send(r_ns, T.PROGRESS, run_time=0.7))
            self.until(0.6)
            self.play(send(r_ns, T.SUCCESS, run_time=0.7, reverse=True), ns.set_state(T.SUCCESS),
                      ReplacementTransform(q, ans))

        with self.voiceover("l5"):
            self.play(send(p_r, T.SUCCESS, run_time=1.0, reverse=True), resolver.set_state(T.SUCCESS))
            self.play(cache.flash(True), Indicate(phone.body, color=T.SUCCESS), run_time=0.7)
            self.until(0.6)
            ms = tag("~ 20 ms", T.SUCCESS, 28).next_to(ans, UP, buff=0.25)
            self.play(FadeIn(ms, scale=0.9), run_time=0.5)
        self.clear()


class TTL(Reel):
    def construct(self):
        h = heading("TTL: time to live")
        cache = Cache("Cached answer").scale(1.3).move_to(UP * 3.0 + LEFT * 1.6)
        cache.label_side(RIGHT)
        ttl = Meter("TTL", width=3.4, frac=1.0, color=T.SUCCESS).move_to(UP * 1.3 + RIGHT * 0.3)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(cache), run_time=0.7)
            self.until(0.4)
            self.play(FadeIn(ttl), run_time=0.4)
            self.play(ttl.set(0.25), run_time=3.0, rate_func=linear)

        old = Server(None).scale(0.8).move_to(DOWN * 0.5 + LEFT * 1.8)
        new = Server(None).scale(0.8).move_to(DOWN * 0.5 + RIGHT * 1.8)
        old.add(label("Old IP", size=24, color=T.FAILURE).next_to(old.body, LEFT, buff=0.2))
        new.add(label("New IP", size=24, color=T.SUCCESS).next_to(new.body, RIGHT, buff=0.2))
        with self.voiceover("t2"):
            self.play(FadeIn(old), FadeIn(new), run_time=0.5)
            self.play(old.set_status(T.FAILURE), new.set_status(T.SUCCESS), run_time=0.5)
            src = np.array([cache.body.get_x(), ttl.get_bottom()[1] - 0.1, 0])
            a = Arrow(src, old.body.get_top(), buff=0.1, color=T.FAILURE, stroke_width=T.STROKE)
            self.play(GrowArrow(a), run_time=0.5)
            self.play(send(a, T.FAILURE, run_time=0.9))
            self.until(0.7)  # "until their TTL runs out"
            self.play(ttl.set(0.0), run_time=0.8)
            b = Arrow(src, new.body.get_top(), buff=0.1, color=T.SUCCESS, stroke_width=T.STROKE)
            self.play(ReplacementTransform(a, b), run_time=0.5)
            self.play(send(b, T.SUCCESS, run_time=0.9))
        self.clear()


class Geo(Reel):
    def construct(self):
        h = heading("Nearest data centre")
        dns = Step("DNS", width=2.0, height=0.8, size=28).move_to(UP * 3.6)
        def comp(cls, name, pos, sc):
            c = cls(None).scale(sc).move_to(pos)
            c.name_label = label(name, size=24).next_to(c.body, DOWN, buff=0.12)
            c.add(c.name_label)
            return c
        mum = comp(Client, "Mumbai user", UP * 2.1 + LEFT * 2.0, 0.8)
        dli = comp(Client, "Delhi user", UP * 2.1 + RIGHT * 2.0, 0.8)
        dc1 = comp(Server, "Mumbai DC", DOWN * 0.2 + LEFT * 2.0, 0.75)
        dc2 = comp(Server, "Delhi DC", DOWN * 0.2 + RIGHT * 2.0, 0.75)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(dns), FadeIn(mum), FadeIn(dli), run_time=0.8)
            self.until(0.35)
            self.play(FadeIn(dc1), FadeIn(dc2), run_time=0.5)
            a1 = varrow(mum, dc1, start=mum.name_label.get_bottom(), end=dc1.body.get_top())
            a2 = varrow(dli, dc2, start=dli.name_label.get_bottom(), end=dc2.body.get_top())
            self.play(GrowArrow(a1), GrowArrow(a2), run_time=0.6)
            self.play(send(a1, T.SUCCESS, run_time=0.9), send(a2, T.SUCCESS, run_time=0.9))

        with self.voiceover("g2"):
            self.play(dns.set_state(T.FAILURE), run_time=0.5)
            self.play(a1.animate.set_color(T.FAILURE), a2.animate.set_color(T.FAILURE), run_time=0.4)
            self.play(send(a1, T.FAILURE, lost_at=0.4, run_time=1.0), send(a2, T.FAILURE, lost_at=0.4, run_time=1.0))
            self.until(0.55)  # "still running"
            up = tag("Site up, but unreachable", T.FAILURE, 26).move_to(DOWN * 1.6)
            self.play(Indicate(dc1.body, color=T.SUCCESS), Indicate(dc2.body, color=T.SUCCESS), FadeIn(up), run_time=0.8)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("DNS: name → IP address", T.NORMAL), ("Chain: resolver, root, .com, NS", T.MUTED),
                          ("Cached for the TTL", T.SUCCESS)],
                   "Load balancers: how traffic gets split", 6)
