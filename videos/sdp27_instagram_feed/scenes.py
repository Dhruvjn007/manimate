"""System Design Playlist #27: Design the Instagram feed (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, Cache, CDN, Step, send, label, heading
from common.reel import Reel, person, varrow, big_text, tag

T.apply(vertical=True)


def post_card(color=T.NORMAL, w=1.0):
    frame = RoundedRectangle(width=w, height=w * 1.1, corner_radius=0.08, stroke_color=color, stroke_width=2,
                             fill_color=T.PANEL, fill_opacity=1)
    pic = Rectangle(width=w * 0.8, height=w * 0.6, stroke_width=0, fill_color=color, fill_opacity=0.4)
    pic.move_to(frame).shift(UP * w * 0.12)
    line = Line(LEFT * w * 0.35, RIGHT * w * 0.2, stroke_color=T.MUTED, stroke_width=2).next_to(pic, DOWN, buff=0.1)
    return VGroup(frame, pic, line)


class Hook(Reel):
    def construct(self):
        screen = RoundedRectangle(width=3.4, height=5.0, corner_radius=0.3, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                                  fill_color=T.PANEL, fill_opacity=1).move_to(UP * 2.3)
        cards = VGroup(*[post_card(c, 2.1) for c in (T.PROGRESS, T.SUCCESS, T.FAILURE)]).arrange(DOWN, buff=0.15)
        cards.move_to(screen).align_to(screen, UP).shift(DOWN * 0.2)
        clip = cards[:2]
        with self.voiceover("h1"):
            self.play(FadeIn(screen), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.3) for c in clip], lag_ratio=0.3), run_time=0.9)
            self.until(0.6)
            q = big_text("Where does it come from?", T.PROGRESS, 30).move_to(DOWN * 1.2)
            self.play(Write(q), run_time=0.7)
        self.clear()


class Reqs(Reel):
    def construct(self):
        h = heading("Requirements")
        reqs = VGroup(*[tag(t, T.NORMAL, 26) for t in ("Post photos", "Follow people", "Fast feed of their posts")])
        reqs.arrange(DOWN, buff=0.2).move_to(UP * 3.3)
        scale = tag("2 billion users · mostly reading", T.PROGRESS, 24).move_to(UP * 1.6)
        with self.voiceover("q1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.1, 0.2, 0.35)):
                self.until(frac)
                self.play(FadeIn(reqs[i], shift=UP * 0.2), run_time=0.4)
            self.until(0.65)
            self.play(FadeIn(scale), run_time=0.5)

        up = Client("Uploader").scale(0.7).move_to(UP * 0.3 + LEFT * 2.3)
        up.label_side(DOWN, buff=0.1)
        store = Database(None).scale(0.6).move_to(UP * 0.3 + RIGHT * 0.1)
        store.name_label = label("Object storage", size=22).next_to(store.body, DOWN, buff=0.1)
        store.add(store.name_label)
        cdn = CDN(None).scale(0.8).move_to(UP * 0.3 + RIGHT * 2.4)
        cdn.name_label = label("CDN", size=22).next_to(cdn.body, DOWN, buff=0.1)
        cdn.add(cdn.name_label)
        a = Arrow(up.body.get_right(), store.body.get_left(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE)
        b = Arrow(store.body.get_right(), cdn.body.get_left(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE)
        db = tag("Post: caption + photo link → database", T.NORMAL, 22).move_to(DOWN * 1.2)
        with self.voiceover("s1"):
            self.play(FadeOut(reqs), FadeOut(scale), FadeIn(up), FadeIn(store), GrowArrow(a), run_time=0.6)
            self.play(send(a, T.PROGRESS, run_time=0.6))
            self.until(0.3)
            self.play(FadeIn(cdn), GrowArrow(b), run_time=0.5)
            self.play(send(b, T.PROGRESS, run_time=0.6))
            self.until(0.6)
            self.play(FadeIn(db), run_time=0.5)
        self.clear()


class Pull(Reel):
    def construct(self):
        h = heading("Option 1: pull")
        you = Client("You open the app").scale(0.8).move_to(UP * 3.75)
        you.label_side(RIGHT)
        follows = VGroup(*[post_card(T.NORMAL, 0.7) for _ in range(5)]).arrange(RIGHT, buff=0.25).move_to(UP * 2.0)
        lines = VGroup(*[varrow(you, f, start=you.body.get_bottom(), end=f.get_top()) for f in follows])
        sort = tag("fetch → merge → sort", T.PROGRESS, 26).move_to(UP * 0.8)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(you), run_time=0.6)
            self.until(0.2)
            self.play(FadeIn(follows, lag_ratio=0.1), run_time=0.7)
            self.play(*[GrowArrow(l) for l in lines], run_time=0.5)
            self.play(*[send(l, T.PROGRESS, run_time=0.7, reverse=True) for l in lines])
            self.until(0.55)
            self.play(FadeIn(sort), run_time=0.5)
            self.until(0.8)
            name = tag("fan-out on read", T.NORMAL, 24).next_to(sort, DOWN, buff=0.2)
            self.play(FadeIn(name), run_time=0.4)
        with self.voiceover("p2"):
            slow = tag("500 follows = 500 lookups, every open", T.FAILURE, 22).move_to(DOWN * 1.2)
            self.play(FadeIn(slow), run_time=0.5)
            self.play(LaggedStart(*[send(l, T.FAILURE, run_time=0.5, reverse=True) for l in lines], lag_ratio=0.1))
        self.clear()


class Push(Reel):
    def construct(self):
        h = heading("Option 2: push")
        poster = person("Poster", T.PROGRESS).scale(0.85).move_to(UP * 3.75)
        poster[1].next_to(poster.body, RIGHT, buff=0.2)
        feeds = VGroup(*[VGroup(Cache(None).scale(0.6), label(f"feed {i + 1}", size=20, color=T.MUTED))
                         .arrange(DOWN, buff=0.08) for i in range(5)]).arrange(RIGHT, buff=0.35).move_to(UP * 1.9)
        fan = VGroup(*[varrow(poster, f[0], start=poster.body.get_bottom(), end=f[0].body.get_top()) for f in feeds])
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(poster), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(feeds), *[GrowArrow(a) for a in fan], run_time=0.7)
            self.play(*[send(a, T.PROGRESS, run_time=0.9) for a in fan])
            ready = label("every follower's feed, ready in cache", size=22, color=T.SUCCESS).next_to(feeds, DOWN, buff=0.15)
            self.play(FadeIn(ready), run_time=0.4)
        with self.voiceover("w2"):
            fast = tag("Open app: 1 quick read", T.SUCCESS, 24).move_to(DOWN * 0.3)
            self.play(FadeIn(fast), Indicate(feeds[0][0].body, color=T.SUCCESS), run_time=0.7)
            self.until(0.55)
            exp = tag("Posting: expensive", T.PROGRESS, 24).next_to(fast, DOWN, buff=0.15)
            self.play(FadeIn(exp), run_time=0.4)

        with self.voiceover("c1"):
            celeb = tag("Cricketer: 25 crore followers", T.FAILURE, 24).move_to(UP * 3.75)
            self.play(FadeOut(fast), FadeOut(exp), FadeOut(ready), ReplacementTransform(poster, celeb), run_time=0.6)
            self.play(LaggedStart(*[send(a, T.FAILURE, run_time=0.5) for a in fan for _ in range(3)], lag_ratio=0.05),
                      run_time=2.0)
            boom = tag("25 crore writes per post!", T.FAILURE, 26).move_to(DOWN * 0.6)
            self.play(FadeIn(boom), Wiggle(feeds), run_time=0.8)
        self.clear()


class Hybrid(Reel):
    def construct(self):
        h = heading("Real feeds: hybrid")
        feed = Cache("Your feed").scale(1.2).move_to(UP * 2.0)
        feed.label_side(DOWN, buff=0.12)
        normal = tag("Normal accounts: push", T.SUCCESS, 24).move_to(UP * 4.0 + LEFT * 1.7)
        celeb = tag("Celebrities: pull", T.PROGRESS, 24).move_to(UP * 4.0 + RIGHT * 1.9)
        a = Arrow(normal.get_bottom(), feed.body.get_left() + UP * 0.2, buff=0.1, color=T.SUCCESS, stroke_width=T.STROKE)
        b = Arrow(celeb.get_bottom(), feed.body.get_right() + UP * 0.2, buff=0.1, color=T.PROGRESS, stroke_width=T.STROKE)
        with self.voiceover("y1"):
            self.play(Write(h), FadeIn(feed), run_time=0.6)
            self.until(0.2)
            self.play(FadeIn(normal), GrowArrow(a), run_time=0.5)
            self.play(send(a, T.SUCCESS, run_time=0.6))
            self.until(0.45)
            self.play(FadeIn(celeb), GrowArrow(b), run_time=0.5)
            self.play(send(b, T.PROGRESS, run_time=0.6))
            merge = label("merged when you open the app", size=22, color=T.MUTED).move_to(UP * 0.5)
            self.play(FadeIn(merge), run_time=0.4)

        rank = Step("Ranking model", width=3.4, height=0.8, size=28, color=T.SUCCESS).move_to(DOWN * 0.7)
        with self.voiceover("r1"):
            self.play(FadeIn(rank), run_time=0.5)
            cards = VGroup(*[post_card(c, 0.6) for c in (T.FAILURE, T.SUCCESS, T.PROGRESS, T.NORMAL)])
            cards.arrange(RIGHT, buff=0.15).next_to(rank, DOWN, buff=0.25)
            self.play(FadeIn(cards), run_time=0.4)
            order = [1, 3, 0, 2]
            targets = [cards[i].get_center() for i in range(4)]
            self.play(*[cards[order[k]].animate.move_to(targets[k]) for k in range(4)], run_time=0.8)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Photos on a CDN", T.NORMAL), ("Push for normal users", T.SUCCESS),
                          ("Pull for celebrities", T.PROGRESS), ("Then rank", T.MUTED)],
                   "Swiggy / Zomato delivery matching", 28)
