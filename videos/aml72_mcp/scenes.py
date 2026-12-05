"""AI/ML Playlist #72: MCP (Model Context Protocol) explained (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

CODE = """from fastmcp import FastMCP

mcp = FastMCP("college")

@mcp.tool()
def get_attendance(roll_no: str) -> str:
    \"\"\"Return attendance percentage for a roll number.\"\"\"
    return portal.attendance(roll_no)

@mcp.resource("notices://latest")
def latest_notices() -> str:
    return portal.notices()

if __name__ == "__main__":
    mcp.run()"""


def mesh(apps, tools, y, full=True):
    a = VGroup(*[tag(x, T.NORMAL, 18) for x in apps]).arrange(DOWN, buff=0.12).move_to(UP * y + LEFT * 2.4)
    t = VGroup(*[tag(x, T.PROGRESS, 18) for x in tools]).arrange(DOWN, buff=0.12).move_to(UP * y + RIGHT * 2.4)
    lines = VGroup()
    if full:
        for p in a:
            for q in t:
                lines.add(Line(p.get_right(), q.get_left(), color=T.FAILURE, stroke_width=1, stroke_opacity=0.6))
    return a, t, lines


class Hook(MLReel):
    def construct(self):
        badge = series_badge(72).move_to(UP * 4.9)
        a, t, lines = mesh(["app 1", "app 2", "app 3", "app 4", "app 5"], ["Drive", "GitHub", "Slack", "DB", "..."], 2.6)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(a), FadeIn(t), run_time=0.6)
            self.until(0.45)
            self.play(Create(lines), run_time=1.2)
            n = tag("5 × 10 = 50 integrations", T.FAILURE, 24).move_to(UP * 0.6)
            self.play(FadeIn(n), run_time=0.3)
        with self.voiceover("h2"):
            hub = Circle(radius=0.55, stroke_color=T.SUCCESS, stroke_width=4, fill_color=T.SUCCESS, fill_opacity=0.25).move_to(UP * 2.6)
            hl = label("MCP", size=26, color=T.SUCCESS).move_to(hub)
            new = VGroup(*[Line(p.get_right(), hub.get_left(), color=T.SUCCESS, stroke_width=2) for p in a],
                         *[Line(hub.get_right(), q.get_left(), color=T.SUCCESS, stroke_width=2) for q in t])
            self.play(FadeOut(lines), FadeIn(hub), FadeIn(hl), Create(new), FadeOut(n), run_time=1.0)
            u = tag("a standard plug: USB-C for AI", T.SUCCESS, 24).move_to(UP * 0.6)
            self.play(FadeIn(u), run_time=0.4)
        self.clear()


class Arch(MLReel):
    def construct(self):
        host = RoundedRectangle(width=3.0, height=2.0, corner_radius=0.15, stroke_color=T.NORMAL, stroke_width=3).move_to(UP * 3.2 + LEFT * 1.9)
        hl = label("host: Claude Desktop / IDE", size=18, color=T.NORMAL).next_to(host, UP, buff=0.08)
        cl = Step("MCP client", width=2.2, height=0.6, size=20, color=T.NORMAL).move_to(host)
        with self.voiceover("a1"):
            self.play(Create(host), FadeIn(hl), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(cl), run_time=0.4)
        servers = VGroup(*[Step(n, width=2.2, height=0.55, size=18, color=T.PROGRESS) for n in ("Drive server", "GitHub server", "college server")])
        servers.arrange(DOWN, buff=0.2).move_to(UP * 3.2 + RIGHT * 2.0)
        links = VGroup(*[Line(cl.get_right(), s.get_left(), color=T.SUCCESS, stroke_width=2) for s in servers])
        with self.voiceover("a2"):
            self.play(LaggedStart(*[FadeIn(s) for s in servers], lag_ratio=0.2), Create(links), run_time=1.0)
            self.until(0.6)
            tr = label("stdio (local) or HTTP", size=20, color=T.MUTED).move_to(UP * 1.6)
            self.play(FadeIn(tr), run_time=0.3)
        offers = VGroup(VGroup(tag("tools", T.SUCCESS, 24), label("actions to call", size=20)).arrange(RIGHT, buff=0.2),
                        VGroup(tag("resources", T.NORMAL, 24), label("data to read", size=20)).arrange(RIGHT, buff=0.2),
                        VGroup(tag("prompts", T.PROGRESS, 24), label("reusable templates", size=20)).arrange(RIGHT, buff=0.2))
        offers.arrange(DOWN, buff=0.18, aligned_edge=LEFT).move_to(DOWN * 0.1)
        with self.voiceover("a3"):
            for i, f in enumerate((0.2, 0.5, 0.75)):
                self.until(f)
                self.play(FadeIn(offers[i], shift=UP * 0.1), run_time=0.35)
        self.clear()


class NM(MLReel):
    def construct(self):
        h = heading("N × M → N + M")
        a = VGroup(big_text("5 × 10 = 50", T.FAILURE, 40), label("without a standard", size=22, color=T.MUTED)).arrange(DOWN, buff=0.1)
        b = VGroup(big_text("5 + 10 = 15", T.SUCCESS, 40), label("with MCP", size=22, color=T.MUTED)).arrange(DOWN, buff=0.1)
        VGroup(a, b).arrange(DOWN, buff=0.5).move_to(UP * 2.8)
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.3)
            self.play(FadeIn(a), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(b), run_time=0.4)
        self.clear()


class Code(MLReel):
    def construct(self):
        h = heading("FastMCP server")
        code = CodeBlock(CODE, size=17, title="college_server.py")
        code.shift(UP * (4.3 - code.get_top()[1]))
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(2), run_time=0.3)
            self.until(0.35)
            self.play(code.focus([4, 5]), run_time=0.3)
            self.until(0.7)
            self.play(code.focus(6, T.PROGRESS), run_time=0.3)
        with self.voiceover("c2"):
            self.play(code.focus([9, 10, 11], T.NORMAL), run_time=0.3)
            self.until(0.35)
            self.play(code.focus([13, 14], T.SUCCESS), run_time=0.3)
        self.clear()


class Safety(MLReel):
    def construct(self):
        h = heading("Use it safely")
        s = VGroup(*[tag(t, c, 24) for t, c in (("only trusted servers", T.FAILURE), ("minimum access", T.PROGRESS),
                                                ("confirm risky actions", T.SUCCESS))]).arrange(DOWN, buff=0.2).move_to(UP * 3.0)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.25, 0.5, 0.7)):
                self.until(f)
                self.play(FadeIn(s[i], shift=UP * 0.1), run_time=0.35)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Standard plug for tools + data", T.SUCCESS), ("Host ↔ client ↔ servers", T.NORMAL),
                          ("Tools, resources, prompts", T.PROGRESS), ("Build once, use everywhere", T.FAILURE)],
                   "o2", "What MCP server would you build\nfor your college or workplace?",
                   "Evaluating LLM apps: evals, LLM-as-judge", 73)
