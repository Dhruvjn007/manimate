"""AI/ML Playlist #59: Diffusion models: noise to image, step by step (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

N = 10
RNG = np.random.default_rng(7)
NOISE = RNG.random((N, N))


def picture():
    """A tiny 'image': sun + hill + sky, values in [0,1] per pixel with a colour."""
    px = []
    for r in range(N):
        row = []
        for c in range(N):
            if (r - 2.5) ** 2 + (c - 7) ** 2 < 3.0:
                row.append(T.PROGRESS)
            elif r > 6 - 0.4 * abs(c - 4) * 0.5 and r >= 6:
                row.append(T.SUCCESS)
            else:
                row.append(T.NORMAL)
        px.append(row)
    return px


PIC = picture()


def img(t, cell=0.2):
    """t = noise level in [0, 1]."""
    g = VGroup()
    for r in range(N):
        for c in range(N):
            col = interpolate_color(ManimColor(PIC[r][c]), ManimColor(T.FG if NOISE[r, c] > 0.5 else "#202838"), t)
            g.add(Square(cell, stroke_width=0, fill_color=col, fill_opacity=1).move_to([c * cell, -r * cell, 0]))
    return g.center()


class Hook(MLReel):
    def construct(self):
        badge = series_badge(59).move_to(UP * 4.9)
        p = tag("a tiger riding a Kolkata tram, watercolour", T.NORMAL, 22).move_to(UP * 4.1)
        a = img(1.0, 0.3).move_to(UP * 2.2)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(p), run_time=0.5)
            self.play(FadeIn(a), run_time=0.4)
            for t in (0.7, 0.4, 0.15, 0.0):
                self.play(Transform(a, img(t, 0.3).move_to(UP * 2.2)), run_time=0.4)
            self.until(0.75)
            t_ = big_text("Diffusion", T.SUCCESS, 46).move_to(DOWN * 0.3)
            self.play(Write(t_), run_time=0.5)
        self.clear()


class Forward(MLReel):
    def construct(self):
        h = heading("Forward: add noise")
        steps = VGroup(*[img(t, 0.11) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]).arrange(RIGHT, buff=0.25).move_to(UP * 3.2)
        arrs = VGroup(*[Arrow(steps[i].get_right(), steps[i + 1].get_left(), buff=0.03, color=T.MUTED, stroke_width=2,
                              max_tip_length_to_length_ratio=0.4) for i in range(4)])
        labs = VGroup(label("photo", size=20, color=T.SUCCESS).next_to(steps[0], DOWN, buff=0.12),
                      label("pure static", size=20, color=T.MUTED).next_to(steps[4], DOWN, buff=0.12))
        with self.voiceover("f1"):
            self.play(Write(h), FadeIn(steps[0]), FadeIn(labs[0]), run_time=0.6)
            for i in range(4):
                self.play(GrowArrow(arrs[i]), FadeIn(steps[i + 1]), run_time=0.45)
            self.play(FadeIn(labs[1]), run_time=0.3)
            k = label("~1000 tiny steps", size=24, color=T.MUTED).move_to(UP * 1.8)
            self.play(FadeIn(k), run_time=0.3)
        with self.voiceover("f2"):
            n = tag("no learning needed", T.PROGRESS, 26).move_to(UP * 0.9)
            self.play(FadeIn(n), run_time=0.4)
        self.clear()


class Reverse(MLReel):
    def construct(self):
        h = heading("Reverse: predict the noise")
        x = img(0.5, 0.16).move_to(UP * 3.2 + LEFT * 2.4)
        xl = label("noisy image + step t", size=20, color=T.MUTED).next_to(x, DOWN, buff=0.1)
        net = Step("U-Net", width=1.8, height=0.9, size=26, color=T.NORMAL).move_to(UP * 3.2 + RIGHT * 0.2)
        pn = VGroup(*[Square(0.16, stroke_width=0, fill_color=T.FG, fill_opacity=float(NOISE.flat[i]) * 0.8) for i in range(N * N)])
        pn.arrange_in_grid(N, N, buff=0).move_to(UP * 3.2 + RIGHT * 2.6)
        pl = label("predicted noise", size=20, color=T.PROGRESS).next_to(pn, DOWN, buff=0.1)
        a1 = Arrow(x.get_right(), net.get_left(), buff=0.1, color=T.MUTED, stroke_width=3)
        a2 = Arrow(net.get_right(), pn.get_left(), buff=0.1, color=T.MUTED, stroke_width=3)
        with self.voiceover("r1"):
            self.play(Write(h), FadeIn(x), FadeIn(xl), run_time=0.6)
            self.until(0.3)
            self.play(GrowArrow(a1), FadeIn(net), run_time=0.5)
            self.until(0.6)
            self.play(GrowArrow(a2), FadeIn(pn), FadeIn(pl), run_time=0.6)
        with self.voiceover("r2"):
            f = Text("loss = ‖ predicted noise − true noise ‖²", font=T.FONT, font_size=28, color=T.FG).move_to(UP * 1.2)
            if f.width > 7.0:
                f.scale_to_fit_width(7.0)
            self.play(Write(f), run_time=0.9)
            self.until(0.55)
            e = tag("a little denoising: an easy job", T.SUCCESS, 24).move_to(UP * 0.2)
            self.play(FadeIn(e), run_time=0.4)
        self.clear()


class Generate(MLReel):
    def construct(self):
        h = heading("Generate: denoise from static")
        a = img(1.0, 0.36).move_to(UP * 2.6)
        sl = label("step 50", size=24, color=T.MUTED).next_to(a, DOWN, buff=0.15)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(a), FadeIn(sl), run_time=0.6)
            self.until(0.2)
            for i, t in enumerate((0.85, 0.7, 0.55, 0.4, 0.25, 0.12, 0.0)):
                self.play(Transform(a, img(t, 0.36).move_to(UP * 2.6)),
                          Transform(sl, label(f"step {40 - i * 6 if i < 6 else 0}", size=24, color=T.MUTED).next_to(a, DOWN, buff=0.15)),
                          run_time=0.45)
            n = tag("an image that never existed", T.SUCCESS, 24).move_to(DOWN * 0.6)
            self.play(FadeIn(n), run_time=0.4)
        self.clear()


class Steer(MLReel):
    def construct(self):
        h = heading("Steering with text")
        p = tag("\"tiger in a tram\"", T.NORMAL, 24).move_to(UP * 4.0 + LEFT * 1.8)
        emb = VGroup(*[Square(0.2, stroke_color=T.NORMAL, stroke_width=1, fill_color=T.NORMAL, fill_opacity=o)
                       for o in (0.8, 0.3, 0.6, 0.4, 0.7)]).arrange(RIGHT, buff=0.03).next_to(p, DOWN, buff=0.3)
        net = Step("U-Net", width=2.0, height=1.0, size=26, color=T.SUCCESS).move_to(UP * 2.6 + RIGHT * 1.6)
        ca = Arrow(emb.get_right(), net.get_left(), buff=0.1, color=T.NORMAL, stroke_width=3)
        cal = label("cross-attention", size=20, color=T.NORMAL).next_to(ca, DOWN, buff=0.05)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(p), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(emb), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(net), GrowArrow(ca), FadeIn(cal), run_time=0.6)
        with self.voiceover("t2"):
            cfg = VGroup(tag("with text", T.SUCCESS, 22), label("vs", size=22), tag("without", T.MUTED, 22)).arrange(RIGHT, buff=0.2)
            cfg.move_to(UP * 0.9)
            self.play(FadeIn(cfg), run_time=0.5)
            g = label("→ push harder toward the prompt", size=22, color=T.PROGRESS).move_to(UP * 0.1)
            self.until(0.5)
            self.play(FadeIn(g), run_time=0.3)
            nm = tag("classifier-free guidance", T.PROGRESS, 22).move_to(DOWN * 0.7)
            self.play(FadeIn(nm), run_time=0.3)
        self.clear()


class Why(MLReel):
    def construct(self):
        h = heading("Diffusion vs GANs")
        pros = VGroup(tag("stable training", T.SUCCESS, 26), tag("more varied images", T.SUCCESS, 26)).arrange(DOWN, buff=0.18)
        pros.move_to(UP * 3.5)
        con = tag("slow: many steps", T.FAILURE, 26).move_to(UP * 2.0)
        fix = tag("new samplers: a handful of steps", T.PROGRESS, 24).move_to(UP * 1.2)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(pros), run_time=0.7)
            self.until(0.45)
            self.play(FadeIn(con), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(fix), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Forward: add noise", T.MUTED), ("Train: predict the noise", T.NORMAL),
                          ("Generate: denoise from static", T.SUCCESS), ("Text guides via cross-attention", T.PROGRESS)],
                   "o2", "Why is removing a little noise easier than\ngenerating a whole image in one go?",
                   "Stable Diffusion and latent diffusion", 60)
