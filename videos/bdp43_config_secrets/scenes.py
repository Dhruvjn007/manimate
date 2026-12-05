"""Backend Dev Playlist #43: Environment config and secrets (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Step, CodeBlock, label, heading
from common.reel import Reel, crowd, big_text, tag, mono_tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        code = CodeBlock('const s3 = new S3({\n  accessKeyId: "AKIA4X...",\n  secretAccessKey: "wJal..." });',
                         language="javascript", filename="upload.js", size=24).move_to(UP * 3.5)
        push = mono_tag("git push  -> public repo", T.FAILURE, 24).move_to(UP * 2.0)
        bots = crowd(24, 12, T.FAILURE, r=0.07, buff=0.18).move_to(UP * 1.0)
        bill = tag("bill: lakhs of rupees", T.FAILURE, 30).move_to(DOWN * 0.2)
        with self.voiceover("h1"):
            self.play(FadeIn(code), run_time=0.5)
            self.play(Create(code.mark(1, 2, color=T.FAILURE)), run_time=0.4)
            self.until(0.25)
            self.play(FadeIn(push), run_time=0.4)
            self.until(0.45)
            self.play(LaggedStart(*[FadeIn(b) for b in bots], lag_ratio=0.04), run_time=1.0)
            self.until(0.8)
            self.play(FadeIn(bill, scale=0.9), run_time=0.5)
        self.clear()


class Env(Reel):
    def construct(self):
        h = heading("Config lives in the environment")
        img = tag("one image: orders-api:1.4", T.NORMAL, 26).move_to(UP * 3.7)
        envs = VGroup(*[Step(n, width=2.0, height=0.7, size=22) for n in ("dev", "staging", "prod")]).arrange(RIGHT, buff=0.3)
        envs.move_to(UP * 2.4)
        lines = VGroup(*[Arrow(img.get_bottom(), e.get_top(), buff=0.08, color=T.MUTED, stroke_width=2,
                               max_tip_length_to_length_ratio=0.25) for e in envs])
        with self.voiceover("e1"):
            self.play(Write(h), FadeIn(img), run_time=0.5)
            self.until(0.45)
            self.play(Create(lines), FadeIn(envs), run_time=0.8)
        vals = VGroup(*[mono_tag(v, T.PROGRESS, 18).next_to(e, DOWN, buff=0.2) for v, e in
                        zip(("db: localhost", "db: stg-db", "db: prod-db"), envs)])
        with self.voiceover("e2"):
            self.play(LaggedStart(*[FadeIn(v, shift=UP * 0.2) for v in vals], lag_ratio=0.3), run_time=1.0)
        self.clear()


class DotEnv(Reel):
    def construct(self):
        h = heading("Locally: a .env file")
        env = CodeBlock("DATABASE_URL=postgres://db/shop\nREDIS_URL=redis://cache:6379\nPAYMENT_KEY=sk_test_51H...",
                        language="bash", filename=".env", size=26).move_to(UP * 3.4)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(env.block[0]), FadeIn(env.tab), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(l) for l in env.lines], lag_ratio=0.4), run_time=1.4)
        code = CodeBlock('const key = process.env.PAYMENT_KEY;\nif (!key) {\n  throw new Error("missing key");\n}',
                         language="javascript", filename="config.js", size=26).move_to(UP * 1.0)
        fast = tag("fail fast at startup", T.SUCCESS, 26).move_to(DOWN * 0.7)
        with self.voiceover("d2"):
            self.play(FadeIn(code, shift=UP * 0.2), run_time=0.6)
            self.until(0.35)
            self.play(Create(code.mark(1, 3, color=T.SUCCESS)), run_time=0.5)
            self.play(FadeIn(fast, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Git(Reel):
    def construct(self):
        h = heading("Keep it out of git")
        gi = CodeBlock(".env", language="bash", filename=".gitignore", size=28).move_to(UP * 3.4)
        ex = CodeBlock("DATABASE_URL=\nREDIS_URL=\nPAYMENT_KEY=", language="bash", filename=".env.example (committed)",
                       size=26).move_to(UP * 1.5)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(gi), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(ex, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Vault(Reel):
    def construct(self):
        h = heading("Production: a secrets manager")
        sm = Step("secrets manager", width=3.2, height=0.85, size=26, color=T.SUCCESS).move_to(UP * 3.6)
        app = Server("app").scale(0.7).move_to(UP * 1.9)
        a = Arrow(sm.get_bottom(), app.body.get_top(), buff=0.1, color=T.SUCCESS, stroke_width=T.STROKE)
        inj = label("injected at startup", size=22, color=T.SUCCESS).next_to(a, RIGHT, buff=0.2)
        never = tag("never in the repo or image", T.PROGRESS, 24).move_to(UP * 0.4)
        with self.voiceover("v1"):
            self.play(Write(h), FadeIn(sm), run_time=0.5)
            self.until(0.4)
            self.play(GrowArrow(a), FadeIn(app), FadeIn(inj), run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(never, shift=UP * 0.2), run_time=0.5)
        perks = VGroup(*[tag(t, T.SUCCESS, 22) for t in ("access control", "audit log", "rotation")]).arrange(RIGHT, buff=0.2)
        perks.move_to(DOWN * 0.6)
        with self.voiceover("v2"):
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in perks], lag_ratio=0.35), run_time=1.2)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Sneaky leaks")
        a = mono_tag("console.log(config)", T.FAILURE, 24).move_to(UP * 3.5)
        b = mono_tag("COPY .env .  (Dockerfile)", T.FAILURE, 24).move_to(UP * 2.6)
        with self.voiceover("f1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.65)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
        c = mono_tag("frontend: PAYMENT_KEY=...", T.FAILURE, 24).move_to(UP * 1.7)
        rule = tag("ships to the browser = not a secret", T.PROGRESS, 24).move_to(UP * 0.6)
        with self.voiceover("f2"):
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(rule, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Config in the environment", T.NORMAL), (".env out of git", T.PROGRESS),
                          ("Secrets manager in prod", T.SUCCESS), ("Nothing secret in the browser", T.FAILURE)],
                   "Logging, monitoring, tracing", 44)
