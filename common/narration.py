"""Scene base class that drives animation timing from narration audio.

In a video's scenes.py:

    class Intro(NarratedScene):
        def construct(self):
            with self.voiceover("intro_1") as seg:     # starts the audio
                self.play(FadeIn(thing), run_time=seg.duration * 0.4)
                self.play(other_anim, run_time=1)
                self.until(0.7)                                # wait until 70% of the line
                self.play(last_thing)
            # leaving the block waits out any remaining narration (+ a short gap)

If the animations inside the block take longer than the narration, the next
segment simply starts later (a pause), never a rushed animation.
"""
import inspect
import json
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from manim import Scene

from common import theme as T


@dataclass
class Segment:
    id: str
    text: str
    audio_path: Path
    duration: float


class NarratedScene(Scene):

    def setup(self):
        # script.json lives next to the scenes.py that defines this class
        self.video_dir = Path(inspect.getfile(type(self))).resolve().parent
        script = json.loads((self.video_dir / "script.json").read_text())
        self.segments = {s["id"]: s for s in script["segments"]}
        self.timings = []  # (segment id, start time in this scene) for subtitles

    @property
    def now(self):
        return self.renderer.time

    @contextmanager
    def voiceover(self, seg_id, gap=T.SEGMENT_GAP):
        raw = self.segments[seg_id]
        if "duration" not in raw:
            raise RuntimeError(f"No audio for '{seg_id}'. Run: python -m common.tts {self.video_dir}")
        seg = Segment(seg_id, raw["text"], self.video_dir / raw["audio_path"], raw["duration"])
        start = self.now
        self._seg = (start, seg.duration)
        self.add_sound(str(seg.audio_path))
        self.timings.append({"id": seg_id, "start": round(start, 3), "duration": seg.duration})
        yield seg
        remaining = seg.duration - (self.now - start)
        if remaining > 0:
            self.wait(remaining)
        if gap:
            self.wait(gap)

    def until(self, fraction):
        """Inside a voiceover block: wait until `fraction` (0-1) of the current line
        has been spoken. Does nothing if we're already past that point."""
        start, duration = self._seg
        remaining = start + fraction * duration - self.now
        if remaining > 0.01:
            self.wait(remaining)

    def tear_down(self):
        out = self.video_dir / "output" / "timings"
        out.mkdir(parents=True, exist_ok=True)
        data = {"scene": type(self).__name__, "length": round(self.now, 3), "segments": self.timings}
        (out / f"{type(self).__name__}.json").write_text(json.dumps(data, indent=2) + "\n")
