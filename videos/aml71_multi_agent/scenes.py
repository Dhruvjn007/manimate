"""AI/ML Playlist #71: Multi-agent systems with LangGraph (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

CODE = """from langgraph.graph import StateGraph, END
from typing import TypedDict

class State(TypedDict):
    topic: str; notes: str; draft: str; approved: bool

g = StateGraph(State)
g.add_node("research", researcher)
g.add_node("write", writer)
g.add_node("review", reviewer)
g.set_entry_point("research")
g.add_edge("research", "write")
g.add_edge("write", "review")
g.add_conditional_edges("review",
    lambda s: END if s["approved"] else "write")
app = g.compile()
app.invoke({"topic": "UPI growth in 2025"})"""


def agent(name, color, y, x=-0.9):
    return Step(name, width=2.4, height=0.75, size=24, color=color).move_to(UP * y + RIGHT * x)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(71).move_to(UP * 4.9)
        one = agent("one agent", T.MUTED, 3.6)
        jobs = VGroup(*[tag(t, T.FAILURE, 22) for t in ("research", "write", "fact-check itself")]).arrange(RIGHT, buff=0.15).move_to(UP * 2.5)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(one), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(j) for j in jobs], lag_ratio=0.2), run_time=0.8)
            self.until(0.4)
            self.play(Wiggle(one), run_time=0.6)
            self.until(0.75)
            t = big_text("Split the job", T.SUCCESS, 44).move_to(UP * 1.2)
            self.play(Write(t), run_time=0.5)
        self.clear()


class Roles(MLReel):
    def construct(self):
        r = agent("Researcher", T.NORMAL, 4.0)
        w = agent("Writer", T.PROGRESS, 2.5)
        v = agent("Reviewer", T.SUCCESS, 1.0)
        a1 = Arrow(r.get_bottom(), w.get_top(), buff=0.06, color=T.MUTED, stroke_width=3)
        a2 = Arrow(w.get_bottom(), v.get_top(), buff=0.06, color=T.MUTED, stroke_width=3)
        notes = [label("search tools → facts", size=20, color=T.NORMAL).next_to(r, RIGHT, buff=0.2),
                 label("notes → draft", size=20, color=T.PROGRESS).next_to(w, RIGHT, buff=0.2),
                 label("checks vs sources", size=20, color=T.SUCCESS).next_to(v, RIGHT, buff=0.2)]
        for n in notes:
            n.shift(LEFT * max(0, n.get_right()[0] - 3.6))
        with self.voiceover("r1"):
            self.play(FadeIn(r), FadeIn(notes[0]), run_time=0.5)
            self.until(0.35)
            self.play(GrowArrow(a1), FadeIn(w), FadeIn(notes[1]), run_time=0.5)
            self.until(0.65)
            self.play(GrowArrow(a2), FadeIn(v), FadeIn(notes[2]), run_time=0.5)
        with self.voiceover("r2"):
            back = CurvedArrow(v.get_left() + LEFT * 0.05, w.get_left() + LEFT * 0.05, angle=-PI / 2, color=T.FAILURE)
            bl = label("comments", size=20, color=T.FAILURE).next_to(back, LEFT, buff=0.05)
            self.play(Create(back), FadeIn(bl), run_time=0.6)
            self.until(0.6)
            ok = tag("approved ✓", T.SUCCESS, 24).next_to(v, DOWN, buff=0.35)
            self.play(FadeIn(ok), run_time=0.4)
        self.clear()


class Patterns(MLReel):
    def construct(self):
        h = heading("Common patterns")
        sup = VGroup(tag("supervisor", T.PROGRESS, 22), VGroup(*[tag(x, T.NORMAL, 18) for x in ("A", "B", "C")]).arrange(RIGHT, buff=0.15))
        sup.arrange(DOWN, buff=0.3)
        pipe = VGroup(*[tag(x, T.NORMAL, 18) for x in ("A", "B", "C")]).arrange(RIGHT, buff=0.35)
        crit = VGroup(tag("writer", T.PROGRESS, 18), tag("critic", T.SUCCESS, 18)).arrange(RIGHT, buff=0.6)
        cols = VGroup(VGroup(sup, label("supervisor", size=20, color=T.MUTED)).arrange(DOWN, buff=0.2),
                      VGroup(pipe, label("pipeline", size=20, color=T.MUTED)).arrange(DOWN, buff=0.2),
                      VGroup(crit, label("critique loop", size=20, color=T.MUTED)).arrange(DOWN, buff=0.2))
        cols.arrange(DOWN, buff=0.35).move_to(UP * 2.1)
        with self.voiceover("p1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.1, 0.45, 0.7)):
                self.until(f)
                self.play(FadeIn(cols[i], shift=UP * 0.1), run_time=0.45)
        self.clear()


class Graph(MLReel):
    def construct(self):
        h = heading("LangGraph")
        nodes = VGroup(*[Circle(radius=0.5, stroke_color=c, stroke_width=3, fill_color=c, fill_opacity=0.2) for c in
                         (T.NORMAL, T.PROGRESS, T.SUCCESS)])
        nodes.arrange(RIGHT, buff=1.0).move_to(UP * 3.2)
        names = VGroup(*[label(n, size=16, color=c).move_to(nd) for n, c, nd in zip(("research", "write", "review"),
                                                                                    (T.NORMAL, T.PROGRESS, T.SUCCESS), nodes)])
        edges = VGroup(Arrow(nodes[0].get_right(), nodes[1].get_left(), buff=0.05, color=T.MUTED, stroke_width=3),
                       Arrow(nodes[1].get_right(), nodes[2].get_left(), buff=0.05, color=T.MUTED, stroke_width=3))
        state = VGroup(mono_tag("state: topic · notes · draft · approved", T.MUTED, 18)).move_to(UP * 1.9)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(nodes), FadeIn(names), run_time=0.7)
            self.until(0.3)
            self.play(*[GrowArrow(e) for e in edges], run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(state), run_time=0.4)
        back = CurvedArrow(nodes[2].get_bottom(), nodes[1].get_bottom(), angle=-PI / 1.6, color=T.FAILURE)
        endt = tag("END", T.SUCCESS, 22).next_to(nodes[2], UP, buff=0.3)
        with self.voiceover("l2"):
            self.play(state.animate.shift(DOWN * 1.0), run_time=0.3)
            self.play(Create(back), run_time=0.6)
            bl = label("not approved", size=18, color=T.FAILURE).next_to(back, DOWN, buff=0.05)
            self.play(FadeIn(bl), FadeIn(endt), run_time=0.4)
            self.until(0.6)
            extra = VGroup(tag("checkpoints", T.NORMAL, 22), tag("human approval", T.PROGRESS, 22)).arrange(RIGHT, buff=0.2)
            extra.move_to(DOWN * 0.3)
            self.play(FadeIn(extra), run_time=0.4)
        self.clear()


class Code(MLReel):
    def construct(self):
        code = CodeBlock(CODE, size=15, title="newsroom.py")
        code.shift(UP * (4.8 - code.get_top()[1]))
        with self.voiceover("c1"):
            self.play(FadeIn(code), run_time=0.6)
            for idx, f in (([3, 4], 0.1), ([6, 7, 8, 9], 0.3), ([10, 11, 12], 0.5), ([13, 14], 0.7), ([15, 16], 0.85)):
                self.until(f)
                self.play(code.focus(idx, T.SUCCESS if f > 0.8 else T.PROGRESS), run_time=0.3)
        self.clear()


class Trade(MLReel):
    def construct(self):
        h = heading("A warning")
        c = VGroup(tag("more agents = more calls", T.FAILURE, 26), tag("more cost, more delay", T.FAILURE, 26)).arrange(DOWN, buff=0.18)
        c.move_to(UP * 3.5)
        tip = tag("start with one agent; split when it struggles", T.SUCCESS, 22).move_to(UP * 1.9)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(c), run_time=0.7)
            self.until(0.55)
            self.play(FadeIn(tip), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Clear roles per agent", T.NORMAL), ("Graph of nodes + edges", T.PROGRESS),
                          ("Shared state", T.SUCCESS), ("Conditional edges = loops", T.FAILURE)],
                   "o2", "When is one agent with good tools\nbetter than a team of agents?",
                   "MCP: the Model Context Protocol", 72)
