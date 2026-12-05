"""AI/ML Playlist #61: CLIP: connecting images and text (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def photo(name, color, s=1.0):
    r = RoundedRectangle(width=1.3 * s, height=1.0 * s, corner_radius=0.08, stroke_color=color, stroke_width=3, fill_color=color,
                         fill_opacity=0.2)
    t = label(name, size=int(20 * s), color=color)
    if t.width > r.width - 0.15:
        t.scale_to_fit_width(r.width - 0.15)
    return VGroup(r, t.move_to(r))


class Hook(MLReel):
    def construct(self):
        badge = series_badge(61).move_to(UP * 4.9)
        q = tag("dog on a beach at sunset", T.NORMAL, 26).move_to(UP * 4.0)
        grid = VGroup(*[photo(n, c, 0.9) for n, c in (("food", T.MUTED), ("dog 🌅" if False else "dog + beach", T.SUCCESS),
                                                      ("selfie", T.MUTED), ("bill", T.MUTED), ("temple", T.MUTED),
                                                      ("cricket", T.MUTED))]).arrange_in_grid(2, 3, buff=0.2).move_to(UP * 2.3)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(q), FadeIn(grid), run_time=0.7)
            self.until(0.3)
            self.play(Circumscribe(grid[1], color=T.SUCCESS), grid[1].animate.scale(1.15), run_time=0.8)
            nt = label("no tags needed", size=24, color=T.MUTED).move_to(UP * 0.8)
            self.play(FadeIn(nt), run_time=0.3)
            self.until(0.75)
            t = big_text("CLIP", T.SUCCESS, 54).move_to(DOWN * 0.3)
            self.play(Write(t), run_time=0.5)
        self.clear()


class Encoders(MLReel):
    def construct(self):
        img = photo("dog photo", T.PROGRESS).move_to(UP * 4.0 + LEFT * 2.2)
        txt = tag("\"a photo of a dog\"", T.NORMAL, 22).move_to(UP * 4.0 + RIGHT * 1.9)
        ie = Step("image encoder", width=2.4, height=0.6, size=20, color=T.PROGRESS).move_to(UP * 2.8 + LEFT * 2.2)
        te = Step("text encoder", width=2.4, height=0.6, size=20, color=T.NORMAL).move_to(UP * 2.8 + RIGHT * 1.9)
        a1 = Arrow(img.get_bottom(), ie.get_top(), buff=0.06, color=T.MUTED, stroke_width=3)
        a2 = Arrow(txt.get_bottom(), te.get_top(), buff=0.06, color=T.MUTED, stroke_width=3)
        with self.voiceover("e1"):
            self.play(FadeIn(img), GrowArrow(a1), FadeIn(ie), run_time=0.7)
            self.until(0.5)
            self.play(FadeIn(txt), GrowArrow(a2), FadeIn(te), run_time=0.7)
        space = RoundedRectangle(width=6.0, height=2.4, corner_radius=0.2, stroke_color=T.MUTED, stroke_width=1.5).move_to(UP * 0.6)
        sl = label("shared space", size=22, color=T.MUTED).next_to(space, DOWN, buff=0.1)
        pi = Dot(UP * 0.7 + LEFT * 0.3, radius=0.12, color=T.PROGRESS)
        pt = Dot(UP * 0.5 + RIGHT * 0.2, radius=0.12, color=T.NORMAL)
        other = VGroup(Dot(UP * 1.3 + LEFT * 2.2, radius=0.09, color=T.MUTED), Dot(DOWN * 0.1 + RIGHT * 2.3, radius=0.09, color=T.MUTED))
        with self.voiceover("e2"):
            self.play(Create(space), FadeIn(sl), FadeIn(other), run_time=0.5)
            self.play(TransformFromCopy(ie, pi), TransformFromCopy(te, pt), run_time=0.8)
            close = Line(pi.get_center(), pt.get_center(), color=T.SUCCESS, stroke_width=4)
            self.until(0.6)
            self.play(Create(close), run_time=0.4)
            nl = label("nearby", size=22, color=T.SUCCESS).next_to(close, UP, buff=0.1)
            self.play(FadeIn(nl), run_time=0.3)
        self.clear()


class Contrastive(MLReel):
    def construct(self):
        h = heading("Contrastive training")
        n = 4
        imgs = VGroup(*[photo(nm, c, 0.6) for nm, c in (("dog", T.PROGRESS), ("chai", T.SUCCESS), ("auto", T.NORMAL), ("tiger", T.FAILURE))])
        imgs.arrange(DOWN, buff=0.12).move_to(UP * 2.3 + LEFT * 2.6)
        caps = VGroup(*[label(t, size=18, color=c) for t, c in (("dog", T.PROGRESS), ("chai", T.SUCCESS), ("auto", T.NORMAL),
                                                                ("tiger", T.FAILURE))]).arrange(RIGHT, buff=0.55)
        cells = VGroup()
        for r in range(n):
            for c in range(n):
                sq = Square(0.66, stroke_color=T.MUTED, stroke_width=1, fill_color=T.SUCCESS if r == c else T.FAILURE,
                            fill_opacity=0.08)
                sq.move_to([c * 0.7, -r * 0.7, 0])
                cells.add(sq)
        cells.center().move_to(UP * 2.3 + RIGHT * 0.9)
        for i, cp in enumerate(caps):
            cp.next_to(cells[i], UP, buff=0.12)
        with self.voiceover("c1"):
            self.play(Write(h), run_time=0.4)
            nl = label("400M image–caption pairs", size=24, color=T.PROGRESS).move_to(UP * 4.3)
            self.play(FadeOut(h), FadeIn(nl), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(imgs), FadeIn(caps), run_time=0.6)
        with self.voiceover("c2"):
            self.play(FadeIn(cells), run_time=0.5)
            self.until(0.3)
            self.play(*[cells[r * n + c].animate.set_fill(opacity=0.75 if r == c else 0.15) for r in range(n) for c in range(n)],
                      run_time=1.0)
            d = tag("diagonal up, everything else down", T.SUCCESS, 22).move_to(DOWN * 0.6)
            self.play(FadeIn(d), run_time=0.4)
        self.clear()


class ZeroShot(MLReel):
    def construct(self):
        h = heading("Zero-shot classification")
        img = photo("mystery photo", T.FG, 1.2).move_to(UP * 3.6 + LEFT * 2.2)
        caps = VGroup(*[tag(f"a photo of a {x}", T.NORMAL, 22) for x in ("cat", "dog", "auto rickshaw")]).arrange(DOWN, buff=0.18)
        caps.move_to(UP * 3.6 + RIGHT * 1.4)
        scores = VGroup(*[label(s, size=22, color=T.SUCCESS if s == "0.81" else T.MUTED).next_to(c, DOWN, buff=0.04).align_to(c, RIGHT)
                          for s, c in zip(("0.06", "0.13", "0.81"), caps)])
        with self.voiceover("z1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.2)
            self.play(LaggedStart(*[FadeIn(c) for c in caps], lag_ratio=0.3), run_time=1.0)
            self.until(0.6)
            self.play(FadeIn(img), run_time=0.4)
            self.until(0.8)
            self.play(FadeIn(scores), caps[2].animate.set_color(T.SUCCESS), run_time=0.5)
            w = tag("it's an auto rickshaw: no training", T.SUCCESS, 22).move_to(UP * 1.6)
            self.play(FadeIn(w), run_time=0.3)
        self.clear()


class Uses(MLReel):
    def construct(self):
        h = heading("Where CLIP shows up")
        u = VGroup(*[tag(t, T.SUCCESS, 24) for t in ("image search", "Stable Diffusion's text encoder", "content moderation",
                                                     "vision side of multimodal chatbots")]).arrange(DOWN, buff=0.2).move_to(UP * 3.0)
        with self.voiceover("u1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.1, 0.3, 0.5, 0.7)):
                self.until(f)
                self.play(FadeIn(u[i], shift=UP * 0.1), run_time=0.35)
        lim = VGroup(tag("biases from web data", T.FAILURE, 24), tag("weak at counting + positions", T.FAILURE, 24)).arrange(DOWN, buff=0.15)
        lim.move_to(UP * 0.6)
        with self.voiceover("l1"):
            self.play(FadeIn(lim[0]), run_time=0.4)
            self.until(0.4)
            self.play(FadeIn(lim[1]), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Image + text encoders", T.NORMAL), ("One shared space", T.SUCCESS),
                          ("Contrastive training", T.PROGRESS), ("Zero-shot classification", T.FAILURE)],
                   "o2", "How would you use CLIP to sort photos into\nfood, selfies and documents, with no training?",
                   "Multimodal LLMs: vision + language", 62)
