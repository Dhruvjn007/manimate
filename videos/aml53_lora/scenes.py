"""AI/ML Playlist #53: Fine-tuning with LoRA and QLoRA (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)


def mat(w, h, color, text=None, opacity=0.25):
    r = Rectangle(width=w, height=h, stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=opacity)
    g = VGroup(r)
    if text:
        g.add(label(text, size=28, color=color).move_to(r))
    return g


class Hook(MLReel):
    def construct(self):
        badge = series_badge(53).move_to(UP * 4.9)
        parts = VGroup()
        for name, h, col in (("weights", 0.6, T.NORMAL), ("gradients", 0.6, T.PROGRESS), ("Adam states", 1.2, T.FAILURE)):
            r = Rectangle(width=2.6, height=h, stroke_width=0, fill_color=col, fill_opacity=0.75)
            parts.add(VGroup(r, label(name, size=22).move_to(r)))
        parts.arrange(UP, buff=0.04).move_to(UP * 3.0)
        gb = label("> 100 GB of GPU memory", size=28, color=T.FAILURE).next_to(parts, DOWN, buff=0.25)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), run_time=0.3)
            self.until(0.35)
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.1) for p in parts], lag_ratio=0.3), run_time=1.0)
            self.until(0.8)
            self.play(FadeIn(gb), run_time=0.4)
        with self.voiceover("h2"):
            t = big_text("LoRA", T.SUCCESS, 56).move_to(UP * 0.4)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Idea(MLReel):
    def construct(self):
        h = heading("Low-rank adaptation")
        W = mat(2.6, 2.6, T.MUTED, "W").move_to(UP * 2.7 + LEFT * 1.8)
        lock = label("frozen", size=24, color=T.MUTED).next_to(W, DOWN, buff=0.15)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(W), run_time=0.6)
            self.until(0.5)
            self.play(FadeIn(lock), run_time=0.4)
        B = mat(0.35, 2.6, T.SUCCESS, None, 0.5).move_to(UP * 2.7 + RIGHT * 1.0)
        A = mat(2.6, 0.35, T.SUCCESS, None, 0.5).next_to(B, RIGHT, buff=0.15).align_to(B, UP)
        A.scale_to_fit_width(1.6).align_to(B, UP).next_to(B, RIGHT, buff=0.15)
        bl = label("B", size=26, color=T.SUCCESS).next_to(B, LEFT, buff=0.08)
        al = label("A", size=26, color=T.SUCCESS).next_to(A, DOWN, buff=0.08)
        plus = label("+", size=40).move_to((W.get_right() + B.get_left()) / 2 + LEFT * 0.15)
        f = Text("y = Wx + BAx", font=T.FONT, font_size=38, color=T.FG).move_to(UP * 0.5)
        with self.voiceover("l2"):
            self.play(FadeIn(plus), FadeIn(B), FadeIn(bl), FadeIn(A), FadeIn(al), run_time=0.8)
            r = label("rank r = 8", size=24, color=T.SUCCESS).next_to(A, UP, buff=0.12)
            self.until(0.45)
            self.play(FadeIn(r), run_time=0.3)
            self.until(0.75)
            self.play(Write(f), run_time=0.7)
        with self.voiceover("l3"):
            n = VGroup(label("W: 16,777,216 frozen", size=26, color=T.MUTED),
                       label("B, A: 65,536 trainable  (0.4%)", size=26, color=T.SUCCESS)).arrange(DOWN, buff=0.15)
            n.move_to(DOWN * 0.6)
            self.play(FadeIn(n[0]), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(n[1]), run_time=0.4)
        self.clear()


class Merge(MLReel):
    def construct(self):
        h = heading("Merge or swap")
        f = Text("W' = W + BA", font=T.FONT, font_size=40, color=T.SUCCESS).move_to(UP * 3.8)
        zero = tag("no extra slowdown", T.SUCCESS, 24).move_to(UP * 3.0)
        with self.voiceover("m1"):
            self.play(Write(h), Write(f), run_time=0.8)
            self.play(FadeIn(zero), run_time=0.3)
            self.until(0.5)
            base = mat(2.0, 1.0, T.MUTED, "base model").move_to(UP * 1.4)
            ads = VGroup(*[tag(t, c, 22) for t, c in (("notices: 8 MB", T.SUCCESS), ("legal: 8 MB", T.NORMAL),
                                                     ("Hinglish: 8 MB", T.PROGRESS))]).arrange(RIGHT, buff=0.15).move_to(UP * 0.1)
            self.play(FadeIn(base), LaggedStart(*[FadeIn(a, shift=UP * 0.1) for a in ads], lag_ratio=0.25), run_time=1.0)
        self.clear()


class QLoRA(MLReel):
    def construct(self):
        h = heading("QLoRA")
        b16 = mat(3.0, 1.2, T.NORMAL, "16-bit base").move_to(UP * 3.5 + LEFT * 1.6)
        b4 = mat(0.75, 1.2, T.NORMAL, None).move_to(UP * 3.5 + RIGHT * 1.6)
        b4l = label("4-bit", size=24, color=T.NORMAL).next_to(b4, DOWN, buff=0.1)
        ar = Arrow(b16.get_right(), b4.get_left(), buff=0.15, color=T.MUTED)
        with self.voiceover("q1"):
            self.play(Write(h), FadeIn(b16), run_time=0.5)
            self.until(0.2)
            self.play(GrowArrow(ar), TransformFromCopy(b16[0], b4), FadeIn(b4l), run_time=0.8)
            x4 = label("~4× smaller", size=24, color=T.SUCCESS).next_to(ar, UP, buff=0.1)
            self.play(FadeIn(x4), run_time=0.3)
            self.until(0.5)
            ad = mat(0.5, 0.5, T.SUCCESS, None, 0.6).next_to(b4, UP, buff=0.05)
            adl = label("+ LoRA", size=22, color=T.SUCCESS).next_to(ad, RIGHT, buff=0.1)
            self.play(FadeIn(ad), FadeIn(adl), run_time=0.4)
            self.until(0.75)
            c = tag("7B fine-tune on a free Colab GPU", T.PROGRESS, 24).move_to(UP * 1.4)
            self.play(FadeIn(c), run_time=0.4)
        self.clear()


CODE = """from peft import LoraConfig, get_peft_model

config = LoraConfig(r=8, lora_alpha=16,
                    target_modules=["q_proj", "v_proj"],
                    lora_dropout=0.05, task_type="CAUSAL_LM")
model = get_peft_model(base_model, config)
model.print_trainable_parameters()   # ~0.1% trainable

# QLoRA: load base_model with
#   BitsAndBytesConfig(load_in_4bit=True)"""


class Code(MLReel):
    def construct(self):
        h = heading("With Hugging Face PEFT")
        code = CodeBlock(CODE, size=19, title="lora.py").move_to(UP * 2.6)
        code.shift(UP * min(0, 4.3 - code.get_top()[1]))
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus([2, 3, 4]), run_time=0.4)
            self.until(0.75)
            self.play(code.focus(5, T.SUCCESS), run_time=0.3)
        with self.voiceover("c2"):
            self.play(code.focus(6, T.SUCCESS), run_time=0.3)
            self.until(0.5)
            self.play(code.focus([8, 9], T.PROGRESS), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Freeze W", T.MUTED), ("Learn low-rank BA", T.SUCCESS), ("Tiny, mergeable adapters", T.NORMAL),
                          ("QLoRA: 4-bit base", T.PROGRESS)],
                   "o2", "Why can a LoRA adapter be merged into\nthe base weights with zero extra latency?",
                   "Quantization: running LLMs on your laptop", 54)
