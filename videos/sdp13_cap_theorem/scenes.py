"""System Design Playlist #13: CAP theorem (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Database, send, label, heading, bubble
from common.reel import Reel, big_text, tag

T.apply(vertical=True)


def city_db(name, pos):
    d = Database(None).scale(0.9).move_to(pos)
    d.name_label = label(name, size=26).next_to(d.body, DOWN, buff=0.12)
    d.add(d.name_label)
    return d


def two_cities(y=3.0):
    mum = city_db("Mumbai", UP * y + LEFT * 2.0)
    dli = city_db("Delhi", UP * y + RIGHT * 2.0)
    cable = Line(mum.body.get_right(), dli.body.get_left(), buff=0.15, color=T.SUCCESS, stroke_width=5)
    user = Client("Delhi user").scale(0.75).move_to(UP * (y - 2.6) + RIGHT * 2.0)
    user.label_side(LEFT)
    ask = Arrow(user.body.get_top(), dli.name_label.get_bottom(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE)
    g = VGroup(mum, dli, cable, user, ask)
    g.mum, g.dli, g.cable, g.user, g.ask = mum, dli, cable, user, ask
    return g


def cut(cable):
    mid = cable.get_center()
    return VGroup(Line(mid + UL * 0.25, mid + DR * 0.25), Line(mid + UR * 0.25, mid + DL * 0.25)).set_stroke(T.FAILURE, 6)


class Hook(Reel):
    def construct(self):
        g = two_cities()
        with self.voiceover("h1"):
            self.play(FadeIn(g.mum), FadeIn(g.dli), run_time=0.6)
            self.play(Create(g.cable), run_time=0.5)
            for _ in range(2):
                self.play(send(g.cable, T.SUCCESS, run_time=0.7), send(g.cable, T.SUCCESS, run_time=0.7, reverse=True))
        with self.voiceover("h2"):
            x = cut(g.cable)
            self.play(g.cable.animate.set_color(T.FAILURE), Create(x), run_time=0.6)
            self.until(0.35)  # "a user in Delhi"
            self.play(FadeIn(g.user), GrowArrow(g.ask), run_time=0.6)
            self.play(send(g.ask, T.NORMAL, run_time=0.7))
            self.until(0.75)
            q = big_text("What should Delhi do?", T.PROGRESS, 34).move_to(DOWN * 1.2)
            self.play(Write(q), run_time=0.7)
        self.clear()


class Letters(Reel):
    def construct(self):
        def letter(ch, word, color):
            big = Text(ch, font=T.FONT, font_size=110, color=color, weight="BOLD")
            w = Text(word, font=T.FONT, font_size=24, color=color, line_spacing=0.8).next_to(big, DOWN, buff=0.08)
            return VGroup(big, w)

        C = letter("C", "Consistency", T.NORMAL)
        A = letter("A", "Availability", T.SUCCESS)
        P = letter("P", "Partition\ntolerance", T.PROGRESS)
        row = VGroup(C, A, P).arrange(RIGHT, buff=0.5, aligned_edge=UP).move_to(UP * 3.4)
        desc = {
            "c1": tag("Every read sees the latest write", T.NORMAL, 24),
            "c2": tag("Every request gets an answer", T.SUCCESS, 24),
            "c3": tag("Survives a network split", T.PROGRESS, 24),
        }
        for d in desc.values():
            d.move_to(UP * 1.4)
        with self.voiceover("c1"):
            self.play(FadeIn(C, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(desc["c1"]), run_time=0.5)
        with self.voiceover("c2"):
            self.play(FadeIn(A, shift=UP * 0.2), FadeOut(desc["c1"]), run_time=0.5)
            self.play(FadeIn(desc["c2"]), run_time=0.5)
        with self.voiceover("c3"):
            self.play(FadeIn(P, shift=UP * 0.2), FadeOut(desc["c2"]), run_time=0.5)
            self.play(FadeIn(desc["c3"]), run_time=0.5)
        with self.voiceover("c4"):
            self.play(FadeOut(desc["c3"]), run_time=0.3)
            self.play(Circumscribe(P, color=T.PROGRESS), run_time=0.8)
            self.until(0.55)  # "the real choice is C or A"
            cor = big_text("C  or  A ?", T.FG, 48).move_to(UP * 1.1)
            self.play(P.animate.set_opacity(0.35), FadeIn(cor, scale=0.9), run_time=0.7)
            self.play(Indicate(C, color=T.NORMAL), Indicate(A, color=T.SUCCESS), run_time=0.8)
        self.clear()


class Choice(Reel):
    def construct(self):
        g = two_cities(y=2.9)
        x = cut(g.cable)
        g.cable.set_color(T.FAILURE)
        self.add(g, x)
        h = tag("Choose consistency (CP)", T.NORMAL, 28).move_to(UP * 4.5)
        with self.voiceover("p1"):
            self.play(FadeIn(h), run_time=0.4)
            self.play(send(g.ask, T.NORMAL, run_time=0.7))
            self.until(0.3)
            err = bubble("Error: try again later", T.FAILURE, size=24).move_to(DOWN * 0.9)
            self.play(send(g.ask, T.FAILURE, run_time=0.7, reverse=True), FadeIn(err), run_time=0.8)
            self.until(0.75)  # "banks choose this"
            bank = tag("Banks, payments", T.NORMAL, 26).next_to(err, DOWN, buff=0.2)
            self.play(FadeIn(bank), run_time=0.4)

        h2 = tag("Choose availability (AP)", T.SUCCESS, 28).move_to(UP * 4.5)
        with self.voiceover("p2"):
            self.play(ReplacementTransform(h, h2), FadeOut(err), FadeOut(bank), run_time=0.5)
            self.play(send(g.ask, T.NORMAL, run_time=0.6))
            ok = bubble("Likes: 1,203 (maybe old)", T.SUCCESS, size=24).move_to(DOWN * 0.9)
            self.play(send(g.ask, T.SUCCESS, run_time=0.6, reverse=True), FadeIn(ok), run_time=0.7)
            self.until(0.75)
            feeds = tag("Likes, views, feeds", T.SUCCESS, 26).next_to(ok, DOWN, buff=0.2)
            self.play(FadeIn(feeds), run_time=0.4)
        self.clear()


class Heal(Reel):
    def construct(self):
        g = two_cities(y=2.9)
        x = cut(g.cable)
        g.cable.set_color(T.FAILURE)
        self.add(g.mum, g.dli, g.cable, x)
        with self.voiceover("e1"):
            self.play(FadeOut(x), g.cable.animate.set_color(T.SUCCESS), run_time=0.6)
            self.play(send(g.cable, T.PROGRESS, run_time=0.8), send(g.cable, T.PROGRESS, run_time=0.8, reverse=True))
            self.play(send(g.cable, T.PROGRESS, run_time=0.8), send(g.cable, T.PROGRESS, run_time=0.8, reverse=True))
            self.until(0.7)  # "eventual consistency"
            ev = tag("Eventual consistency", T.SUCCESS, 30).move_to(UP * 0.6)
            self.play(FadeIn(ev, scale=0.9), run_time=0.5)
        with self.voiceover("e2"):
            note = tag("No split? You get both C and A", T.PROGRESS, 26).move_to(DOWN * 0.6)
            self.play(FadeIn(note, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Split? Pick C or A", T.PROGRESS), ("Money: consistency", T.NORMAL),
                          ("Feeds: availability", T.SUCCESS)],
                   "Consistent hashing", 14)
