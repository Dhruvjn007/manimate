"""Backend Dev Playlist #47: CI/CD pipeline visualized (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Step, CodeBlock, Request, label, heading
from common.reel import Reel, Meter, big_text, tag, mono_tag

T.apply(vertical=True)
STAGES = ["push", "install", "lint", "test", "build image", "deploy staging", "deploy prod"]


class Hook(Reel):
    def construct(self):
        t = mono_tag("Fri 18:00  ssh prod; git pull; restart", T.PROGRESS, 22).move_to(UP * 3.8)
        forgot = VGroup(tag("tests: skipped", T.FAILURE, 24), tag("migration: forgotten", T.FAILURE, 24)).arrange(DOWN, buff=0.25)
        forgot.move_to(UP * 2.4)
        down = big_text("Down all evening", T.FAILURE, 36).move_to(UP * 0.9)
        with self.voiceover("h1"):
            self.play(FadeIn(t), run_time=0.5)
            self.until(0.45)
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.2) for f in forgot], lag_ratio=0.4), run_time=0.9)
            self.until(0.8)
            self.play(Write(down), run_time=0.6)
        self.clear()


class Pipeline(Reel):
    def construct(self):
        h = heading("The pipeline")
        steps = VGroup(*[Step(s, width=3.2, height=0.52, size=22) for s in STAGES]).arrange(DOWN, buff=0.12)
        steps.move_to(UP * 2.15 + RIGHT * 0.4)
        dot = Request(T.PROGRESS).move_to(steps[0].get_left() + LEFT * 0.4)

        def walk(i):
            return AnimationGroup(dot.animate.move_to(steps[i].get_left() + LEFT * 0.4), steps[i].set_state(T.SUCCESS))
        with self.voiceover("p1"):
            self.play(Write(h), LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.1), run_time=1.0)
            self.play(FadeIn(dot), steps[0].set_state(T.SUCCESS), run_time=0.4)
            for i, f in zip((1, 2, 3), (0.4, 0.6, 0.8)):
                self.until(f)
                self.play(walk(i), run_time=0.4)
        with self.voiceover("p2"):
            for i, f in zip((4, 5, 6), (0.05, 0.4, 0.75)):
                self.until(f)
                self.play(walk(i), run_time=0.45)
        stop = tag("test fails: pipeline stops", T.FAILURE, 26).move_to(DOWN * 1.4)
        with self.voiceover("p3"):
            self.play(*[s.set_state(T.NORMAL) for s in steps], dot.animate.move_to(steps[0].get_left() + LEFT * 0.4),
                      run_time=0.5)
            for i in (1, 2):
                self.play(walk(i), run_time=0.3)
            self.play(dot.animate.move_to(steps[3].get_left() + LEFT * 0.4).set_color(T.FAILURE),
                      steps[3].set_state(T.FAILURE), run_time=0.4)
            self.play(steps[4:].animate.set_opacity(0.3), FadeIn(stop, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Terms(Reel):
    def construct(self):
        h = heading("CI and CD")
        ci = VGroup(tag("CI", T.NORMAL, 34), label("merge small changes often,", size=24),
                    label("each checked automatically", size=24)).arrange(DOWN, buff=0.15).move_to(UP * 3.2)
        cd = VGroup(tag("CD", T.SUCCESS, 34), label("every green build is deployable,", size=24),
                    label("or deploys itself", size=24)).arrange(DOWN, buff=0.15).move_to(UP * 1.0)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(ci), run_time=0.7)
            self.until(0.5)
            self.play(FadeIn(cd, shift=UP * 0.2), run_time=0.6)
        self.clear()


class YAML(Reel):
    def construct(self):
        h = heading("GitHub Actions")
        code = CodeBlock("on: push\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n"
                         "      - run: npm ci\n      - run: npm test\n  deploy:\n    needs: test\n"
                         "    if: github.ref_name == 'main'\n    runs-on: ubuntu-latest\n    steps:\n      - run: ./deploy.sh",
                         language="yaml", filename=".github/workflows/ci.yml", size=24).move_to(UP * 1.8)
        with self.voiceover("y1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.3)
            self.play(Create(m := code.mark(2, 7, color=T.SUCCESS)), run_time=0.5)
        with self.voiceover("y2"):
            self.play(ReplacementTransform(m, code.mark(9, 10, color=T.PROGRESS)), run_time=0.5)
        self.clear()


class Strategies(Reel):
    def construct(self):
        h = heading("Rolling out safely")
        rl = label("rolling", size=24, color=T.MUTED).move_to(UP * 4.0 + LEFT * 2.6)
        roll = VGroup(*[Server(None).scale(0.4) for _ in range(5)]).arrange(RIGHT, buff=0.35).move_to(UP * 3.4)
        bl = label("blue-green", size=24, color=T.MUTED).move_to(UP * 2.4 + LEFT * 2.4)
        blue = VGroup(*[Server(None).scale(0.35) for _ in range(3)]).arrange(RIGHT, buff=0.15).move_to(UP * 1.8 + LEFT * 1.7)
        green = VGroup(*[Server(None, color=T.SUCCESS).scale(0.35) for _ in range(3)]).arrange(RIGHT, buff=0.15)
        green.move_to(UP * 1.8 + RIGHT * 1.7)
        sw = Arrow(blue.get_right(), green.get_left(), buff=0.15, color=T.SUCCESS, stroke_width=T.STROKE)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(rl), FadeIn(roll), run_time=0.5)
            for s in roll:
                self.play(s.body.animate.set_stroke(T.SUCCESS), run_time=0.2)
            self.until(0.5)
            self.play(FadeIn(bl), FadeIn(blue), FadeIn(green), run_time=0.5)
            self.until(0.8)
            self.play(GrowArrow(sw), blue.animate.set_opacity(0.3), run_time=0.5)
        cl = label("canary", size=24, color=T.MUTED).move_to(UP * 0.7 + LEFT * 2.6)
        m = Meter("new version", width=3.2, color=T.PROGRESS).move_to(UP * 0.1 + RIGHT * 0.5)
        rb = mono_tag("errors up? roll back", T.FAILURE, 22).move_to(DOWN * 0.9)
        with self.voiceover("s2"):
            self.play(FadeIn(cl), FadeIn(m), run_time=0.4)
            self.play(m.set(0.05), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(rb), run_time=0.4)
            self.until(0.75)
            self.play(m.set(1.0), run_time=0.9)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Keep it healthy")
        items = VGroup(tag("40-min pipeline: people skip it", T.PROGRESS, 24), tag("fix flaky tests fast", T.SUCCESS, 24),
                       tag("never print secrets in logs", T.FAILURE, 24)).arrange(DOWN, buff=0.4).move_to(UP * 2.4)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            for it, f in zip(items, (0.05, 0.45, 0.7)):
                self.until(f)
                self.play(FadeIn(it, shift=UP * 0.2), run_time=0.45)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Same automated path", T.NORMAL), ("Failures stop it early", T.FAILURE),
                          ("Careful rollouts", T.SUCCESS)], "Capstone: URL shortener", 48)
