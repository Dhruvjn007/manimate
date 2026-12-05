"""AI/ML Playlist #70: AI agents: ReAct loop, planning, memory (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def trace_line(kind, text, color):
    k = mono_tag(kind, color, 18)
    t = label(text, size=20)
    g = VGroup(k, t).arrange(RIGHT, buff=0.15)
    if g.width > 7.1:
        g.scale_to_fit_width(7.1)
    return g


class Hook(MLReel):
    def construct(self):
        badge = series_badge(70).move_to(UP * 4.9)
        task = VGroup(label("Plan a 3-day Goa trip under ₹15,000,", size=24), label("book the cheapest train,", size=24),
                      label("add it to my calendar.", size=24)).arrange(DOWN, buff=0.08).move_to(UP * 3.7)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(task), run_time=0.6)
            self.until(0.3)
            steps = tag("≈ 12 steps", T.PROGRESS, 26).move_to(UP * 2.4)
            self.play(FadeIn(steps), run_time=0.4)
            self.until(0.6)
            t = big_text("AI agent", T.SUCCESS, 48).move_to(UP * 1.2)
            s = label("LLM in a loop, with tools", size=26, color=T.MUTED).next_to(t, DOWN, buff=0.15)
            self.play(Write(t), FadeIn(s), run_time=0.7)
        self.clear()


class ReAct(MLReel):
    def construct(self):
        h = heading("ReAct: reason + act")
        lines = [trace_line("Thought", "I need train prices first.", T.NORMAL),
                 trace_line("Action", "search_trains(\"Delhi\", \"Goa\")", T.PROGRESS),
                 trace_line("Observation", "Sleeper ₹1,450 · 3AC ₹3,800", T.SUCCESS),
                 trace_line("Thought", "Sleeper fits. Now hotels.", T.NORMAL),
                 trace_line("Action", "search_hotels(\"Goa\", max=2500)", T.PROGRESS),
                 trace_line("Observation", "Calangute stay ₹2,200/night", T.SUCCESS),
                 trace_line("Final", "Plan total: ₹13,900 ✓", T.FAILURE)]
        g = VGroup(*lines).arrange(DOWN, buff=0.18, aligned_edge=LEFT).move_to(UP * 2.0)
        with self.voiceover("r1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.5)
            self.play(FadeIn(lines[0], shift=RIGHT * 0.1), run_time=0.4)
        with self.voiceover("r2"):
            self.play(FadeIn(lines[1], shift=RIGHT * 0.1), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(lines[2], shift=RIGHT * 0.1), run_time=0.4)
        with self.voiceover("r3"):
            for i, f in zip((3, 4, 5, 6), (0.05, 0.25, 0.45, 0.75)):
                self.until(f)
                self.play(FadeIn(lines[i], shift=RIGHT * 0.1), run_time=0.35)
            loop = CurvedArrow(lines[2].get_left() + LEFT * 0.15, lines[0].get_left() + LEFT * 0.15, angle=-PI / 2, color=T.MUTED)
            self.play(Create(loop), run_time=0.4)
        self.clear()


class Plan(MLReel):
    def construct(self):
        h = heading("Planning")
        goal = tag("Goa trip under ₹15,000", T.NORMAL, 26).move_to(UP * 4.0)
        subs = VGroup(*[Step(t, width=1.6, height=0.6, size=18, color=T.SUCCESS) for t in ("transport", "stay", "budget", "calendar")])
        subs.arrange(RIGHT, buff=0.15).move_to(UP * 2.6)
        arrs = VGroup(*[Arrow(goal.get_bottom(), s.get_top(), buff=0.08, color=T.MUTED, stroke_width=2) for s in subs])
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(goal), run_time=0.5)
            self.until(0.2)
            self.play(*[GrowArrow(a) for a in arrs], LaggedStart(*[FadeIn(s) for s in subs], lag_ratio=0.15), run_time=0.9)
            self.until(0.6)
            self.play(subs[0].animate.set_color(T.FAILURE), run_time=0.3)
            so = label("sold out → replan: next train", size=22, color=T.FAILURE).move_to(UP * 1.5)
            self.play(FadeIn(so), run_time=0.3)
            self.play(subs[0].animate.set_color(T.SUCCESS), run_time=0.3)
        self.clear()


class Memory(MLReel):
    def construct(self):
        h = heading("Memory")
        ctx = RoundedRectangle(width=3.0, height=2.2, corner_radius=0.15, stroke_color=T.NORMAL, stroke_width=3).move_to(UP * 2.9 + LEFT * 1.8)
        ctxl = VGroup(label("short-term", size=24, color=T.NORMAL), label("context window", size=20, color=T.MUTED),
                      label("chat + scratchpad", size=20, color=T.MUTED)).arrange(DOWN, buff=0.08).move_to(ctx)
        with self.voiceover("m1"):
            self.play(Write(h), Create(ctx), FadeIn(ctxl), run_time=0.7)
            self.until(0.6)
            s = tag("too long → summarise", T.PROGRESS, 22).next_to(ctx, DOWN, buff=0.2)
            self.play(FadeIn(s), run_time=0.3)
        db = Database("long-term").scale(0.8).move_to(UP * 2.9 + RIGHT * 1.9)
        facts = VGroup(tag("prefers window seat", T.SUCCESS, 18), tag("vegetarian", T.SUCCESS, 18)).arrange(DOWN, buff=0.1)
        facts.next_to(db, DOWN, buff=0.2)
        with self.voiceover("m2"):
            self.play(FadeIn(db), run_time=0.4)
            self.until(0.35)
            self.play(FadeIn(facts), run_time=0.5)
            self.until(0.7)
            r = Arrow(db.get_left(), ctx.get_right(), buff=0.15, color=T.SUCCESS, stroke_width=3)
            rl = label("retrieve", size=20, color=T.SUCCESS).next_to(r, UP, buff=0.05)
            self.play(GrowArrow(r), FadeIn(rl), run_time=0.5)
        self.clear()


class Risks(MLReel):
    def construct(self):
        h = heading("Risks + guardrails")
        risks = VGroup(*[tag(t, T.FAILURE, 22) for t in ("infinite loops", "runaway costs", "errors compound", "prompt injection from web pages")])
        risks.arrange(DOWN, buff=0.15).move_to(UP * 3.0)
        guards = VGroup(*[tag(t, T.SUCCESS, 22) for t in ("step limits", "sandboxed tools", "human approval for payments")])
        guards.arrange(DOWN, buff=0.15).move_to(UP * 0.5)
        with self.voiceover("x1"):
            self.play(Write(h), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in risks], lag_ratio=0.3), run_time=1.4)
            self.until(0.65)
            self.play(LaggedStart(*[FadeIn(g, shift=UP * 0.1) for g in guards], lag_ratio=0.3), run_time=1.0)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Thought → action → observation", T.NORMAL), ("Plan + replan", T.SUCCESS),
                          ("Short + long-term memory", T.PROGRESS), ("Guardrails", T.FAILURE)],
                   "o2", "Each agent step is 95% reliable. What's the\nchance a 10-step task fully succeeds?",
                   "Multi-agent systems with LangGraph", 71)
