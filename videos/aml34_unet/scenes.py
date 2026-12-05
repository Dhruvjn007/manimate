"""AI/ML Playlist #34: Image segmentation with U-Net (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def pix_scene(cell=0.32, n=12, mask=False, instance=False):
    """A tiny 'image': sky, road, two cars. mask=True colours by class."""
    g = VGroup()
    for r in range(n):
        for c in range(n):
            cls = "sky" if r < 5 else "road"
            if 6 <= r <= 7 and 1 <= c <= 4:
                cls = "car1"
            if 6 <= r <= 7 and 7 <= c <= 10:
                cls = "car2"
            if not mask:
                col = {"sky": "#1E2A44", "road": "#2E3446", "car1": "#6C7A96", "car2": "#7A6C96"}[cls]
            else:
                col = {"sky": T.NORMAL, "road": T.MUTED, "car1": T.PROGRESS,
                       "car2": (T.FAILURE if instance else T.PROGRESS)}[cls]
            g.add(Square(cell, stroke_width=0.5, stroke_color=T.BG, fill_color=col, fill_opacity=0.9 if mask else 1)
                  .move_to([c * cell, -r * cell, 0]))
    return g.center()


class Hook(MLReel):
    def construct(self):
        badge = series_badge(34).move_to(UP * 4.9)
        scan = Circle(radius=1.4, stroke_color=T.MUTED, stroke_width=2, fill_color="#1A2133", fill_opacity=1).move_to(UP * 2.8)
        tumour = VMobject(color=T.FAILURE, stroke_width=4, fill_color=T.FAILURE, fill_opacity=0.35).set_points_smoothly(
            [UP * 3.2 + LEFT * 0.4, UP * 3.4 + RIGHT * 0.1, UP * 3.1 + RIGHT * 0.5, UP * 2.7 + RIGHT * 0.3,
             UP * 2.6 + LEFT * 0.3, UP * 3.2 + LEFT * 0.4])
        box = SurroundingRectangle(tumour, color=T.PROGRESS, buff=0.15)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(scan), run_time=0.5)
            self.play(Create(box), run_time=0.5)
            bl = label("box: not enough", size=24, color=T.PROGRESS).next_to(scan, DOWN, buff=0.2)
            self.play(FadeIn(bl), run_time=0.3)
            self.until(0.35)
            self.play(Create(tumour), FadeOut(box), Transform(bl, label("exact outline", size=24, color=T.FAILURE)
                                                                .next_to(scan, DOWN, buff=0.2)), run_time=0.8)
        with self.voiceover("h2"):
            t = big_text("Segmentation", T.SUCCESS, 44).move_to(UP * 0.0)
            s = label("a label for every pixel", size=28, color=T.MUTED).next_to(t, DOWN, buff=0.2)
            self.play(Write(t), FadeIn(s), run_time=0.8)
        self.clear()


class Kinds(MLReel):
    def construct(self):
        h = heading("Two kinds")
        img = pix_scene(0.2).move_to(UP * 3.2)
        sem = pix_scene(0.2, mask=True).move_to(UP * 0.4 + LEFT * 1.75)
        ins = pix_scene(0.2, mask=True, instance=True).move_to(UP * 0.4 + RIGHT * 1.75)
        sl = label("semantic", size=24, color=T.PROGRESS).next_to(sem, DOWN, buff=0.12)
        il = label("instance", size=24, color=T.FAILURE).next_to(ins, DOWN, buff=0.12)
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(img), run_time=0.6)
            self.play(TransformFromCopy(img, sem), FadeIn(sl), run_time=0.8)
            self.until(0.55)
            self.play(TransformFromCopy(img, ins), FadeIn(il), run_time=0.8)
        self.clear()


def fmap(w, h, color):
    return Rectangle(width=w, height=h, stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=0.3)


class UNet(MLReel):
    def construct(self):
        title = big_text("U-Net (2015)", T.SUCCESS, 40).move_to(UP * 4.7)
        lv = [(3.9, 1.6, 0.25), (3.0, 1.15, 0.35), (2.1, 0.8, 0.45), (1.25, 0.55, 0.55)]
        enc = VGroup(*[fmap(w_, h_, T.NORMAL).move_to(RIGHT * -2.2 + UP * y) for y, h_, w_ in
                       [(lv[i][0], lv[i][1], lv[i][2]) for i in range(4)]])
        dec = VGroup(*[fmap(lv[i][2], lv[i][1], T.SUCCESS).move_to(RIGHT * 2.2 + UP * lv[i][0]) for i in range(3)])
        bott = fmap(0.7, 0.45, T.PROGRESS).move_to(UP * 0.45)
        down = VGroup(*[Arrow(enc[i].get_bottom(), enc[i + 1].get_top(), buff=0.05, color=T.NORMAL, stroke_width=3)
                        for i in range(3)], Arrow(enc[3].get_bottom(), bott.get_left(), buff=0.05, color=T.NORMAL,
                                                  stroke_width=3))
        up = VGroup(Arrow(bott.get_right(), dec[2].get_bottom(), buff=0.05, color=T.SUCCESS, stroke_width=3),
                    *[Arrow(dec[i + 1].get_top(), dec[i].get_bottom(), buff=0.05, color=T.SUCCESS, stroke_width=3)
                      for i in (1, 0)])
        skips = VGroup(*[DashedLine(enc[i].get_right(), dec[i].get_left(), buff=0.1, color=T.PROGRESS, stroke_width=3)
                         for i in range(3)])
        with self.voiceover("u1"):
            self.play(Write(title), run_time=0.6)
            self.until(0.5)
            u = VMobject(color=T.MUTED, stroke_width=3, stroke_opacity=0.4).set_points_smoothly(
                [LEFT * 2.2 + UP * 4.0, LEFT * 1.8 + UP * 1.0, UP * 0.4, RIGHT * 1.8 + UP * 1.0, RIGHT * 2.2 + UP * 4.0])
            self.play(Create(u), run_time=0.8)
        with self.voiceover("u2"):
            self.play(FadeIn(enc[0]), run_time=0.3)
            for i in range(3):
                self.play(GrowArrow(down[i]), FadeIn(enc[i + 1]), run_time=0.35)
            self.play(GrowArrow(down[3]), FadeIn(bott), run_time=0.35)
            el = VGroup(tag("encoder", T.NORMAL, 22), label("what?", size=22, color=T.NORMAL)).arrange(DOWN, buff=0.08)
            el.move_to(LEFT * 2.2 + DOWN * 0.6)
            self.play(FadeIn(el), run_time=0.3)
        with self.voiceover("u3"):
            self.play(GrowArrow(up[0]), FadeIn(dec[2]), run_time=0.4)
            for k, i in enumerate((1, 0)):
                self.play(GrowArrow(up[k + 1]), FadeIn(dec[i]), run_time=0.4)
            dl = VGroup(tag("decoder", T.SUCCESS, 22), label("where?", size=22, color=T.SUCCESS)).arrange(DOWN, buff=0.08)
            dl.move_to(RIGHT * 2.2 + DOWN * 0.6)
            self.play(FadeIn(dl), run_time=0.3)
        with self.voiceover("u4"):
            self.play(LaggedStart(*[Create(s) for s in skips], lag_ratio=0.3), run_time=1.0)
            sk = tag("skip connections → sharp edges", T.PROGRESS, 24).move_to(DOWN * 1.5)
            self.until(0.5)
            self.play(FadeIn(sk), run_time=0.4)
        self.clear()


class Mask(MLReel):
    def construct(self):
        h = heading("Output: a mask")
        img = pix_scene(0.24).move_to(UP * 2.8 + LEFT * 1.8)
        msk = pix_scene(0.24, mask=True).move_to(UP * 2.8 + RIGHT * 1.8)
        ar = Arrow(img.get_right(), msk.get_left(), buff=0.1, color=T.MUTED)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(img), run_time=0.5)
            self.play(GrowArrow(ar), FadeIn(msk, lag_ratio=0.005), run_time=1.0)
            same = label("same size, one class per pixel", size=24, color=T.MUTED).move_to(UP * 0.9)
            self.play(FadeIn(same), run_time=0.3)
            self.until(0.6)
            loss = tag("loss: compare pixel by pixel", T.PROGRESS, 24).move_to(UP * 0.1)
            self.play(FadeIn(loss), run_time=0.4)
        self.clear()


class Uses(MLReel):
    def construct(self):
        h = heading("Where U-Net shows up")
        u = VGroup(*[tag(t, c, 26) for t, c in (("tumour & organ outlines", T.FAILURE), ("crop fields from satellites", T.SUCCESS),
                                                ("background removal", T.NORMAL), ("Stable Diffusion's denoiser", T.PROGRESS))])
        u.arrange(DOWN, buff=0.25).move_to(UP * 2.8)
        with self.voiceover("x1"):
            self.play(Write(h), run_time=0.4)
            for i, f in enumerate((0.1, 0.25, 0.4, 0.65)):
                self.until(f)
                self.play(FadeIn(u[i], shift=UP * 0.2), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Label every pixel", T.NORMAL), ("Encoder: what", T.NORMAL),
                          ("Decoder: where", T.SUCCESS), ("Skips keep edges sharp", T.PROGRESS)],
                   "o2", "Remove U-Net's skip connections.\nWhat happens to the masks?",
                   "Part 4: RNNs, memory in networks", 35)
