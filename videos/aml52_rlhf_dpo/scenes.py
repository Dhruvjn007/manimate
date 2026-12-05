"""AI/ML Playlist #52: RLHF, DPO and alignment explained (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag, varrow
from common.ml import MLReel, series_badge

T.apply(vertical=True)


def box(t, c, w=3.2, h=0.7, size=22):
    return Step(t, width=w, height=h, size=size, color=c)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(52).move_to(UP * 4.9)
        q = tag("How do I deal with cockroaches?", T.NORMAL, 24).move_to(UP * 4.1)
        a = tag("A: Seal cracks, keep food covered, use gel bait...", T.SUCCESS, 20)
        b = tag("B: Obviously, anyone knows... (rambles for 400 words)", T.FAILURE, 20)
        for x in (a, b):
            if x.width > 7.1:
                x.scale_to_fit_width(7.1)
        VGroup(a, b).arrange(DOWN, buff=0.2).move_to(UP * 3.0)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(q), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(a), run_time=0.4)
            self.until(0.55)
            self.play(FadeIn(b), run_time=0.4)
        with self.voiceover("h2"):
            hhh = VGroup(*[tag(t, T.PROGRESS, 26) for t in ("helpful", "honest", "harmless")]).arrange(RIGHT, buff=0.2)
            hhh.move_to(UP * 1.6)
            self.play(LaggedStart(*[FadeIn(x) for x in hhh], lag_ratio=0.3), run_time=0.9)
            self.until(0.6)
            t = VGroup(big_text("RLHF", T.SUCCESS, 48), label("reinforcement learning from human feedback", size=22,
                                                               color=T.MUTED)).arrange(DOWN, buff=0.1).move_to(UP * 0.2)
            self.play(Write(t[0]), FadeIn(t[1]), run_time=0.7)
        self.clear()


class RLHF(MLReel):
    def construct(self):
        s1 = box("1. SFT model writes answers", T.NORMAL).move_to(UP * 4.3)
        ans = VGroup(*[tag(x, T.NORMAL, 22) for x in ("A", "B", "C")]).arrange(RIGHT, buff=0.3).move_to(UP * 3.4)
        with self.voiceover("r1"):
            self.play(FadeIn(s1), run_time=0.4)
            self.until(0.4)
            self.play(LaggedStart(*[FadeIn(x) for x in ans], lag_ratio=0.2), run_time=0.6)
        s2 = box("2. Humans rank: A > C > B", T.PROGRESS).move_to(UP * 2.4)
        with self.voiceover("r2"):
            self.play(FadeIn(s2, shift=DOWN * 0.1), run_time=0.5)
            self.play(ans[0].animate.set_color(T.SUCCESS), ans[1].animate.set_color(T.FAILURE), run_time=0.4)
        s3 = box("3. Train a reward model", T.SUCCESS).move_to(UP * 1.4)
        rm = label("answer → score 8.7", size=22, color=T.SUCCESS).next_to(s3, DOWN, buff=0.12)
        with self.voiceover("r3"):
            self.play(FadeIn(s3, shift=DOWN * 0.1), run_time=0.5)
            self.until(0.5)
            self.play(FadeIn(rm), run_time=0.4)
        s4 = box("4. RL (PPO): chase higher scores", T.FAILURE).move_to(UP * 0.0)
        loop = CurvedArrow(s4.get_right() + RIGHT * 0.1, s3.get_right() + RIGHT * 0.1, angle=PI / 2, color=T.FAILURE)
        with self.voiceover("r4"):
            self.play(FadeIn(s4, shift=DOWN * 0.1), run_time=0.5)
            self.until(0.4)
            self.play(Create(loop), run_time=0.7)
            ll = label("write → score → nudge", size=22, color=T.FAILURE).move_to(DOWN * 0.8)
            self.play(FadeIn(ll), run_time=0.3)
        self.clear()


class Hack(MLReel):
    def construct(self):
        h = heading("Reward hacking")
        bars = VGroup()
        for name, ln, sc in (("short, correct", 0.8, 6.1), ("padded, verbose", 2.6, 8.9)):
            bars.add(VGroup(label(name, size=22, color=T.MUTED).set_width(min(2.4, 0.16 * len(name))),
                            Rectangle(width=ln, height=0.35, stroke_width=0, fill_color=T.NORMAL, fill_opacity=0.8),
                            label(f"reward {sc}", size=22, color=T.SUCCESS if sc > 8 else T.FG)).arrange(RIGHT, buff=0.2))
        bars.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(UP * 3.3)
        if bars.width > 7.0:
            bars.scale_to_fit_width(7.0)
        with self.voiceover("k1"):
            self.play(Write(h), run_time=0.4)
            self.until(0.15)
            self.play(LaggedStart(*[FadeIn(b) for b in bars], lag_ratio=0.4), run_time=1.0)
            self.until(0.45)
            self.play(Circumscribe(bars[1], color=T.FAILURE), run_time=0.7)
            self.until(0.7)
            kl = tag("penalty: don't drift far from the original", T.PROGRESS, 22).move_to(UP * 1.5)
            self.play(FadeIn(kl), run_time=0.4)
        self.clear()


class DPO(MLReel):
    def construct(self):
        t = VGroup(big_text("DPO (2023)", T.SUCCESS, 44), label("direct preference optimisation", size=24, color=T.MUTED))
        t.arrange(DOWN, buff=0.1).move_to(UP * 4.2)
        skip = VGroup(tag("reward model", T.MUTED, 24), tag("RL loop", T.MUTED, 24)).arrange(RIGHT, buff=0.4).move_to(UP * 3.0)
        strikes = VGroup(*[Line(s.get_left(), s.get_right(), color=T.FAILURE, stroke_width=5) for s in skip])
        with self.voiceover("d1"):
            self.play(Write(t[0]), FadeIn(t[1]), run_time=0.7)
            self.until(0.4)
            self.play(FadeIn(skip), run_time=0.3)
            self.play(Create(strikes), run_time=0.5)
        pairv = VGroup(VGroup(tag("chosen", T.SUCCESS, 24), label("probability ↑", size=24, color=T.SUCCESS)).arrange(RIGHT, buff=0.2),
                       VGroup(tag("rejected", T.FAILURE, 24), label("probability ↓", size=24, color=T.FAILURE)).arrange(RIGHT, buff=0.2))
        pairv.arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to(UP * 1.6)
        with self.voiceover("d2"):
            self.play(FadeIn(pairv[0]), run_time=0.4)
            self.until(0.25)
            self.play(FadeIn(pairv[1]), run_time=0.4)
            ref = label("relative to a frozen reference model", size=22, color=T.MUTED).move_to(UP * 0.6)
            self.until(0.45)
            self.play(FadeIn(ref), run_time=0.3)
            self.until(0.7)
            w = VGroup(*[tag(x, T.SUCCESS, 22) for x in ("simpler", "cheaper", "stable")]).arrange(RIGHT, buff=0.15).move_to(DOWN * 0.3)
            self.play(FadeIn(w), run_time=0.4)
        self.clear()


class AIFeedback(MLReel):
    def construct(self):
        h = heading("AI feedback")
        c = VGroup(tag("written principles", T.PROGRESS, 26), label("↓", size=34), tag("AI judges comparisons", T.NORMAL, 26),
                   label("↓", size=34), tag("scaled-up preferences", T.SUCCESS, 26)).arrange(DOWN, buff=0.12).move_to(UP * 2.8)
        with self.voiceover("a1"):
            self.play(Write(h), LaggedStart(*[FadeIn(x) for x in c], lag_ratio=0.25), run_time=1.5)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Humans compare answers", T.PROGRESS), ("Reward model learns taste", T.SUCCESS),
                          ("RL chases the reward", T.FAILURE), ("DPO: train on pairs directly", T.NORMAL)],
                   "o2", "If a chatbot were trained purely to maximise\nthumbs-up, what could go wrong?",
                   "Fine-tuning with LoRA and QLoRA", 53)
