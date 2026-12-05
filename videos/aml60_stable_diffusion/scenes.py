"""AI/ML Playlist #60: Stable Diffusion architecture and latent diffusion (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag, varrow
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def block(t, c, w=2.6, h=0.7, size=22):
    return Step(t, width=w, height=h, size=size, color=c)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(60).move_to(UP * 4.9)
        big = Square(3.0, stroke_color=T.FAILURE, stroke_width=3, fill_color=T.FAILURE, fill_opacity=0.15).move_to(UP * 2.9)
        bl = label("512 × 512 × 3 ≈ 7.9 lakh numbers", size=22, color=T.FAILURE).next_to(big, DOWN, buff=0.15)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(big), FadeIn(bl), run_time=0.7)
            x = label("× 50 steps", size=30, color=T.FAILURE).move_to(big)
            self.until(0.6)
            self.play(FadeIn(x), run_time=0.4)
        with self.voiceover("h2"):
            small = Square(0.6, stroke_color=T.SUCCESS, stroke_width=3, fill_color=T.SUCCESS, fill_opacity=0.35).move_to(UP * 2.9)
            self.until(0.4)
            self.play(ReplacementTransform(big, small), FadeOut(x), FadeOut(bl), run_time=0.8)
            t = big_text("Latent diffusion", T.SUCCESS, 42).move_to(UP * 1.4)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Latent(MLReel):
    def construct(self):
        h = heading("Compress first")
        img = Square(2.6, stroke_color=T.NORMAL, stroke_width=3, fill_color=T.NORMAL, fill_opacity=0.2).move_to(UP * 3.0 + LEFT * 2.0)
        il = label("512×512×3", size=22, color=T.NORMAL).next_to(img, DOWN, buff=0.12)
        lat = VGroup(*[Square(0.55, stroke_color=T.PROGRESS, stroke_width=2, fill_color=T.PROGRESS, fill_opacity=0.25 + 0.15 * i)
                       .shift(RIGHT * 0.08 * i + UP * 0.08 * i) for i in range(4)]).move_to(UP * 3.0 + RIGHT * 2.0)
        ll = label("64×64×4", size=22, color=T.PROGRESS).next_to(lat, DOWN, buff=0.12)
        ar = Arrow(img.get_right(), lat.get_left(), buff=0.15, color=T.MUTED)
        al = label("VAE encoder", size=20, color=T.MUTED).next_to(ar, UP, buff=0.08)
        with self.voiceover("v1"):
            self.play(Write(h), FadeIn(img), FadeIn(il), run_time=0.6)
            self.until(0.2)
            self.play(GrowArrow(ar), FadeIn(al), FadeIn(lat), FadeIn(ll), run_time=0.8)
            self.until(0.55)
            f = tag("~48× fewer numbers", T.SUCCESS, 26).move_to(UP * 1.0)
            self.play(FadeIn(f), run_time=0.4)
        self.clear()


class Pipeline(MLReel):
    def construct(self):
        prompt = tag("\"tiger in a Kolkata tram\"", T.NORMAL, 20).move_to(UP * 4.6 + LEFT * 1.8)
        clip = block("CLIP text encoder", T.NORMAL, 2.8).move_to(UP * 3.6 + LEFT * 1.8)
        noise = block("random latent noise", T.MUTED, 2.8).move_to(UP * 3.6 + RIGHT * 1.8)
        unet = block("U-Net denoiser × N", T.SUCCESS, 3.2, 0.9, 24).move_to(UP * 2.1 + RIGHT * 1.0)
        sched = tag("scheduler", T.PROGRESS, 20).move_to(UP * 0.6 + LEFT * 2.2)
        clean = block("clean latent", T.PROGRESS, 2.6).move_to(UP * 0.6 + RIGHT * 1.0)
        dec = block("VAE decoder", T.NORMAL, 2.6).move_to(DOWN * 0.6 + RIGHT * 1.0)
        out = tag("final image", T.SUCCESS, 24).move_to(DOWN * 1.6 + RIGHT * 1.0)
        a_pc = varrow(prompt, clip, start=prompt.get_bottom(), end=clip.get_top())
        a_cu = Arrow(clip.get_bottom(), unet.get_left(), buff=0.08, color=T.NORMAL, stroke_width=3)
        cal = label("cross-attn", size=18, color=T.NORMAL).next_to(a_cu, LEFT, buff=0.05)
        a_nu = varrow(noise, unet, start=noise.get_bottom(), end=unet.get_top() + RIGHT * 0.8)
        a_uc = varrow(unet, clean, start=unet.get_bottom(), end=clean.get_top())
        a_cd = varrow(clean, dec, start=clean.get_bottom(), end=dec.get_top())
        a_do = varrow(dec, out, start=dec.get_bottom(), end=out.get_top())
        with self.voiceover("p1"):
            self.play(FadeIn(prompt), run_time=0.4)
            self.until(0.4)
            self.play(GrowArrow(a_pc), FadeIn(clip), run_time=0.6)
        with self.voiceover("p2"):
            self.play(FadeIn(noise), run_time=0.4)
            self.until(0.2)
            self.play(GrowArrow(a_nu), FadeIn(unet), run_time=0.6)
            self.until(0.45)
            self.play(GrowArrow(a_cu), FadeIn(cal), run_time=0.5)
            loop = CurvedArrow(unet.get_left() + DOWN * 0.3, unet.get_left() + UP * 0.3, angle=-PI, color=T.SUCCESS)
            self.play(Create(loop), run_time=0.5)
            self.until(0.8)
            self.play(FadeIn(sched), run_time=0.3)
        with self.voiceover("p3"):
            self.play(GrowArrow(a_uc), FadeIn(clean), run_time=0.4)
            self.play(GrowArrow(a_cd), FadeIn(dec), run_time=0.4)
            self.play(GrowArrow(a_do), FadeIn(out), run_time=0.4)
        self.clear()


class Extras(MLReel):
    def construct(self):
        h = heading("Same parts, more tricks")
        ex = VGroup(*[tag(t, c, 24) for t, c in (("image-to-image", T.NORMAL), ("inpainting", T.SUCCESS),
                                                 ("ControlNet: pose / edges", T.PROGRESS), ("LoRA styles", T.FAILURE))])
        ex.arrange(DOWN, buff=0.2).move_to(UP * 3.0)
        with self.voiceover("x1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.1, 0.4, 0.6, 0.8)):
                self.until(f)
                self.play(FadeIn(ex[i], shift=UP * 0.1), run_time=0.35)
        with self.voiceover("x2"):
            o = tag("open weights → huge community", T.SUCCESS, 26).move_to(UP * 0.8)
            self.play(FadeIn(o, scale=0.9), run_time=0.5)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("VAE → small latent", T.PROGRESS), ("U-Net denoises there", T.SUCCESS),
                          ("CLIP text guides it", T.NORMAL), ("VAE decodes to pixels", T.FAILURE)],
                   "o2", "Why does working in a 64×64 latent\nspeed things up so much?",
                   "CLIP: connecting images and text", 61)
