"""AI/ML Playlist #54: Quantization: running LLMs on your laptop (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Table, big_text, tag, mono_tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(54).move_to(UP * 4.9)
        ram = Rectangle(width=4.0, height=0.7, stroke_color=T.FG, stroke_width=2).move_to(UP * 3.6)
        rl = label("laptop RAM: 8 GB", size=22, color=T.MUTED).next_to(ram, UP, buff=0.1)
        m16 = Rectangle(width=5.4, height=0.5, stroke_width=0, fill_color=T.FAILURE, fill_opacity=0.7)
        m16.move_to(ram.get_left() + RIGHT * 2.7 + DOWN * 1.0)
        m16l = label("16-bit 7B model: 14 GB", size=22, color=T.FAILURE).next_to(m16, DOWN, buff=0.1)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Create(ram), FadeIn(rl), run_time=0.6)
            self.until(0.3)
            self.play(GrowFromEdge(m16, LEFT), FadeIn(m16l), run_time=0.8)
            self.until(0.85)
            x = tag("won't load", T.FAILURE, 24).move_to(UP * 1.5)
            self.play(FadeIn(x), run_time=0.3)
        with self.voiceover("h2"):
            m4 = Rectangle(width=2.0, height=0.5, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.8).move_to(ram).align_to(ram, LEFT)
            m4.shift(RIGHT * 0.05)
            self.play(ReplacementTransform(m16, m4), Transform(m16l, label("4-bit: ~4 GB", size=22, color=T.SUCCESS)
                                                                 .next_to(ram, DOWN, buff=0.15)), FadeOut(x), run_time=1.0)
            self.until(0.6)
            t = big_text("Quantization", T.SUCCESS, 44).move_to(UP * 1.4)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Bits(MLReel):
    def construct(self):
        h = heading("Fewer bits per weight")
        rows = VGroup()
        for name, b, col in (("FP32", 32, T.MUTED), ("FP16", 16, T.NORMAL), ("INT8", 8, T.PROGRESS), ("INT4", 4, T.SUCCESS)):
            cells = VGroup(*[Square(0.14, stroke_width=0.5, stroke_color=T.BG, fill_color=col, fill_opacity=0.85) for _ in range(b)])
            cells.arrange(RIGHT, buff=0.02)
            rows.add(VGroup(label(name, size=22, color=col).set_width(0.7), cells,
                            label(f"{b // 8 if b >= 8 else 0.5:g} B", size=22, color=T.MUTED)).arrange(RIGHT, buff=0.2))
        rows.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(UP * 3.2)
        with self.voiceover("b1"):
            self.play(Write(h), run_time=0.4)
            for i, f in enumerate((0.1, 0.35, 0.55, 0.75)):
                self.until(f)
                self.play(FadeIn(rows[i], shift=RIGHT * 0.1), run_time=0.35)
        f = Text("memory = params × bits / 8", font=T.FONT, font_size=34, color=T.PROGRESS).move_to(UP * 1.0)
        ex = Text("7B × 4 / 8 = 3.5 GB", font=T.FONT, font_size=32, color=T.SUCCESS).move_to(UP * 0.1)
        with self.voiceover("b2"):
            self.play(Write(f), run_time=0.8)
            self.until(0.5)
            self.play(Write(ex), run_time=0.7)
        self.clear()


class Snap(MLReel):
    def construct(self):
        h = heading("16 levels")
        line = NumberLine(x_range=[-1, 1, 0.25], length=6.4, color=T.MUTED, include_numbers=False).move_to(UP * 3.2)
        levels = VGroup(*[Line(UP * 0.18, DOWN * 0.18, color=T.SUCCESS, stroke_width=2).move_to(line.n2p(-1 + i * 2 / 15))
                          for i in range(16)])
        vals = [-0.83, -0.41, -0.12, 0.07, 0.33, 0.58, 0.91, -0.66]
        dots = VGroup(*[Dot(line.n2p(v) + UP * 0.45, radius=0.08, color=T.PROGRESS) for v in vals])
        with self.voiceover("s1"):
            self.play(Write(h), Create(line), run_time=0.6)
            self.play(FadeIn(dots), run_time=0.4)
            self.until(0.35)
            self.play(LaggedStart(*[Create(l) for l in levels], lag_ratio=0.05), run_time=0.8)
            snapped = [round((v + 1) / (2 / 15)) * (2 / 15) - 1 for v in vals]
            self.until(0.7)
            self.play(*[d.animate.move_to(line.n2p(s)) for d, s in zip(dots, snapped)], run_time=0.8)
        ints = VGroup(*[mono_tag(str(int(round((v + 1) / (2 / 15)))), T.SUCCESS, 20) for v in vals]).arrange(RIGHT, buff=0.1)
        ints.move_to(UP * 1.8)
        sc = mono_tag("scale = 0.133", T.PROGRESS, 22).next_to(ints, DOWN, buff=0.25)
        with self.voiceover("s2"):
            self.play(FadeIn(ints), FadeIn(sc), run_time=0.6)
            self.until(0.4)
            f = Text("weight ≈ int × scale", font=T.FONT, font_size=30, color=T.FG).move_to(UP * 0.3)
            self.play(Write(f), run_time=0.7)
            self.until(0.7)
            t = tag("a little precision lost, meaning kept", T.SUCCESS, 22).move_to(DOWN * 0.6)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Quality(MLReel):
    def construct(self):
        h = heading("Quality vs bits")
        tb = Table(["bits", "quality"], [["8-bit", "almost lossless"], ["4-bit", "small drop, worth it"], ["≤ 3-bit", "noticeably worse"]],
                   col_w=[2.0, 4.4], row_h=0.85, size=28).move_to(UP * 2.9)
        with self.voiceover("q1"):
            self.play(Write(h), FadeIn(tb.rows[0]), run_time=0.5)
            for i, f in enumerate((0.05, 0.3, 0.6)):
                self.until(f)
                self.play(FadeIn(tb.rows[i + 1], shift=UP * 0.1), run_time=0.4)
            self.play(tb.highlight(2, T.SUCCESS, 0.25), run_time=0.4)
        self.clear()


class Code(MLReel):
    def construct(self):
        h = heading("Try it")
        oll = VGroup(label("Ollama", size=26, color=T.SUCCESS), mono_tag("ollama run llama3.2", T.SUCCESS, 24)).arrange(DOWN, buff=0.15)
        oll.move_to(UP * 3.6)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(oll), run_time=0.7)
            d = label("downloads a 4-bit model, starts a chat", size=22, color=T.MUTED).next_to(oll, DOWN, buff=0.15)
            self.play(FadeIn(d), run_time=0.3)
        lc = VGroup(label("llama.cpp", size=26, color=T.NORMAL),
                    mono_tag("./llama-quantize model-f16.gguf model-q4.gguf Q4_K_M", T.NORMAL, 18),
                    mono_tag('./llama-cli -m model-q4.gguf -p "Explain UPI"', T.NORMAL, 18)).arrange(DOWN, buff=0.15)
        lc.move_to(UP * 1.2)
        with self.voiceover("c2"):
            self.play(FadeIn(lc), run_time=0.7)
            self.until(0.65)
            f = VGroup(tag("GGUF", T.PROGRESS, 22), tag("GPTQ", T.PROGRESS, 22), tag("AWQ", T.PROGRESS, 22)).arrange(RIGHT, buff=0.2)
            f.move_to(DOWN * 0.4)
            self.play(FadeIn(f), run_time=0.4)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Fewer bits per weight", T.NORMAL), ("params × bits / 8", T.PROGRESS),
                          ("4-bit: small quality cost", T.SUCCESS), ("Ollama / llama.cpp", T.FAILURE)],
                   "o2", "Roughly how much memory does a 70B\nmodel need at 4 bits?",
                   "Mixture of Experts (MoE)", 55)
