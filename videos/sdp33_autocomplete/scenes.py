"""System Design Playlist #33: Design Google Search autocomplete (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, Cache, Step, send, label, heading, text_panel
from common.reel import Reel, varrow, big_text, tag

T.apply(vertical=True)


def node(ch, color=T.NORMAL, r=0.32):
    c = Circle(radius=r, stroke_color=color, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    return VGroup(c, label(ch, size=28, color=T.FG).move_to(c))


def edge(a, b):
    return Line(a.get_center(), b.get_center(), buff=0.34, color=T.MUTED, stroke_width=2.5)


def search_box(text):
    t = Text(text, font=T.FONT, font_size=34, color=T.FG)
    box = RoundedRectangle(width=5.6, height=0.9, corner_radius=0.45, stroke_color=T.NORMAL, stroke_width=T.STROKE,
                           fill_color=T.PANEL, fill_opacity=1)
    t.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.4)
    return VGroup(box, t)


SUGG = ["ipl score", "ipl schedule", "ipl auction"]


class Hook(Reel):
    def construct(self):
        box = search_box("ipl").move_to(UP * 4.0)
        sug = VGroup(*[label(s, size=28) for s in SUGG]).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        panel = RoundedRectangle(width=5.6, height=sug.height + 0.5, corner_radius=0.15, stroke_color=T.MUTED,
                                 stroke_width=1.5, fill_color=T.PANEL, fill_opacity=1)
        panel.next_to(box, DOWN, buff=0.1)
        sug.move_to(panel).align_to(panel, LEFT).shift(RIGHT * 0.4)
        with self.voiceover("h1"):
            self.play(FadeIn(box[0]), run_time=0.4)
            self.play(AddTextLetterByLetter(box[1]), run_time=0.8)
            self.until(0.35)
            self.play(FadeIn(panel), LaggedStart(*[FadeIn(s) for s in sug], lag_ratio=0.3), run_time=1.0)
            self.until(0.8)
            q = big_text("So fast. How?", T.PROGRESS, 36).move_to(DOWN * 0.6)
            self.play(Write(q), run_time=0.6)
        self.clear()


class Reqs(Reel):
    def construct(self):
        h = heading("Requirements")
        reqs = VGroup(*[tag(t, c, 26) for t, c in (("Top 5 suggestions per prefix", T.NORMAL),
                                                  ("< 100 ms", T.SUCCESS), ("On every keystroke", T.PROGRESS),
                                                  ("From billions of searches", T.MUTED))])
        reqs.arrange(DOWN, buff=0.25).move_to(UP * 2.6)
        with self.voiceover("q1"):
            self.play(Write(h), run_time=0.5)
            for i, frac in enumerate((0.1, 0.4, 0.55, 0.75)):
                self.until(frac)
                self.play(FadeIn(reqs[i], shift=UP * 0.2), run_time=0.4)
        self.clear()


class Trie(Reel):
    def construct(self):
        root = node("·", T.MUTED).move_to(UP * 4.3)
        i = node("i").move_to(UP * 3.2 + LEFT * 0.8)
        a = node("a").move_to(UP * 3.2 + RIGHT * 1.6)
        p = node("p").move_to(UP * 2.1 + LEFT * 0.8)
        n_ = node("n").move_to(UP * 2.1 + LEFT * 2.3)
        l = node("l").move_to(UP * 1.0 + LEFT * 0.8)
        words = VGroup(*[tag(w, T.SUCCESS, 22) for w in SUGG]).arrange(RIGHT, buff=0.15).move_to(DOWN * 0.35)
        if words.width > 7.0:
            words.scale_to_fit_width(7.0)
        edges = VGroup(edge(root, i), edge(root, a), edge(i, p), edge(i, n_), edge(p, l))
        leaf_lines = VGroup(*[Line(l.get_bottom(), w.get_top(), buff=0.05, color=T.MUTED, stroke_width=2) for w in words])
        with self.voiceover("t1"):
            self.play(FadeIn(root), run_time=0.3)
            self.play(Create(edges[:2]), FadeIn(i), FadeIn(a), run_time=0.6)
            self.play(Create(edges[2:4]), FadeIn(p), FadeIn(n_), run_time=0.6)
            self.play(Create(edges[4]), FadeIn(l), run_time=0.5)
            self.until(0.6)
            self.play(Create(leaf_lines), FadeIn(words), run_time=0.7)

        with self.voiceover("t2"):
            for nd in (i, p, l):
                self.play(nd[0].animate.set_stroke(T.PROGRESS).set_fill(T.PROGRESS, opacity=0.3), run_time=0.4)
            self.until(0.55)
            sub = SurroundingRectangle(VGroup(l, words), color=T.SUCCESS, buff=0.15, corner_radius=0.1)
            self.play(Create(sub), run_time=0.6)

        top5 = text_panel([("top 5 at 'ipl':", T.PROGRESS), ("score · schedule · auction", T.SUCCESS)],
                          size=20, width=3.5).move_to(UP * 1.7 + RIGHT * 1.8)
        with self.voiceover("t3"):
            slow = tag("search whole subtree: too slow", T.FAILURE, 22).move_to(DOWN * 1.4)
            self.play(FadeIn(slow), run_time=0.5)
            self.until(0.4)  # "each node stores its top five"
            self.play(FadeOut(sub), FadeIn(top5, shift=LEFT * 0.2), run_time=0.6)
            fast = tag("one walk + one read", T.SUCCESS, 24).move_to(DOWN * 1.4)
            self.play(ReplacementTransform(slow, fast), run_time=0.5)
        self.clear()


class Data(Reel):
    def construct(self):
        h = heading("Where rankings come from")
        logs = Database(None).scale(0.7).move_to(UP * 3.3 + LEFT * 2.2)
        logs.add(label("Search logs", size=22).next_to(logs.body, DOWN, buff=0.1))
        count = Step("Count popular queries", width=3.2, height=0.75, size=22, color=T.PROGRESS).move_to(UP * 3.3 + RIGHT * 1.2)
        build = Step("Rebuild trie", width=2.6, height=0.75, size=24, color=T.SUCCESS).move_to(UP * 1.5 + RIGHT * 1.2)
        a1 = Arrow(logs.body.get_right(), count.get_left(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE)
        a2 = varrow(count, build, start=count.get_bottom(), end=build.get_top())
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(logs), run_time=0.6)
            self.play(GrowArrow(a1), FadeIn(count), run_time=0.5)
            self.play(send(a1, T.PROGRESS, run_time=0.6))
            self.until(0.5)
            self.play(GrowArrow(a2), FadeIn(build), run_time=0.5)
            every = label("every few hours", size=22, color=T.MUTED).next_to(build, DOWN, buff=0.12)
            self.play(FadeIn(every), run_time=0.3)
            self.until(0.75)
            trend = tag("trending: boosted", T.FAILURE, 24).move_to(UP * 0.0)
            self.play(FadeIn(trend), run_time=0.4)
        self.clear()


class Serve(Reel):
    def construct(self):
        user = Client("Browser cache").scale(0.8).move_to(UP * 4.2)
        user.label_side(RIGHT)
        shards = VGroup(*[VGroup(Server(None).scale(0.6), tag(r, T.NORMAL, 20)).arrange(DOWN, buff=0.08)
                          for r in ("a – h", "i – p", "q – z")]).arrange(RIGHT, buff=0.5).move_to(UP * 1.9)
        mem = label("tries in memory, replicated", size=22, color=T.MUTED).next_to(shards, DOWN, buff=0.15)
        a = varrow(user, shards[1], start=user.body.get_bottom(), end=shards[1].get_top())
        with self.voiceover("s1"):
            self.play(FadeIn(shards), FadeIn(mem), run_time=0.7)
            self.until(0.4)
            self.play(FadeIn(user), GrowArrow(a), run_time=0.5)
            self.play(send(a, T.NORMAL, run_time=0.5))
            self.play(send(a, T.SUCCESS, run_time=0.5, reverse=True), Indicate(shards[1]))

        keys = VGroup(*[tag(ch, T.MUTED, 26) for ch in "i p l".split()]).arrange(RIGHT, buff=0.3).move_to(DOWN * 0.6)
        with self.voiceover("s2"):
            for k in keys:
                self.play(FadeIn(k, shift=UP * 0.1), run_time=0.2)
            wait = tag("pause ~50 ms → 1 request, not 3", T.SUCCESS, 22).move_to(DOWN * 1.4)
            self.play(FadeIn(wait), send(a, T.NORMAL, run_time=0.6))
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Trie of prefixes", T.NORMAL), ("Top 5 stored at each node", T.SUCCESS),
                          ("Rebuilt from search logs", T.PROGRESS), ("In memory, sharded, cached", T.MUTED)],
                   "Finale: a ChatGPT-like system", 34)
