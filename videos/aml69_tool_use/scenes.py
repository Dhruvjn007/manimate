"""AI/ML Playlist #69: Function calling and tool use (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

TOOL = """tools = [{
    "name": "get_train_status",
    "description": "Live running status of an Indian Railways train",
    "input_schema": {"type": "object",
                     "properties": {"train_no": {"type": "string"}},
                     "required": ["train_no"]},
}]
msg = client.messages.create(model="claude-sonnet-5-5",
          max_tokens=500, tools=tools, messages=messages)"""

LOOP = """if msg.stop_reason == "tool_use":
    call = next(b for b in msg.content if b.type == "tool_use")
    result = get_train_status(**call.input)
    messages += [{"role": "assistant", "content": msg.content},
                 {"role": "user", "content": [{"type": "tool_result",
                   "tool_use_id": call.id, "content": result}]}]
    msg = client.messages.create(..., messages=messages)"""


class Hook(MLReel):
    def construct(self):
        badge = series_badge(69).move_to(UP * 4.9)
        q = tag("Is train 12951 running late right now?", T.NORMAL, 24).move_to(UP * 4.0)
        frozen = tag("knowledge frozen at training time", T.FAILURE, 22).move_to(UP * 3.0)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(q), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(frozen), run_time=0.4)
            self.until(0.75)
            t = big_text("Give it tools", T.SUCCESS, 44).move_to(UP * 1.6)
            self.play(Write(t), run_time=0.5)
        self.clear()


class Define(MLReel):
    def construct(self):
        h = heading("Describe your tools")
        card = VGroup(mono_tag("name: get_train_status", T.SUCCESS, 20), mono_tag("description: live running status", T.NORMAL, 20),
                      mono_tag("input: { train_no: string }", T.PROGRESS, 20)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        frame = SurroundingRectangle(card, color=T.MUTED, buff=0.2, corner_radius=0.12)
        VGroup(frame, card).move_to(UP * 3.0)
        with self.voiceover("d1"):
            self.play(Write(h), Create(frame), run_time=0.5)
            for i, f in enumerate((0.25, 0.4, 0.6)):
                self.until(f)
                self.play(FadeIn(card[i], shift=RIGHT * 0.1), run_time=0.35)
        self.clear()


class Loop(MLReel):
    def construct(self):
        user = tag("user question", T.NORMAL, 22).move_to(UP * 4.5)
        llm = Step("LLM", width=1.6, height=0.7, size=26, color=T.SUCCESS).move_to(UP * 3.3)
        call = mono_tag('tool_use: get_train_status("12951")', T.PROGRESS, 18).move_to(UP * 2.1)
        code = Step("your code", width=2.0, height=0.6, size=22, color=T.NORMAL).move_to(UP * 0.9 + LEFT * 1.6)
        api = Step("railway API", width=2.0, height=0.6, size=22, color=T.MUTED).move_to(UP * 0.9 + RIGHT * 1.6)
        res = mono_tag('tool_result: {"delay": "40 min"}', T.PROGRESS, 18).move_to(DOWN * 0.2)
        ans = tag("Running 40 min late, due at Mumbai Central 8:50", T.SUCCESS, 18).move_to(DOWN * 1.3)
        with self.voiceover("l1"):
            self.play(FadeIn(user), run_time=0.3)
            self.play(FadeIn(llm), run_time=0.4)
            a1 = Arrow(user.get_bottom(), llm.get_top(), buff=0.05, color=T.MUTED, stroke_width=3)
            self.play(GrowArrow(a1), run_time=0.3)
            self.until(0.5)
            a2 = Arrow(llm.get_bottom(), call.get_top(), buff=0.05, color=T.PROGRESS, stroke_width=3)
            self.play(GrowArrow(a2), FadeIn(call), run_time=0.6)
        with self.voiceover("l2"):
            a3 = Arrow(call.get_bottom(), code.get_top(), buff=0.05, color=T.MUTED, stroke_width=3)
            self.play(GrowArrow(a3), FadeIn(code), run_time=0.5)
            a4 = Arrow(code.get_right(), api.get_left(), buff=0.05, color=T.MUTED, stroke_width=3)
            self.play(GrowArrow(a4), FadeIn(api), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(res, shift=DOWN * 0.1), run_time=0.5)
        with self.voiceover("l3"):
            back = CurvedArrow(res.get_right() + RIGHT * 0.1, llm.get_right() + RIGHT * 0.1, angle=PI / 2.5, color=T.PROGRESS)
            self.play(Create(back), run_time=0.6)
            self.play(FadeIn(ans, shift=DOWN * 0.1), run_time=0.5)
        self.clear()


class Safety(MLReel):
    def construct(self):
        h = heading("Who runs the code?")
        a = VGroup(tag("model", T.SUCCESS, 26), label("only asks", size=26)).arrange(RIGHT, buff=0.3)
        b = VGroup(tag("your code", T.NORMAL, 26), label("decides + executes", size=26)).arrange(RIGHT, buff=0.3)
        VGroup(a, b).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(UP * 3.5)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(a), run_time=0.5)
            self.until(0.25)
            self.play(FadeIn(b), run_time=0.4)
            self.until(0.55)
            r = VGroup(tag("validate inputs", T.PROGRESS, 24), tag("confirm payments / deletes", T.FAILURE, 24)).arrange(DOWN, buff=0.18)
            r.move_to(UP * 1.6)
            self.play(FadeIn(r), run_time=0.5)
        self.clear()


class Code(MLReel):
    def construct(self):
        h = heading("Tool use in code")
        c1 = CodeBlock(TOOL, size=16, title="tools.py")
        c1.shift(UP * (4.3 - c1.get_top()[1]))
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(c1), run_time=0.8)
            self.play(c1.focus([1, 2, 3, 4, 5]), run_time=0.3)
            self.until(0.6)
            self.play(c1.focus([7, 8], T.SUCCESS), run_time=0.3)
        c2 = CodeBlock(LOOP, size=15, title="loop.py")
        c2.shift(UP * (4.3 - c2.get_top()[1]))
        with self.voiceover("c2"):
            self.play(FadeOut(c1), FadeIn(c2), run_time=0.5)
            for i, f in zip((0, 1, 2, 4, 6), (0.05, 0.2, 0.35, 0.55, 0.8)):
                self.until(f)
                self.play(c2.focus(i if i != 4 else [3, 4, 5], T.PROGRESS if i < 6 else T.SUCCESS), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Describe tools with schemas", T.NORMAL), ("Model requests a call", T.PROGRESS),
                          ("Your code executes it", T.SUCCESS), ("Model writes the answer", T.FAILURE)],
                   "o2", "Why should your code, not the model,\ndecide whether to run delete_account?",
                   "AI agents: ReAct loop, planning, memory", 70)
