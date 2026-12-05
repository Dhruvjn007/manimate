"""Backend Dev Playlist #42: Docker for backend devs (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, CodeBlock, label, heading, text_panel
from common.reel import Reel, big_text, tag, mono_tag

T.apply(vertical=True)


def stack(names, colors, w=2.6, h=0.55):
    return VGroup(*[Step(n, width=w, height=h, size=20, color=c) for n, c in zip(names, colors)]).arrange(DOWN, buff=0.06)


class Hook(Reel):
    def construct(self):
        lap = text_panel([("my laptop", T.MUTED), ("Node 20", T.SUCCESS), ("libvips installed", T.SUCCESS)], T.SUCCESS,
                         width=3.2, size=24).move_to(UP * 3.2 + LEFT * 1.8)
        srv = text_panel([("server", T.MUTED), ("Node 16", T.FAILURE), ("no libvips", T.FAILURE)], T.FAILURE,
                         width=3.2, size=24).move_to(UP * 3.2 + RIGHT * 1.8)
        crash = big_text("Crash on request #1", T.FAILURE, 34).move_to(UP * 1.2)
        with self.voiceover("h1"):
            self.play(FadeIn(lap), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(srv), run_time=0.5)
            self.until(0.75)
            self.play(Write(crash), run_time=0.6)
        self.clear()


class Container(Reel):
    def construct(self):
        h = heading("Ship it in a container")
        box = Rectangle(width=5.8, height=1.8, stroke_color=T.PROGRESS, stroke_width=T.STROKE, fill_color=T.PANEL,
                        fill_opacity=1).move_to(UP * 3.0)
        ribs = VGroup(*[Line(box.get_top() + RIGHT * x, box.get_bottom() + RIGHT * x, color=T.PROGRESS, stroke_width=1,
                             stroke_opacity=0.4) for x in (-2.2, -1.1, 1.1, 2.2)])
        inside = VGroup(*[tag(t, T.NORMAL, 22) for t in ("your code", "Node 20", "system libs")]).arrange(RIGHT, buff=0.15)
        inside.move_to(box)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(box), FadeIn(ribs), run_time=0.6)
            self.until(0.45)
            self.play(LaggedStart(*[FadeIn(i, scale=0.8) for i in inside], lag_ratio=0.3), run_time=1.0)
        img = label("image = the box,  container = it running", size=22, color=T.PROGRESS).next_to(box, DOWN, buff=0.2)
        vm = stack(["app", "guest OS", "hypervisor", "host"], [T.NORMAL, T.FAILURE, T.MUTED, T.MUTED], w=2.6)
        ct = stack(["app", "app", "Docker", "host kernel"], [T.SUCCESS, T.SUCCESS, T.MUTED, T.MUTED], w=2.6)
        VGroup(vm, ct).arrange(RIGHT, buff=0.6).move_to(DOWN * 0.4)
        vl = label("virtual machine", size=20, color=T.MUTED).next_to(vm, UP, buff=0.1)
        cl = label("containers", size=20, color=T.SUCCESS).next_to(ct, UP, buff=0.1)
        with self.voiceover("c2"):
            self.play(FadeIn(img), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(vm), FadeIn(ct), FadeIn(vl), FadeIn(cl), run_time=0.7)
            self.play(Indicate(vm[1], color=T.FAILURE), run_time=0.7)
        self.clear()


class Dockerfile(Reel):
    def construct(self):
        h = heading("The Dockerfile")
        code = CodeBlock('FROM node:20-slim\nWORKDIR /app\nCOPY package*.json ./\nRUN npm ci --omit=dev\nCOPY . .\n'
                         'EXPOSE 3000\nCMD ["node", "server.js"]', language="dockerfile", filename="Dockerfile",
                         size=28).move_to(UP * 2.4)
        L = code.lines
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(code.block[0]), FadeIn(code.tab), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(L[0]), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(L[1]), run_time=0.4)
        with self.voiceover("d2"):
            self.play(FadeIn(L[2]), FadeIn(L[3]), run_time=0.6)
            self.play(Create(m := code.mark(2, 3, color=T.PROGRESS)), run_time=0.4)
            self.until(0.65)
            self.play(FadeIn(L[4]), run_time=0.4)
        with self.voiceover("d3"):
            self.play(FadeOut(m), FadeIn(L[5]), run_time=0.4)
            self.until(0.45)
            self.play(FadeIn(L[6]), run_time=0.4)
        self.clear()


class Layers(Reel):
    def construct(self):
        h = heading("Cached layers")
        names = ["your code", "npm ci (2 min)", "package.json", "node:20-slim"]
        layers = VGroup(*[Step(n, width=4.0, height=0.65, size=24) for n in names]).arrange(DOWN, buff=0.08).move_to(UP * 2.5)
        cached = VGroup(*[label("cached", size=20, color=T.SUCCESS).next_to(l, RIGHT, buff=0.15) for l in layers[1:]])
        rebuild = label("rebuilt", size=20, color=T.PROGRESS).next_to(layers[0], RIGHT, buff=0.15)
        fast = tag("rebuild: 3 s, not 2 min", T.SUCCESS, 26).move_to(UP * 0.5)
        with self.voiceover("l1"):
            self.play(Write(h), LaggedStart(*[FadeIn(l) for l in reversed(layers)], lag_ratio=0.2), run_time=1.0)
            self.until(0.35)
            self.play(layers[0].set_state(T.PROGRESS), FadeIn(rebuild), run_time=0.5)
            self.play(*[l.set_state(T.SUCCESS) for l in layers[1:]], FadeIn(cached), run_time=0.6)
            self.until(0.75)
            self.play(FadeIn(fast, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Run(Reel):
    def construct(self):
        h = heading("Build and run")
        cmds = CodeBlock("docker build -t orders-api .\ndocker run -p 3000:3000 orders-api", language="bash", size=24
                         ).move_to(UP * 3.5)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(cmds.block[0]), FadeIn(cmds.lines[0]), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(cmds.lines[1]), run_time=0.4)
        comp = CodeBlock('services:\n  api:\n    build: .\n  db:\n    image: postgres:16\n  cache:\n    image: redis:7',
                         language="yaml", filename="compose.yaml", size=24).move_to(UP * 0.95)
        one = mono_tag("docker compose up", T.SUCCESS, 26).move_to(DOWN * 1.4)
        with self.voiceover("r2"):
            self.play(FadeIn(comp, shift=UP * 0.2), run_time=0.6)
            self.until(0.6)
            self.play(FadeIn(one, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Common mistakes")
        a = tag("huge image: use a slim base", T.PROGRESS, 24).move_to(UP * 3.5)
        b = tag("secrets baked into the image", T.FAILURE, 24).move_to(UP * 2.7)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.15)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        c = tag("running as root", T.FAILURE, 24).move_to(UP * 1.9)
        d = tag("DB data inside: use a volume", T.PROGRESS, 24).move_to(UP * 1.1)
        with self.voiceover("f2"):
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(d, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Image = code + runtime", T.NORMAL), ("Dockerfile, cached layers", T.PROGRESS),
                          ("Compose runs the stack", T.SUCCESS)], "Config and secrets", 43)
