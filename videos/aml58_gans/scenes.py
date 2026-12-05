"""AI/ML Playlist #58: GANs: generator vs discriminator animated (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def face(quality=1.0, color=T.PROGRESS, r=0.6):
    """A simple face whose features sharpen with quality in [0, 1]."""
    rnd = np.random.default_rng(int(quality * 100) + 3)
    jitter = (1 - quality) * 0.25
    head = Circle(radius=r, stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=0.15)
    eyes = VGroup(*[Dot(np.array([dx * r * 0.4 + rnd.normal(0, jitter), r * 0.2 + rnd.normal(0, jitter), 0]),
                        radius=0.06 + 0.02 * quality, color=T.FG) for dx in (-1, 1)])
    mouth = Arc(radius=r * 0.4, start_angle=-PI * 0.8, angle=PI * 0.6 * max(0.2, quality), color=T.FG,
                stroke_width=3).shift(DOWN * r * 0.05 + RIGHT * rnd.normal(0, jitter))
    return VGroup(head, eyes, mouth)


def noise(n=6, cell=0.16):
    rnd = np.random.default_rng(1)
    return VGroup(*[Square(cell, stroke_width=0, fill_color=T.FG, fill_opacity=float(rnd.random())) for _ in range(n * n)]
                  ).arrange_in_grid(n, n, buff=0)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(58).move_to(UP * 4.9)
        faces = VGroup(*[face(1.0, c) for c in (T.PROGRESS, T.NORMAL, T.SUCCESS, T.FAILURE)]).arrange(RIGHT, buff=0.3).move_to(UP * 3.4)
        nl = label("none of these people exist", size=26, color=T.MUTED).next_to(faces, DOWN, buff=0.3)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(f, scale=0.8) for f in faces], lag_ratio=0.25), run_time=1.2)
            self.until(0.5)
            self.play(FadeIn(nl), run_time=0.4)
        with self.voiceover("h2"):
            t = VGroup(big_text("GAN", T.SUCCESS, 54), label("generative adversarial network", size=24, color=T.MUTED))
            t.arrange(DOWN, buff=0.1).move_to(UP * 1.0)
            self.play(Write(t[0]), FadeIn(t[1]), run_time=0.7)
        self.clear()


class Players(MLReel):
    def construct(self):
        n = noise().move_to(UP * 3.9 + LEFT * 2.5)
        g = Step("Generator", width=2.2, height=0.8, size=24, color=T.PROGRESS).move_to(UP * 3.9 + RIGHT * 0.1)
        out = face(0.1).move_to(UP * 3.9 + RIGHT * 2.6)
        a1 = Arrow(n.get_right(), g.get_left(), buff=0.1, color=T.MUTED, stroke_width=3)
        a2 = Arrow(g.get_right(), out.get_left(), buff=0.1, color=T.MUTED, stroke_width=3)
        with self.voiceover("p1"):
            self.play(FadeIn(n), run_time=0.4)
            nl = label("noise", size=20, color=T.MUTED).next_to(n, DOWN, buff=0.1)
            self.play(FadeIn(nl), GrowArrow(a1), FadeIn(g), run_time=0.6)
            self.until(0.5)
            self.play(GrowArrow(a2), FadeIn(out), run_time=0.5)
            bl = label("blurry nonsense", size=20, color=T.FAILURE).next_to(out, DOWN, buff=0.1)
            self.play(FadeIn(bl), run_time=0.3)
        img = face(0.8).move_to(UP * 1.4 + LEFT * 2.4)
        d = Step("Discriminator", width=2.6, height=0.8, size=24, color=T.NORMAL).move_to(UP * 1.4 + RIGHT * 0.3)
        verdict = tag("real? 0.73", T.NORMAL, 24).next_to(d, DOWN, buff=0.3)
        a3 = Arrow(img.get_right(), d.get_left(), buff=0.1, color=T.MUTED, stroke_width=3)
        with self.voiceover("p2"):
            self.play(FadeIn(img), GrowArrow(a3), FadeIn(d), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(verdict), run_time=0.4)
        self.clear()


class Game(MLReel):
    def construct(self):
        h = heading("The game")
        cf = VGroup(label("counterfeiter", size=26, color=T.PROGRESS), label("= generator", size=22, color=T.MUTED)).arrange(DOWN, buff=0.08)
        ins = VGroup(label("bank inspector", size=26, color=T.NORMAL), label("= discriminator", size=22, color=T.MUTED)).arrange(DOWN, buff=0.08)
        VGroup(cf, ins).arrange(RIGHT, buff=1.0).move_to(UP * 3.8)
        note = RoundedRectangle(width=1.6, height=0.8, corner_radius=0.08, stroke_color=T.SUCCESS, stroke_width=3, fill_color=T.SUCCESS,
                                fill_opacity=0.2).move_to(UP * 2.6 + LEFT * 1.0)
        nl = label("₹500?", size=24, color=T.SUCCESS).move_to(note)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(cf), FadeIn(ins), run_time=0.7)
            self.play(FadeIn(note), FadeIn(nl), run_time=0.4)
            self.play(VGroup(note, nl).animate.shift(RIGHT * 2.0), run_time=0.5)
            x = label("✗ fake", size=26, color=T.FAILURE).next_to(note, DOWN, buff=0.1)
            self.play(FadeIn(x), run_time=0.3)
            self.until(0.6)
            self.play(VGroup(note, nl).animate.shift(LEFT * 2.0), FadeOut(x), run_time=0.5)
            better = label("better fake", size=22, color=T.PROGRESS).next_to(note, DOWN, buff=0.1)
            self.play(FadeIn(better), note.animate.set_fill(opacity=0.45), run_time=0.4)
        steps = VGroup(tag("1. train D: real → 1, fake → 0", T.NORMAL, 22), tag("2. train G: make D say 1", T.PROGRESS, 22))
        steps.arrange(DOWN, buff=0.2).move_to(UP * 1.0)
        with self.voiceover("g2"):
            self.play(FadeOut(VGroup(note, nl, better)), run_time=0.2)
            self.play(FadeIn(steps[0]), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(steps[1]), run_time=0.4)
        rounds = VGroup(*[face(q) for q in (0.1, 0.4, 0.7, 1.0)]).arrange(RIGHT, buff=0.3).scale(0.7).move_to(DOWN * 0.4)
        with self.voiceover("g3"):
            self.play(LaggedStart(*[FadeIn(r, scale=0.8) for r in rounds], lag_ratio=0.3), run_time=1.2)
            self.until(0.6)
            f = tag("D: 50 / 50 — can't tell", T.SUCCESS, 24).move_to(DOWN * 1.4)
            self.play(FadeIn(f), run_time=0.4)
        self.clear()


class Trouble(MLReel):
    def construct(self):
        h = heading("Hard to train")
        un = tag("balance tips → training collapses", T.FAILURE, 24).move_to(UP * 4.0)
        same = VGroup(*[face(1.0, T.PROGRESS) for _ in range(5)]).arrange(RIGHT, buff=0.15).scale(0.7).move_to(UP * 2.6)
        with self.voiceover("x1"):
            self.play(Write(h), FadeIn(un), run_time=0.6)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(s) for s in same], lag_ratio=0.15), run_time=0.8)
            mc = tag("mode collapse: same face every time", T.PROGRESS, 24).move_to(UP * 1.4)
            self.play(FadeIn(mc), run_time=0.4)
        self.clear()


class Uses(MLReel):
    def construct(self):
        h = heading("What GANs gave us")
        u = VGroup(*[tag(t, c, 24) for t, c in (("StyleGAN faces", T.SUCCESS), ("photo → painting", T.NORMAL),
                                                ("super-resolution", T.NORMAL), ("deepfakes (ethics!)", T.FAILURE))])
        u.arrange(DOWN, buff=0.2).move_to(UP * 3.0)
        with self.voiceover("u1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.05, 0.2, 0.35, 0.5)):
                self.until(f)
                self.play(FadeIn(u[i], shift=UP * 0.1), run_time=0.35)
            self.until(0.75)
            d = tag("text-to-image today: diffusion", T.PROGRESS, 24).move_to(UP * 0.6)
            self.play(FadeIn(d), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Generator makes fakes", T.PROGRESS), ("Discriminator judges", T.NORMAL),
                          ("Competition improves both", T.SUCCESS), ("Watch for mode collapse", T.FAILURE)],
                   "o2", "If the discriminator becomes perfect too\nquickly, why does the generator stop learning?",
                   "Diffusion models: noise to image", 59)
