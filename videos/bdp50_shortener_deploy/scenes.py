"""Backend Dev Playlist #50: URL shortener part 3, deploy (vertical Reel, series finale)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import (Client, Server, Database, Cache, CDN, LoadBalancer, Step, Queue, CodeBlock, send,
                               label, heading, chip)
from common.reel import Reel, Meter, big_text, tag, mono_tag

T.apply(vertical=True)


class Hook(Reel):
    def construct(self):
        cap = tag("Capstone 3/3", T.PROGRESS, 26).move_to(UP * 4.0)
        lap = Client("laptop").move_to(UP * 2.6 + LEFT * 1.8)
        world = big_text("-> millions", T.SUCCESS, 40).move_to(UP * 2.6 + RIGHT * 1.4)
        with self.voiceover("h1"):
            self.play(FadeIn(cap), FadeIn(lap), run_time=0.5)
            self.until(0.5)
            self.play(Write(world), run_time=0.7)
        self.clear()


class Docker(Reel):
    def construct(self):
        h = heading("Package it")
        df = CodeBlock('FROM node:20-slim\nWORKDIR /app\nCOPY package*.json ./\nRUN npm ci --omit=dev\nCOPY . .\n'
                       'CMD ["node", "server.js"]', language="dockerfile", filename="Dockerfile", size=26).move_to(UP * 2.4)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(df), run_time=0.7)
        comp = CodeBlock("services:\n  api:   { build: . }\n  db:    { image: postgres:16 }\n  cache: { image: redis:7 }",
                         language="yaml", filename="compose.yaml", size=26).move_to(UP * 2.4)
        with self.voiceover("d2"):
            self.play(FadeOut(df), FadeIn(comp, shift=UP * 0.2), run_time=0.6)
        self.clear()


class Config(Reel):
    def construct(self):
        h = heading("Config from the environment")
        env = CodeBlock("DATABASE_URL=...\nREDIS_URL=...", language="bash", filename="env", size=28).move_to(UP * 3.2)
        sm = tag("prod secrets: secrets manager", T.SUCCESS, 26).move_to(UP * 1.6)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(env), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(sm, shift=UP * 0.2), run_time=0.5)
        self.clear()


class CI(Reel):
    def construct(self):
        h = heading("Ship it through a pipeline")
        steps = VGroup(*[Step(s, width=1.6, height=0.6, size=20) for s in ("test", "build", "migrate", "deploy")])
        steps.arrange(RIGHT, buff=0.15).move_to(UP * 3.4)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(steps), run_time=0.6)
            for i, s in enumerate(steps):
                self.until(0.2 + 0.18 * i)
                self.play(s.set_state(T.SUCCESS), run_time=0.35)
        m = Meter("new version", width=3.2, color=T.PROGRESS).move_to(UP * 1.9 + RIGHT * 0.5)
        ok = tag("errors fine: 100%", T.SUCCESS, 26).move_to(UP * 0.9)
        with self.voiceover("p2"):
            self.play(FadeIn(m), m.set(0.05), run_time=0.6)
            self.until(0.5)
            self.play(m.set(1.0), FadeIn(ok), run_time=0.9)
        self.clear()


class Arch(Reel):
    def construct(self):
        h = heading("The whole system")
        users = Client(None).scale(0.7).move_to(UP * 4.0)
        users.add(label("users", size=22).next_to(users, RIGHT, buff=0.2))
        cdn = CDN(None).scale(0.6).move_to(UP * 3.0)
        cdn.add(label("CDN", size=22).next_to(cdn, RIGHT, buff=0.2))
        lb = LoadBalancer(None).scale(0.7).move_to(UP * 1.95)
        lb.add(label("load balancer", size=22).next_to(lb, RIGHT, buff=0.2))
        apis = VGroup(*[Server(None).scale(0.45) for _ in range(3)]).arrange(RIGHT, buff=0.5).move_to(UP * 0.85)
        al = label("stateless API", size=22, color=T.MUTED).next_to(apis, RIGHT, buff=0.2)
        a1 = [Arrow(users.body.get_bottom(), cdn.body.get_top(), buff=0.06, color=T.MUTED, stroke_width=2),
              Arrow(cdn.body.get_bottom(), lb.body.get_top(), buff=0.06, color=T.MUTED, stroke_width=2)]
        fan = VGroup(*[Line(lb.body.get_bottom(), s.body.get_top(), color=T.MUTED, stroke_width=2) for s in apis])
        with self.voiceover("a1"):
            self.play(Write(h), FadeIn(users), run_time=0.5)
            self.until(0.2)
            self.play(GrowArrow(a1[0]), FadeIn(cdn), run_time=0.5)
            self.until(0.45)
            self.play(GrowArrow(a1[1]), FadeIn(lb), run_time=0.5)
            self.until(0.7)
            self.play(Create(fan), FadeIn(apis), FadeIn(al), run_time=0.6)
        redis = Cache(None).scale(0.6).move_to(DOWN * 0.45 + LEFT * 2.6)
        pg = Database(None).scale(0.5).move_to(DOWN * 0.45 + LEFT * 0.4)
        rep = Database(None).scale(0.4).move_to(DOWN * 0.45 + RIGHT * 1.0)
        q = Queue(3, None).scale(0.8).move_to(DOWN * 0.3 + RIGHT * 2.6)
        wk = label("click worker", size=20, color=T.MUTED).next_to(q, DOWN, buff=0.12)
        for m, n in ((redis, "Redis"), (pg, "Postgres"), (rep, "replica")):
            m.add(label(n, size=20, color=T.MUTED).next_to(m, DOWN, buff=0.1))
        links = VGroup(Line(apis.get_bottom(), redis.body.get_top(), color=T.MUTED, stroke_width=1.5),
                       Line(apis.get_bottom(), pg.body.get_top(), color=T.MUTED, stroke_width=1.5),
                       DashedLine(pg.body.get_right(), rep.body.get_left(), color=T.SUCCESS),
                       Line(apis.get_bottom(), q.cells.get_top(), color=T.MUTED, stroke_width=1.5))
        links.set_z_index(-1)
        with self.voiceover("a2"):
            self.play(FadeIn(redis), Create(links[0]), run_time=0.5)
            self.play(redis.flash(True), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(pg), FadeIn(rep), Create(links[1:3]), run_time=0.6)
            self.until(0.7)
            self.play(FadeIn(q), FadeIn(wk), Create(links[3]), run_time=0.5)
        self.wait(0.5)
        self.clear()


class Watch(Reel):
    def construct(self):
        h = heading("Watch it")
        hc = mono_tag("GET /health -> 200", T.SUCCESS, 26).move_to(UP * 3.6)
        lat = Meter("p99 latency", width=3.0).move_to(UP * 2.5 + RIGHT * 0.6)
        err = Meter("error rate", width=3.0).move_to(UP * 1.8 + RIGHT * 0.6)
        al = tag("alert before users notice", T.PROGRESS, 24).move_to(UP * 0.8)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(hc), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(lat), FadeIn(err), lat.set(0.3), err.set(0.05), run_time=0.8)
            self.until(0.7)
            self.play(FadeIn(al, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Series(Reel):
    def construct(self):
        h = heading("50 videos, one real system")
        parts = [("Foundations", T.NORMAL), ("APIs", T.NORMAL), ("Concurrency", T.PROGRESS), ("Databases", T.PROGRESS),
                 ("Auth + security", T.FAILURE), ("Performance + scaling", T.SUCCESS), ("Production", T.SUCCESS)]
        chips = VGroup(*[tag(p, c, 24) for p, c in parts]).arrange(DOWN, buff=0.18).move_to(UP * 1.7)
        with self.voiceover("s1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.2)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in chips], lag_ratio=0.25), run_time=2.4)
        self.clear()


class Outro(Reel):
    def construct(self):
        h = heading("Quick recap")
        items = VGroup(*[chip(t, c, size=28) for t, c in (("Containerise it", T.NORMAL), ("Config in the environment", T.PROGRESS),
                                                           ("Deploy via a pipeline", T.SUCCESS), ("Watch it in production", T.FAILURE))])
        items.arrange(DOWN, buff=0.25).move_to(UP * 2.4)
        thanks = Text("Now go build something", font=T.FONT, font_size=40, color=T.SUCCESS, weight="BOLD").move_to(DOWN * 0.6)
        with self.voiceover("o1"):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(i, shift=UP * 0.2) for i in items], lag_ratio=0.3), run_time=1.4)
            self.until(0.75)
            self.play(FadeIn(thanks, scale=0.9), run_time=0.6)
            self.play(Indicate(thanks, color=T.SUCCESS), run_time=0.7)
        self.wait(0.5)
