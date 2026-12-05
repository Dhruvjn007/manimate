"""AI/ML Playlist #01: What is ML? Supervised vs unsupervised vs reinforcement (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import Table, big_text, tag
from common.ml import MLReel, CodeBlock, plot_axes, scatter, blobs, grid_world, series_badge

T.apply(vertical=True)


def email(text, color=T.NORMAL):
    t = Text(text, font=T.FONT, font_size=28, color=T.FG)
    box = RoundedRectangle(width=t.width + 0.8, height=0.85, corner_radius=0.12, stroke_color=color,
                           stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    return VGroup(box, t.move_to(box))


class Hook(MLReel):
    def construct(self):
        badge = series_badge(1).move_to(UP * 4.9)
        code = CodeBlock('if "free money" in mail:\n    block()\nif "lottery" in mail:\n    block()',
                         size=26, width=6.6, title="rules.py").move_to(UP * 3.2)
        m1 = email("FREE MONEY!!", T.NORMAL).move_to(UP * 0.9)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(code.frame), FadeIn(code.title), run_time=0.5)
            self.play(FadeIn(m1, shift=DOWN * 0.2), run_time=0.4)
            self.play(Write(code.lines[:2]), run_time=0.8)
            self.play(m1[0].animate.set_stroke(T.SUCCESS), FadeIn(tag("blocked", T.SUCCESS, 24).next_to(m1, DOWN, buff=0.15)),
                      run_time=0.5)
            self.until(0.6)
            self.play(Write(code.lines[2:]), run_time=0.8)
        m2 = email("fr33 m0ney!!", T.NORMAL).move_to(DOWN * 0.6)
        with self.voiceover("h2"):
            self.play(FadeIn(m2, shift=DOWN * 0.2), run_time=0.5)
            self.until(0.4)
            miss = tag("slipped through", T.FAILURE, 24).next_to(m2, DOWN, buff=0.15)
            self.play(m2[0].animate.set_stroke(T.FAILURE), FadeIn(miss), Wiggle(code), run_time=0.8)
        self.clear()
        with self.voiceover("h3"):
            ex = VGroup(*[email(t, c) for t, c in (("spam", T.FAILURE), ("not spam", T.SUCCESS), ("spam", T.FAILURE))])
            ex.arrange(DOWN, buff=0.2).move_to(UP * 3.3)
            self.play(LaggedStart(*[FadeIn(e, shift=RIGHT * 0.2) for e in ex], lag_ratio=0.25), run_time=1.0)
            self.until(0.55)
            q = big_text("Machine Learning", T.SUCCESS, 46).move_to(UP * 0.9)
            sub = label("learn the rules from examples", size=28, color=T.MUTED).next_to(q, DOWN, buff=0.2)
            self.play(Write(q), FadeIn(sub), run_time=0.8)
        self.clear()


def flow(ins, mid, out, mid_color, out_color, y):
    a = VGroup(*[Step(t, width=2.1, height=0.8, size=26) for t in ins]).arrange(DOWN, buff=0.15)
    m = Step(mid, width=2.1, height=1.0, size=26, color=mid_color)
    o = Step(out, width=2.1, height=1.0, size=26, color=out_color)
    g = VGroup(a, m, o).arrange(RIGHT, buff=0.42).move_to(UP * y)
    ar = VGroup(Arrow(a.get_right(), m.get_left(), buff=0.08, color=T.MUTED, stroke_width=T.STROKE),
                Arrow(m.get_right(), o.get_left(), buff=0.08, color=T.MUTED, stroke_width=T.STROKE))
    return g, ar


class Idea(MLReel):
    def construct(self):
        t1 = label("Normal programming", size=28, color=T.NORMAL).move_to(UP * 4.6)
        g1, a1 = flow(("Rules", "Data"), "Program", "Answers", T.NORMAL, T.NORMAL, 3.3)
        with self.voiceover("i1"):
            self.play(FadeIn(t1), FadeIn(g1[0]), run_time=0.5)
            self.play(GrowArrow(a1[0]), FadeIn(g1[1]), run_time=0.5)
            self.until(0.6)
            self.play(GrowArrow(a1[1]), FadeIn(g1[2]), run_time=0.5)
        t2 = label("Machine learning", size=28, color=T.SUCCESS).move_to(UP * 1.6)
        g2, a2 = flow(("Data", "Answers"), "Learning", "Rules", T.PROGRESS, T.SUCCESS, 0.3)
        with self.voiceover("i2"):
            self.play(FadeIn(t2), FadeIn(g2[0]), run_time=0.5)
            self.play(GrowArrow(a2[0]), FadeIn(g2[1]), run_time=0.5)
            self.until(0.4)
            self.play(GrowArrow(a2[1]), FadeIn(g2[2]), run_time=0.5)
            self.until(0.75)
            model = tag("= the model", T.SUCCESS, 26).next_to(g2[2], DOWN, buff=0.2)
            if model.get_right()[0] > 3.6:
                model.shift(LEFT * (model.get_right()[0] - 3.5))
            self.play(FadeIn(model, shift=UP * 0.1), Indicate(g2[2]), run_time=0.7)
        self.clear()


SPAM = [(6.5, 7.5), (7.5, 6.0), (8.2, 8.0), (6.0, 8.6), (8.6, 6.8), (7.2, 8.9), (5.6, 6.9)]
HAM = [(1.5, 2.0), (2.6, 3.4), (1.2, 4.0), (3.4, 1.4), (2.2, 5.2), (4.2, 2.6), (3.6, 4.4)]


class Supervised(MLReel):
    def construct(self):
        h = heading("1. Supervised")
        ax = plot_axes(x_label="links in email", y_label="CAPS words", width=6.0, height=4.4).move_to(UP * 2.2)
        red, green = scatter(ax, SPAM, T.FAILURE, 0.1), scatter(ax, HAM, T.SUCCESS, 0.1)
        leg = VGroup(tag("spam", T.FAILURE, 22), tag("not spam", T.SUCCESS, 22), tag("- - boundary", T.PROGRESS, 22))
        leg.arrange(RIGHT, buff=0.25).move_to(DOWN * 0.8)
        with self.voiceover("s1"):
            self.play(Write(h), Create(ax), run_time=0.8)
            self.until(0.45)
            self.play(FadeIn(leg[:2]), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in red], lag_ratio=0.1), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in green], lag_ratio=0.1), run_time=0.8)
        line = DashedLine(ax.c2p(1.0, 9.5), ax.c2p(9.5, 1.0), color=T.PROGRESS, stroke_width=4)
        with self.voiceover("s2"):
            self.play(Create(line), run_time=1.2)
            self.play(FadeIn(leg[2]), run_time=0.4)
        with self.voiceover("s3"):
            new = Dot(ax.c2p(7.0, 5.4), radius=0.14, color=T.FG)
            q = label("new email: ?", size=24).next_to(new, RIGHT, buff=0.12)
            self.play(FadeIn(new, scale=0.4), FadeIn(q), run_time=0.5)
            self.until(0.35)
            self.play(new.animate.set_color(T.FAILURE), Transform(q, label("spam", size=24, color=T.FAILURE)
                                                                  .next_to(new, RIGHT, buff=0.12)), run_time=0.6)
            self.until(0.6)
            uses = VGroup(tag("Spam filters", T.NORMAL, 22), tag("House prices", T.NORMAL, 22)).arrange(RIGHT, buff=0.25)
            uses.move_to(DOWN * 1.5)
            self.play(FadeIn(uses, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Unsupervised(MLReel):
    def construct(self):
        h = heading("2. Unsupervised")
        ax = plot_axes(x_label="avg order value", y_label="orders / month", width=6.0, height=4.4).move_to(UP * 2.2)
        groups = blobs([(2.2, 2.2), (7.5, 2.6), (5.0, 7.6)], n=9, spread=0.4, seed=3)
        dots = [scatter(ax, g, T.MUTED, 0.09) for g in groups]
        with self.voiceover("u1"):
            self.play(Write(h), Create(ax), run_time=0.8)
            self.until(0.35)
            nol = tag("no labels", T.MUTED, 24).move_to(DOWN * 0.8)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for g in dots for d in g], lag_ratio=0.03),
                      FadeIn(nol), run_time=1.2)
        names = [("Bargain hunters", T.SUCCESS), ("Gadget lovers", T.NORMAL), ("Festival buyers", T.PROGRESS)]
        with self.voiceover("u2"):
            self.play(FadeOut(nol), run_time=0.2)
            rings = VGroup()
            for g, (_, c) in zip(dots, names):
                self.play(g.animate.set_color(c), run_time=0.4)
                rings.add(SurroundingRectangle(g, color=c, buff=0.12, corner_radius=0.2, stroke_width=2))
            self.play(Create(rings), run_time=0.6)
            tags = VGroup(*[tag(n, c, 22) for n, c in names]).arrange(RIGHT, buff=0.15)
            tags.scale_to_fit_width(min(tags.width, 7.0)).move_to(DOWN * 1.0)
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.1) for t in tags], lag_ratio=0.3), run_time=0.9)
        self.clear()


class Reinforcement(MLReel):
    def construct(self):
        h = heading("3. Reinforcement")
        g = grid_world(4, 5, size=0.95).move_to(UP * 2.3)
        walls = [(1, 1), (1, 3), (2, 1), (3, 3)]
        for r, c in walls:
            g.cell(r, c).set_fill(T.FAILURE, opacity=0.45).set_stroke(T.FAILURE)
        goal = Star(5, outer_radius=0.32, color=T.PROGRESS, fill_opacity=1).move_to(g.cell(3, 4))
        agent = Dot(g.cell(0, 0).get_center(), radius=0.2, color=T.NORMAL)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(g), run_time=0.7)
            self.until(0.45)
            self.play(FadeIn(agent, scale=0.5), FadeIn(goal), run_time=0.5)
            loop = VGroup(tag("action", T.NORMAL, 22), tag("reward", T.PROGRESS, 22)).arrange(RIGHT, buff=0.9)
            loop.move_to(DOWN * 0.15)
            arr = VGroup(CurvedArrow(loop[0].get_top(), loop[1].get_top(), angle=-PI / 2, color=T.MUTED),
                         CurvedArrow(loop[1].get_bottom(), loop[0].get_bottom(), angle=-PI / 2, color=T.MUTED))
            self.play(FadeIn(loop), Create(arr), run_time=0.7)

        def pop(txt, color, at):
            t = label(txt, size=32, color=color).move_to(at + UP * 0.5)
            return Succession(FadeIn(t, shift=UP * 0.2, run_time=0.3), FadeOut(t, shift=UP * 0.3, run_time=0.5))

        with self.voiceover("r2"):
            self.play(agent.animate.move_to(g.cell(1, 0)), run_time=0.3)
            self.play(agent.animate.move_to(g.cell(1, 1)), run_time=0.3)
            self.play(pop("-1", T.FAILURE, g.cell(1, 1).get_center()), agent.animate.set_color(T.FAILURE), run_time=0.8)
            self.play(agent.animate.move_to(g.cell(0, 0)).set_color(T.NORMAL), run_time=0.4)
            self.until(0.3)
            path = [(0, 1), (0, 2), (1, 2), (2, 2), (2, 3), (2, 4), (3, 4)]
            for rc in path:
                self.play(agent.animate.move_to(g.cell(*rc)), run_time=0.22)
            self.play(pop("+10", T.SUCCESS, g.cell(3, 4).get_center()), run_time=0.8)
            self.until(0.75)
            pts = [g.cell(0, 0).get_center()] + [g.cell(*rc).get_center() for rc in path]
            best = VMobject(color=T.SUCCESS, stroke_width=5).set_points_as_corners(pts)
            self.play(Create(best), run_time=0.8)
        with self.voiceover("r3"):
            uses = VGroup(*[tag(t, T.PROGRESS, 24) for t in ("Chess", "Go", "ChatGPT tuning")]).arrange(RIGHT, buff=0.2)
            uses.move_to(DOWN * 1.65)
            self.play(LaggedStart(*[FadeIn(u, shift=UP * 0.2) for u in uses], lag_ratio=0.3), run_time=0.9)
        self.clear()


class Compare(MLReel):
    def construct(self):
        h = heading("In one line each")
        tb = Table(["type", "learns from", "example"],
                   [["Supervised", "answers", "spam filter"], ["Unsupervised", "patterns", "shopper groups"],
                    ["Reinforcement", "rewards", "chess AI"]], col_w=[2.5, 2.1, 2.6], row_h=0.95, size=28)
        tb.move_to(UP * 2.4)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(tb.rows[0]), run_time=0.6)
            for i, (frac, c) in enumerate(zip((0.2, 0.5, 0.75), (T.SUCCESS, T.PROGRESS, T.FAILURE))):
                self.until(frac)
                self.play(FadeIn(tb.rows[i + 1], shift=UP * 0.1), run_time=0.4)
                self.play(tb.highlight(i + 1, c, 0.2), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Learns rules from data", T.NORMAL), ("Supervised: labels", T.SUCCESS),
                          ("Unsupervised: patterns", T.PROGRESS), ("Reinforcement: rewards", T.FAILURE)],
                   "o2", "YouTube groups similar videos,\nwith no labels. Which type?",
                   "Linear regression from scratch", 2)
