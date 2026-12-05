"""AI/ML Playlist #57: Autoencoders and VAEs (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

SEVEN = ["........", "..######", ".......#", "......#.", ".....#..", "....#...", "...#....", "...#...."]


def digit(cell=0.18, noise=False, blur=False):
    g = VGroup()
    rnd = np.random.default_rng(4)
    for r, row in enumerate(SEVEN):
        for c, ch in enumerate(row):
            on = ch == "#"
            op = 1.0 if on else 0.0
            if noise:
                op = min(1, max(0, op + rnd.normal(0, 0.35)))
            if blur and on:
                op = 0.8
            g.add(Square(cell, stroke_width=0, fill_color=T.FG, fill_opacity=max(0.05, op)).move_to([c * cell, -r * cell, 0]))
    return g.center()


def funnel(x0, x1, y, h0, h1, color):
    return Polygon([x0, y + h0 / 2, 0], [x1, y + h1 / 2, 0], [x1, y - h1 / 2, 0], [x0, y - h0 / 2, 0],
                   stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=0.2)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(57).move_to(UP * 4.9)
        part = big_text("Part 7: Generative AI", T.PROGRESS, 38).move_to(UP * 4.1)
        d = digit(0.22).move_to(UP * 2.5 + LEFT * 2.3)
        z = VGroup(tag("0.83", T.SUCCESS, 26), tag("−1.2", T.SUCCESS, 26)).arrange(DOWN, buff=0.1).move_to(UP * 2.5)
        d2 = digit(0.22, blur=True).move_to(UP * 2.5 + RIGHT * 2.3)
        a1 = Arrow(d.get_right(), z.get_left(), buff=0.15, color=T.MUTED)
        a2 = Arrow(z.get_right(), d2.get_left(), buff=0.15, color=T.MUTED)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Write(part), run_time=0.8)
            self.until(0.3)
            self.play(FadeIn(d), run_time=0.4)
            self.until(0.55)
            self.play(GrowArrow(a1), FadeIn(z), run_time=0.5)
            self.until(0.8)
            self.play(GrowArrow(a2), FadeIn(d2), run_time=0.5)
        with self.voiceover("h2"):
            t = big_text("Autoencoder", T.SUCCESS, 44).move_to(UP * 0.4)
            self.play(Write(t), run_time=0.6)
        self.clear()


class AE(MLReel):
    def construct(self):
        y = 2.8
        enc = funnel(-3.1, -0.5, y, 2.6, 0.7, T.NORMAL)
        dec = funnel(3.1, 0.5, y, 2.6, 0.7, T.SUCCESS)
        z = Rectangle(width=0.7, height=0.7, stroke_color=T.PROGRESS, stroke_width=3, fill_color=T.PROGRESS, fill_opacity=0.4).move_to(UP * y)
        zl = label("latent z", size=22, color=T.PROGRESS).next_to(z, UP, buff=0.12)
        el = label("encoder", size=24, color=T.NORMAL).next_to(enc, DOWN, buff=0.15)
        dl = label("decoder", size=24, color=T.SUCCESS).next_to(dec, DOWN, buff=0.15)
        with self.voiceover("a1"):
            self.play(FadeIn(enc), FadeIn(el), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(z), FadeIn(zl), run_time=0.5)
        inp = digit(0.13).move_to(UP * 0.55 + LEFT * 2.4)
        out = digit(0.13, blur=True).move_to(UP * 0.55 + RIGHT * 2.4)
        with self.voiceover("a2"):
            self.play(FadeIn(dec), FadeIn(dl), run_time=0.6)
            self.play(FadeIn(inp), FadeIn(out), run_time=0.4)
            self.until(0.6)
            loss = tag("loss = how different input vs rebuild", T.FAILURE, 22).move_to(DOWN * 0.5)
            self.play(FadeIn(loss), run_time=0.4)
        with self.voiceover("a3"):
            k = tag("tiny middle → keep only what matters", T.SUCCESS, 22).move_to(DOWN * 1.3)
            self.play(Indicate(z, color=T.PROGRESS), FadeIn(k), run_time=0.8)
        self.clear()


class Uses(MLReel):
    def construct(self):
        h = heading("Uses")
        noisy = digit(0.18, noise=True).move_to(UP * 3.3 + LEFT * 1.8)
        clean = digit(0.18).move_to(UP * 3.3 + RIGHT * 1.8)
        ar = Arrow(noisy.get_right(), clean.get_left(), buff=0.2, color=T.MUTED)
        with self.voiceover("u1"):
            self.play(Write(h), FadeIn(noisy), run_time=0.5)
            self.play(GrowArrow(ar), FadeIn(clean), run_time=0.5)
            dn = label("denoising", size=24, color=T.SUCCESS).next_to(ar, UP, buff=0.1)
            self.play(FadeIn(dn), run_time=0.3)
            self.until(0.35)
            c = tag("compression", T.NORMAL, 24).move_to(UP * 1.6)
            self.play(FadeIn(c), run_time=0.3)
            self.until(0.55)
            errs = VGroup(*[Rectangle(width=0.4, height=hh, stroke_width=0, fill_color=T.FAILURE if hh > 1 else T.MUTED,
                                      fill_opacity=0.85) for hh in (0.3, 0.25, 0.35, 0.28, 1.6, 0.3, 0.27)]).arrange(RIGHT, buff=0.12,
                                                                                                              aligned_edge=DOWN)
            errs.move_to(DOWN * 0.1)
            el = label("reconstruction error per transaction", size=20, color=T.MUTED).next_to(errs, DOWN, buff=0.1)
            self.play(LaggedStart(*[GrowFromEdge(e, DOWN) for e in errs], lag_ratio=0.1), FadeIn(el), run_time=0.8)
            fr = tag("fraud?", T.FAILURE, 22).next_to(errs[4], UP, buff=0.1)
            self.play(FadeIn(fr), run_time=0.3)
        self.clear()


class Gaps(MLReel):
    def construct(self):
        h = heading("Problem: gaps")
        frame = RoundedRectangle(width=5.6, height=4.0, corner_radius=0.2, stroke_color=T.MUTED, stroke_width=1.5).move_to(UP * 2.4)
        rnd = np.random.default_rng(2)
        clusters = VGroup()
        for (cx, cy), col in (((-1.6, 1.0), T.NORMAL), ((1.5, 1.1), T.SUCCESS), ((0.0, -1.1), T.PROGRESS)):
            clusters.add(VGroup(*[Dot(UP * 2.4 + np.array([cx + rnd.normal(0, 0.25), cy + rnd.normal(0, 0.2), 0]), radius=0.06,
                                      color=col) for _ in range(14)]))
        with self.voiceover("g1"):
            self.play(Write(h), Create(frame), FadeIn(clusters), run_time=0.8)
            self.until(0.35)
            pick = Dot(UP * 2.4 + np.array([0.1, 0.4, 0]), radius=0.12, color=T.FAILURE)
            self.play(FadeIn(pick, scale=0.4), run_time=0.4)
            g = tag("decodes to garbage", T.FAILURE, 24).move_to(UP * 0.0)
            self.play(FadeIn(g), run_time=0.4)
        self.clear()


class VAE(MLReel):
    def construct(self):
        h = heading("Variational Autoencoder")
        mu = tag("mean μ", T.NORMAL, 24)
        sg = tag("spread σ", T.NORMAL, 24)
        VGroup(mu, sg).arrange(RIGHT, buff=0.4).move_to(UP * 4.0)
        cloud = Ellipse(width=1.6, height=1.0, stroke_color=T.PROGRESS, stroke_width=2, fill_color=T.PROGRESS, fill_opacity=0.25)
        cloud.move_to(UP * 2.7)
        samp = Dot(cloud.get_center() + np.array([0.3, 0.15, 0]), radius=0.09, color=T.FG)
        with self.voiceover("v1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(mu), FadeIn(sg), run_time=0.4)
            self.play(FadeIn(cloud), run_time=0.4)
            self.until(0.75)
            self.play(FadeIn(samp, scale=0.4), run_time=0.4)
            sl = label("sample z", size=22, color=T.FG).next_to(samp, RIGHT, buff=0.1)
            self.play(FadeIn(sl), run_time=0.2)
        frame = RoundedRectangle(width=5.0, height=2.2, corner_radius=0.2, stroke_color=T.MUTED, stroke_width=1.5).move_to(UP * 0.6)
        clouds = VGroup(*[Ellipse(width=1.3, height=0.8, stroke_color=c, stroke_width=2, fill_color=c, fill_opacity=0.25)
                          .move_to(UP * 0.6 + RIGHT * x) for x, c in ((-1.8, T.NORMAL), (1.8, T.SUCCESS), (0, T.PROGRESS))])
        with self.voiceover("v2"):
            self.play(FadeOut(VGroup(cloud, samp, sl)), Create(frame), FadeIn(clouds), run_time=0.6)
            self.until(0.3)
            kl = tag("+ KL loss → pull toward N(0, 1)", T.PROGRESS, 22).move_to(DOWN * 0.9)
            self.play(FadeIn(kl), run_time=0.4)
            self.play(*[c.animate.move_to(UP * 0.6 + RIGHT * x).stretch_to_fit_width(1.9) for c, x in zip(clouds, (-1.2, 1.2, 0))],
                      run_time=1.0)
        with self.voiceover("v3"):
            self.play(FadeOut(kl), run_time=0.2)
            ds = VGroup(*[digit(0.09, blur=(i % 2 == 1)) for i in range(5)]).arrange(RIGHT, buff=0.3).move_to(DOWN * 1.1)
            self.play(LaggedStart(*[FadeIn(d, shift=UP * 0.1) for d in ds], lag_ratio=0.2), run_time=1.0)
            self.until(0.55)
            w = label("walk the space → smooth morphing", size=22, color=T.SUCCESS).next_to(ds, DOWN, buff=0.15)
            self.play(FadeIn(w), run_time=0.3)
        self.clear()


class SD(MLReel):
    def construct(self):
        h = heading("VAEs today")
        img = Square(2.2, stroke_color=T.NORMAL, stroke_width=3, fill_color=T.NORMAL, fill_opacity=0.2).move_to(UP * 3.0 + LEFT * 2.0)
        il = label("512×512 image", size=20, color=T.NORMAL).next_to(img, DOWN, buff=0.1)
        lat = Square(0.6, stroke_color=T.PROGRESS, stroke_width=3, fill_color=T.PROGRESS, fill_opacity=0.4).move_to(UP * 3.0 + RIGHT * 1.8)
        ll = label("64×64 latent", size=20, color=T.PROGRESS).next_to(lat, DOWN, buff=0.1)
        ar = Arrow(img.get_right(), lat.get_left(), buff=0.15, color=T.MUTED)
        al = label("VAE encoder", size=20, color=T.MUTED).next_to(ar, UP, buff=0.08)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(img), FadeIn(il), run_time=0.6)
            self.play(GrowArrow(ar), FadeIn(al), FadeIn(lat), FadeIn(ll), run_time=0.7)
            sd = tag("Stable Diffusion works here", T.SUCCESS, 24).move_to(UP * 1.0)
            self.play(FadeIn(sd), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Encoder → tiny latent", T.NORMAL), ("Decoder rebuilds", T.SUCCESS),
                          ("VAE: smooth latent space", T.PROGRESS), ("Sample → new data", T.FAILURE)],
                   "o2", "Why is a high reconstruction error a\nuseful signal for spotting fraud?",
                   "GANs: generator vs discriminator", 58)
