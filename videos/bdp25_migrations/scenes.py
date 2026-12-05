"""Backend Dev Playlist #25: Database migrations (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Server, Database, Step, CodeBlock, label, heading
from common.reel import Reel, Table, person, big_text, tag, mono_tag

T.apply(vertical=True)


def envs(y=2.4):
    dbs = VGroup(*[Database(n).scale(0.65) for n in ("laptop", "staging", "prod")]).arrange(RIGHT, buff=1.0)
    return dbs.move_to(UP * y)


class Hook(Reel):
    def construct(self):
        dbs = envs(1.9)
        cmd = mono_tag("ALTER TABLE users ADD phone", T.PROGRESS, 24).move_to(UP * 4.0)
        a = Arrow(cmd.get_bottom(), dbs[2].body.get_top(), buff=0.12, color=T.PROGRESS, stroke_width=T.STROKE)
        with self.voiceover("h1"):
            self.play(FadeIn(dbs), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(cmd, shift=DOWN * 0.2), run_time=0.5)
            self.play(GrowArrow(a), Indicate(dbs[2].body, color=T.PROGRESS), run_time=0.7)
        nope = VGroup(*[tag("no phone", T.FAILURE, 22).next_to(d, DOWN, buff=0.2) for d in dbs[:2]])
        yes = tag("+ phone", T.SUCCESS, 22).next_to(dbs[2], DOWN, buff=0.2)
        brk = big_text("Deploy breaks", T.FAILURE, 38).move_to(DOWN * 0.8)
        with self.voiceover("h2"):
            self.play(FadeIn(yes), run_time=0.3)
            self.play(FadeIn(nope[0]), run_time=0.4)
            self.play(FadeIn(nope[1]), run_time=0.4)
            self.until(0.65)
            self.play(Write(brk), run_time=0.7)
        self.clear()


class Idea(Reel):
    def construct(self):
        h = heading("Migrations: versioned changes")
        files = VGroup(*[mono_tag(f, T.NORMAL, 24) for f in ("001_create_users", "002_add_orders", "003_add_phone")])
        files.arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to(UP * 3.3 + LEFT * 0.8)
        git = tag("in git", T.SUCCESS, 26).next_to(files, RIGHT, buff=0.4)
        with self.voiceover("i1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.25)
            self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.2) for f in files], lag_ratio=0.3), run_time=1.2)
            self.until(0.7)
            self.play(FadeIn(git), run_time=0.4)
        mig = Step("migrate", width=2.2, height=0.75, size=26, color=T.PROGRESS).move_to(UP * 1.6)
        dbs = envs(0.0)
        arrows = VGroup(*[Arrow(mig.get_bottom(), d.body.get_top(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.25) for d in dbs])
        same = tag("same changes, same order", T.SUCCESS, 26).move_to(DOWN * 1.5)
        with self.voiceover("i2"):
            self.play(FadeIn(mig), run_time=0.4)
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(d)) for a, d in zip(arrows, dbs)],
                                  lag_ratio=0.3), run_time=1.2)
            self.play(*[Indicate(d.body, color=T.SUCCESS) for d in dbs], run_time=0.6)
            self.play(FadeIn(same, shift=UP * 0.2), run_time=0.5)
        self.clear()


class MigrationFile(Reel):
    def construct(self):
        h = heading("A migration file")
        code = CodeBlock('exports.up = (knex) =>\n  knex.schema.alterTable("users",\n    (t) => t.string("phone"));\n'
                         'exports.down = (knex) =>\n  knex.schema.alterTable("users",\n    (t) => t.dropColumn("phone"));',
                         language="javascript", filename="003_add_phone.js", size=24).move_to(UP * 2.6)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.6)
            self.until(0.2)
            self.play(Create(m := code.mark(0, 2, color=T.SUCCESS)), run_time=0.5)
            self.until(0.6)
            self.play(ReplacementTransform(m, code.mark(3, 5, color=T.PROGRESS)), run_time=0.5)
        tools = VGroup(*[tag(t, T.NORMAL, 22) for t in ("Knex", "Prisma", "Alembic", "Flyway")]).arrange(RIGHT, buff=0.2)
        tools.move_to(UP * 0.0)
        with self.voiceover("c2"):
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in tools], lag_ratio=0.2), run_time=1.0)
        self.clear()


class Ledger(Reel):
    def construct(self):
        h = heading("The database keeps score")
        t = Table(["version", "applied"], [("001", "Mar 2"), ("002", "Apr 9"), ("003", "just now")], col_w=[2.2, 2.6],
                  row_h=0.65, size=26).move_to(UP * 2.6)
        tl = Text("schema_migrations", font="DejaVu Sans Mono", font_size=22, color=T.MUTED).next_to(t, UP, buff=0.15)
        pend = tag("003 pending", T.PROGRESS, 26).move_to(UP * 0.8)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(tl), FadeIn(t.rows[:3]), run_time=0.7)
            self.until(0.4)
            self.play(FadeIn(pend), run_time=0.4)
            self.until(0.7)
            self.play(FadeOut(pend), FadeIn(t.rows[3]), run_time=0.5)
            self.play(t.highlight(3, T.SUCCESS), run_time=0.5)
        self.clear()


class Failure(Reel):
    def construct(self):
        h = heading("Rename in one step?")
        mig = mono_tag("RENAME name -> full_name", T.PROGRESS, 24).move_to(UP * 3.9)
        old = Server("old code").scale(0.7).move_to(UP * 2.3 + LEFT * 1.8)
        new = Server("new code").scale(0.7).move_to(UP * 2.3 + RIGHT * 1.8)
        err = tag('column "name" missing', T.FAILURE, 24).next_to(old, DOWN, buff=0.2)
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(mig), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(old), FadeIn(new), run_time=0.5)
            self.until(0.65)
            self.play(old.set_status(T.FAILURE), FadeIn(err), run_time=0.6)
        lock = tag("big table locked: minutes", T.FAILURE, 26).move_to(DOWN * 0.3)
        with self.voiceover("f2"):
            self.until(0.3)
            self.play(FadeIn(lock, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Expand(Reel):
    def construct(self):
        h = heading("Expand, then contract")
        names = ["1. add new column", "2. write to both", "3. backfill in batches", "4. read the new one",
                 "5. drop the old one"]
        steps = VGroup(*[Step(n, width=5.0, height=0.7, size=24) for n in names]).arrange(DOWN, buff=0.22)
        steps.move_to(UP * 2.0)
        with self.voiceover("e1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(steps[0]), steps[0].set_state(T.SUCCESS), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(steps[1]), steps[1].set_state(T.SUCCESS), run_time=0.5)
        with self.voiceover("e2"):
            for i, f in zip((2, 3, 4), (0.05, 0.35, 0.65)):
                self.until(f)
                self.play(FadeIn(steps[i]), steps[i].set_state(T.PROGRESS if i == 4 else T.SUCCESS), run_time=0.5)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("Two rules")
        a = tag("never edit a migration that ran", T.FAILURE, 26).move_to(UP * 3.2)
        b = tag("write a new one", T.SUCCESS, 26).move_to(UP * 2.3)
        c = tag("down can't restore dropped data", T.PROGRESS, 26).move_to(UP * 1.1)
        d = tag("back up first", T.SUCCESS, 26).move_to(UP * 0.2)
        with self.voiceover("w1"):
            self.play(Write(h), run_time=0.4)
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
            self.until(0.85)
            self.play(FadeIn(d, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Versioned schema files", T.NORMAL), ("DB tracks what ran", T.SUCCESS),
                          ("Expand, then contract", T.PROGRESS)], "Authentication vs authorization", 26)
