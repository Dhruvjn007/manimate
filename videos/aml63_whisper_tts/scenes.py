"""AI/ML Playlist #63: Text-to-speech and speech-to-text with Whisper (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math
from manim import *  # noqa: F403

from common import theme as T
from common.components import Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)


def waveform(width=6.0, y=0.0, color=T.NORMAL):
    xs = np.linspace(-width / 2, width / 2, 240)
    pts = [np.array([x, y + 0.6 * math.sin(9 * x) * math.exp(-((x % 2) - 1) ** 2 * 1.5) * (0.5 + 0.5 * math.sin(2.3 * x)), 0])
           for x in xs]
    return VMobject(color=color, stroke_width=2.5).set_points_smoothly(pts)


def spectrogram(cols=24, rows=10, cell=0.22):
    rnd = np.random.default_rng(5)
    g = VGroup()
    for c in range(cols):
        burst = 0.5 + 0.5 * math.sin(c * 0.7)
        for r in range(rows):
            v = max(0.0, min(1.0, burst * math.exp(-r / 4.0) + rnd.normal(0, 0.12)))
            g.add(Square(cell, stroke_width=0, fill_color=interpolate_color(ManimColor("#1B2233"), ManimColor(T.PROGRESS), v),
                         fill_opacity=1).move_to([c * cell, r * cell, 0]))
    return g.center()


class Hook(MLReel):
    def construct(self):
        badge = series_badge(63).move_to(UP * 4.9)
        note = tag("this voice is AI-generated", T.PROGRESS, 28).move_to(UP * 4.0)
        a = VGroup(tag("speech", T.NORMAL, 26), label("⇄", size=40), tag("text", T.SUCCESS, 26)).arrange(RIGHT, buff=0.4).move_to(UP * 2.6)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(note), run_time=0.5)
            self.play(Create(waveform(6.0, 1.4, T.PROGRESS)), run_time=1.0)
            self.until(0.6)
            self.play(FadeIn(a), run_time=0.5)
        self.clear()


class Spectrogram(MLReel):
    def construct(self):
        h = heading("Audio → picture")
        w = waveform(6.4, 3.6)
        wl = label("waveform: 16,000 numbers / second", size=22, color=T.MUTED).next_to(w, DOWN, buff=0.4)
        with self.voiceover("s1"):
            self.play(Write(h), Create(w), run_time=1.0)
            self.play(FadeIn(wl), run_time=0.3)
        sp = spectrogram().move_to(UP * 0.9)
        xl = label("time →", size=20, color=T.MUTED).next_to(sp, DOWN, buff=0.08)
        yl = label("pitch →", size=20, color=T.MUTED).rotate(PI / 2).next_to(sp, LEFT, buff=0.08)
        with self.voiceover("s2"):
            self.play(FadeOut(wl), FadeIn(sp, lag_ratio=0.002), FadeIn(xl), FadeIn(yl), run_time=1.0)
            self.until(0.6)
            t = tag("log-mel spectrogram", T.PROGRESS, 24).move_to(DOWN * 0.8)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Whisper(MLReel):
    def construct(self):
        h = heading("Whisper")
        sp = spectrogram(14, 8, 0.16).move_to(UP * 3.8 + LEFT * 2.4)
        enc = Step("encoder", width=1.8, height=0.7, size=22, color=T.NORMAL).move_to(UP * 3.8 + RIGHT * 0.4)
        dec = Step("decoder", width=1.8, height=0.7, size=22, color=T.SUCCESS).move_to(UP * 2.6 + RIGHT * 0.4)
        a1 = Arrow(sp.get_right(), enc.get_left(), buff=0.1, color=T.MUTED, stroke_width=3)
        a2 = Arrow(enc.get_bottom(), dec.get_top(), buff=0.06, color=T.MUTED, stroke_width=3)
        toks = VGroup(*[mono_tag(t, T.SUCCESS, 20) for t in ("aaj", "ka", "lecture", "...")]).arrange(RIGHT, buff=0.06)
        toks.next_to(dec, DOWN, buff=0.3)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(sp), run_time=0.5)
            self.play(GrowArrow(a1), FadeIn(enc), run_time=0.5)
            self.until(0.5)
            self.play(GrowArrow(a2), FadeIn(dec), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(t, shift=DOWN * 0.1) for t in toks], lag_ratio=0.3), run_time=0.8)
        with self.voiceover("w2"):
            d = VGroup(tag("680,000 hours of audio", T.PROGRESS, 22), tag("many languages", T.NORMAL, 22),
                       tag("translate → English", T.SUCCESS, 22), tag("timestamps", T.SUCCESS, 22))
            d.arrange_in_grid(2, 2, buff=0.18).move_to(UP * 0.2)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.1) for x in d], lag_ratio=0.3), run_time=1.4)
        self.clear()


class TTS(MLReel):
    def construct(self):
        h = heading("Text → speech")
        chain = VGroup(tag("\"Namaste\"", T.NORMAL, 24), tag("/n ə m ə s t eː/", T.PROGRESS, 22),
                       Step("acoustic model", width=2.6, height=0.6, size=20, color=T.SUCCESS)).arrange(DOWN, buff=0.45)
        chain.move_to(UP * 3.2)
        arrs = VGroup(*[Arrow(chain[i].get_bottom(), chain[i + 1].get_top(), buff=0.06, color=T.MUTED, stroke_width=3) for i in range(2)])
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(chain[0]), run_time=0.5)
            self.until(0.2)
            self.play(GrowArrow(arrs[0]), FadeIn(chain[1]), run_time=0.5)
            pl = label("phonemes", size=20, color=T.PROGRESS).next_to(chain[1], RIGHT, buff=0.15)
            self.play(FadeIn(pl), run_time=0.2)
            self.until(0.5)
            self.play(GrowArrow(arrs[1]), FadeIn(chain[2]), run_time=0.5)
        sp = spectrogram(16, 6, 0.14).move_to(UP * 0.9 + LEFT * 1.8)
        voc = Step("vocoder", width=1.6, height=0.6, size=20, color=T.NORMAL).move_to(UP * 0.9 + RIGHT * 0.6)
        w = waveform(1.6, 0.9, T.SUCCESS).move_to(UP * 0.9 + RIGHT * 2.6)
        with self.voiceover("t2"):
            self.play(FadeIn(sp), run_time=0.4)
            self.play(FadeIn(voc), Create(w), run_time=0.8)
            self.until(0.55)
            c = tag("voice cloning: powerful, easy to misuse", T.FAILURE, 22).move_to(DOWN * 0.5)
            self.play(FadeIn(c), run_time=0.4)
        self.clear()


CODE = """import whisper

model = whisper.load_model("small")
result = model.transcribe("lecture.mp3")
print(result["text"])

for seg in result["segments"]:
    print(seg["start"], seg["end"], seg["text"])"""


class Code(MLReel):
    def construct(self):
        h = heading("Whisper in Python")
        code = CodeBlock(CODE, size=21, title="transcribe.py").move_to(UP * 2.9)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            for i, f in zip((2, 3, 4, 6), (0.1, 0.25, 0.45, 0.7)):
                self.until(f)
                self.play(code.focus(i if i != 6 else [6, 7], T.SUCCESS if i == 6 else T.PROGRESS), run_time=0.3)
            s = tag("perfect for subtitles", T.SUCCESS, 24).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(s), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Audio → spectrogram", T.PROGRESS), ("Whisper: encoder–decoder", T.NORMAL),
                          ("TTS: phonemes → vocoder", T.SUCCESS), ("Voice cloning: use responsibly", T.FAILURE)],
                   "o2", "Why convert audio into a spectrogram\nbefore giving it to a transformer?",
                   "Part 8: Prompt engineering techniques", 64)
