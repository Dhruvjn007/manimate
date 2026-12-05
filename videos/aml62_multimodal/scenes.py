"""AI/ML Playlist #62: Multimodal LLMs: how vision + language models work (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def bill(s=1.0):
    r = RoundedRectangle(width=2.2 * s, height=2.8 * s, corner_radius=0.08, stroke_color=T.FG, stroke_width=2, fill_color=T.PANEL,
                         fill_opacity=1)
    lines = VGroup(*[label(t, size=int(18 * s), color=T.FG) for t in ("Masala dosa  ₹180", "Paneer tikka ₹260", "Gulab jamun ₹90",
                                                                      "Chai x3      ₹90", "Total        ₹620")])
    lines.arrange(DOWN, buff=0.12 * s, aligned_edge=LEFT)
    if lines.width > r.width - 0.25:
        lines.scale_to_fit_width(r.width - 0.25)
    lines.move_to(r)
    return VGroup(r, lines)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(62).move_to(UP * 4.9)
        b = bill().move_to(UP * 3.0 + LEFT * 1.9)
        q = tag("split by 3, I skipped dessert", T.NORMAL, 22).move_to(UP * 3.6 + RIGHT * 1.6)
        a = tag("You: ₹177 · others: ₹222 each", T.SUCCESS, 20).move_to(UP * 2.6 + RIGHT * 1.6)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(b), run_time=0.6)
            self.until(0.3)
            self.play(FadeIn(q), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(a), run_time=0.4)
            self.until(0.8)
            t = big_text("How does an LLM see?", T.PROGRESS, 36).move_to(UP * 0.8)
            self.play(Write(t), run_time=0.5)
        self.clear()


class Patches(MLReel):
    def construct(self):
        h = heading("Cut into patches")
        b = bill(1.0).move_to(UP * 3.0 + LEFT * 1.8)
        grid = VGroup()
        for i in range(1, 4):
            grid.add(Line(b[0].get_corner(UL) + RIGHT * 2.2 * i / 4, b[0].get_corner(DL) + RIGHT * 2.2 * i / 4, color=T.PROGRESS,
                          stroke_width=2))
        for i in range(1, 5):
            grid.add(Line(b[0].get_corner(UL) + DOWN * 2.8 * i / 5, b[0].get_corner(UR) + DOWN * 2.8 * i / 5, color=T.PROGRESS,
                          stroke_width=2))
        vecs = VGroup(*[VGroup(*[Square(0.14, stroke_width=0.5, stroke_color=T.BG, fill_color=T.PROGRESS,
                                        fill_opacity=0.3 + 0.12 * ((i + j) % 5)) for j in range(4)]).arrange(DOWN, buff=0.01)
                        for i in range(10)]).arrange(RIGHT, buff=0.06).move_to(UP * 3.0 + RIGHT * 1.9)
        vl = label("patch vectors", size=20, color=T.PROGRESS).next_to(vecs, DOWN, buff=0.12)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(b), run_time=0.5)
            self.until(0.35)
            self.play(Create(grid), run_time=0.8)
            pl = label("14×14 px each", size=20, color=T.PROGRESS).next_to(b, DOWN, buff=0.12)
            self.play(FadeIn(pl), run_time=0.3)
        with self.voiceover("p2"):
            self.play(LaggedStart(*[FadeIn(v, shift=RIGHT * 0.1) for v in vecs], lag_ratio=0.08), FadeIn(vl), run_time=1.0)
            self.until(0.5)
            vit = tag("vision transformer: patches attend to each other", T.NORMAL, 20).move_to(UP * 1.0)
            self.play(FadeIn(vit), run_time=0.4)
        self.clear()


class Projector(MLReel):
    def construct(self):
        h = heading("Into the LLM")
        vecs = VGroup(*[Square(0.3, stroke_width=1, stroke_color=T.PROGRESS, fill_color=T.PROGRESS, fill_opacity=0.5) for _ in range(6)])
        vecs.arrange(RIGHT, buff=0.06).move_to(UP * 4.0 + LEFT * 1.6)
        proj = Step("projector", width=2.0, height=0.6, size=22, color=T.SUCCESS).move_to(UP * 4.0 + RIGHT * 1.9)
        ar = Arrow(vecs.get_right(), proj.get_left(), buff=0.1, color=T.MUTED, stroke_width=3)
        with self.voiceover("j1"):
            self.play(Write(h), FadeIn(vecs), run_time=0.5)
            self.play(GrowArrow(ar), FadeIn(proj), run_time=0.5)
            self.until(0.6)
            it = label("→ image tokens", size=24, color=T.SUCCESS).next_to(proj, DOWN, buff=0.15)
            self.play(FadeIn(it), run_time=0.3)
        seq = VGroup(*[mono_tag("img", T.SUCCESS, 18) for _ in range(5)],
                     *[mono_tag(w, T.NORMAL, 18) for w in ("split", "by", "3", "...")]).arrange(RIGHT, buff=0.05)
        if seq.width > 7.1:
            seq.scale_to_fit_width(7.1)
        seq.move_to(UP * 2.3)
        llm = Step("LLM", width=4.0, height=0.9, size=28, color=T.NORMAL).move_to(UP * 1.0)
        out = tag("You: ₹177 · others: ₹222", T.SUCCESS, 22).move_to(DOWN * 0.2)
        with self.voiceover("j2"):
            self.play(LaggedStart(*[FadeIn(s) for s in seq], lag_ratio=0.08), run_time=0.9)
            self.play(FadeIn(llm), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(out, shift=DOWN * 0.1), run_time=0.4)
        self.clear()


class Training(MLReel):
    def construct(self):
        h = heading("Training in stages")
        s1 = VGroup(tag("1. align", T.PROGRESS, 26), label("millions of image + caption pairs", size=22)).arrange(DOWN, buff=0.1)
        s2 = VGroup(tag("2. instruction-tune", T.SUCCESS, 26), label("questions about charts, receipts, screenshots", size=22)).arrange(DOWN, buff=0.1)
        VGroup(s1, s2).arrange(DOWN, buff=0.45).move_to(UP * 3.0)
        with self.voiceover("t1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.2)
            self.play(FadeIn(s1, shift=UP * 0.1), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(s2, shift=UP * 0.1), run_time=0.5)
        self.clear()


class Notes(MLReel):
    def construct(self):
        h = heading("Good to know")
        n1 = tag("1 image = hundreds–thousands of tokens", T.FAILURE, 22).move_to(UP * 3.7)
        n2 = tag("newest models: text + images + audio from the start", T.SUCCESS, 20).move_to(UP * 2.7)
        with self.voiceover("n1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.1)
            self.play(FadeIn(n1), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(n2), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Image → patches", T.PROGRESS), ("Vision encoder", T.NORMAL), ("Projector → image tokens", T.SUCCESS),
                          ("LLM reads them with text", T.FAILURE)],
                   "o2", "Why might a multimodal model misread\ntiny text in a photo?",
                   "Speech-to-text with Whisper, and TTS", 63)
