"""How we built a one-prompt video pipeline (~6 min).

Audio:    python -m common.tts videos/one_prompt_video_pipeline
Preview:  python -m common.build videos/one_prompt_video_pipeline
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

from manim import *  # noqa: F403

from common import theme as T
from common.components import (Client, Server, Database, Cache, Queue, Step, LLM, Document, CDN,
                               CodeSnippet, ToolCard, connect, send, label, title, heading,
                               bubble, chip, text_panel)
from common.narration import NarratedScene

T.apply()


# ---------- helpers (only used in this video) ----------

def bold(text, size=34, color=T.FG):
    return Text(text, font=T.FONT, font_size=size, color=color, weight="BOLD")


def swap(old, text, size=34, color=T.FG, run_time=0.3):
    """Animation: replace a bold text with a new one in the same place."""
    return Transform(old, bold(text, size, color).move_to(old), run_time=run_time)


def outline(component, color, part="box"):
    """Animation: recolor one part's outline by animating the whole component (LESSONS #11)."""
    component.generate_target()
    getattr(component.target, part).set_stroke(color)
    return MoveToTarget(component)


def tint(tag, color):
    """Animation: recolor a chip() (box + text)."""
    tag.generate_target()
    tag.target[0].set_stroke(color).set_fill(color, opacity=0.15)
    return MoveToTarget(tag)


def waveform(width=2.2, height=0.7, seed=0, color=T.NORMAL, n=30):
    """A little audio clip: vertical bars of random height."""
    rng = np.random.RandomState(seed)
    hs = rng.uniform(0.15, 1.0, n) * np.hanning(n + 2)[1:-1] ** 0.4
    bars = VGroup(*[Line(DOWN * h * height / 2, UP * h * height / 2) for h in hs])
    bars.arrange(RIGHT, buff=width / n * 0.55).set_stroke(color, 3)
    bars.stretch_to_fit_width(width)
    return bars


def person(letter, name, color=T.NORMAL):
    head = Circle(radius=0.45, stroke_color=color, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    g = VGroup(head, bold(letter, 30, color).move_to(head))
    g.add(label(name, size=22).next_to(head, DOWN, buff=0.18))
    g.head = head
    return g


def bar(width, color, text=None, height=0.6, opacity=0.3):
    """A timeline bar with an optional name inside."""
    r = Rectangle(width=width, height=height, stroke_color=color, stroke_width=2,
                  fill_color=color, fill_opacity=opacity)
    g = VGroup(r)
    if text:
        g.add(label(text, size=20).move_to(r))
    return g


PIPE = ["Prompt", "Outline", "Script", "Voice", "Animate", "Build"]


def pipeline(y=0.6):
    """The six stages in a row, plus the arrows between them."""
    steps = VGroup(*[Step(n, width=1.55, height=0.8).move_to([-5.6 + 2.24 * i, y, 0]) for i, n in enumerate(PIPE)])
    arrows = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.05, color=T.MUTED, stroke_width=T.STROKE,
                            max_tip_length_to_length_ratio=0.4) for a, b in zip(steps[:-1], steps[1:])])
    return steps, arrows


def gate(target, direction=UP):
    """A yellow 'Approve' tag: the pipeline waits for a human here."""
    return chip("Approve", T.PROGRESS, size=18).next_to(target, direction, buff=0.45)


class Scene_(NarratedScene):
    def clear(self, run_time=0.6, keep=()):
        gone = [m for m in self.mobjects if m not in keep]
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)


# ---------- 1. Problem ----------

class Problem(Scene_):
    def construct(self):
        topic = bubble("How a load balancer works", size=30).move_to(UP * 2.5)
        goal = chip("5 minute video", T.NORMAL, size=24).next_to(topic, DOWN, buff=0.3)
        cap = label("Time spent", size=22, color=T.MUTED)
        spent = bold("1 afternoon", 32, T.SUCCESS)
        clock = VGroup(cap, spent).arrange(DOWN, buff=0.12).to_corner(UR, buff=0.5)

        with self.voiceover("p1"):
            self.play(FadeIn(topic, shift=DOWN * 0.2), run_time=0.7)
            self.until(0.4)  # "in a five minute video"
            self.play(FadeIn(goal), run_time=0.5)
            self.until(0.7)  # "an afternoon of work"
            self.play(FadeIn(clock), run_time=0.5)

        names = ["Write the script", "Record the voice", "Draw the diagrams",
                 "Animate", "Sync to the words", "Subtitles"]
        tasks = VGroup(*[chip(n, T.PROGRESS, size=26) for n in names])
        tasks.arrange_in_grid(2, 3, buff=(0.6, 0.6)).move_to(DOWN * 1.0)
        with self.voiceover("p2"):
            for i, (task, at) in enumerate(zip(tasks, (0.08, 0.25, 0.40, 0.53, 0.62, 0.86))):
                self.until(at)
                self.play(FadeIn(task, shift=UP * 0.2), swap(spent, f"Day {i + 2}", 32, T.PROGRESS), run_time=0.45)

        ask = bubble("One sentence?", color=T.PROGRESS, size=44)
        with self.voiceover("p3"):
            self.until(0.12)  # "and a week is gone"
            self.play(swap(spent, "1 week", 32, T.FAILURE), *[tint(t, T.FAILURE) for t in tasks], run_time=0.6)
            self.until(0.5)   # "a different question"
            self.play(FadeOut(tasks), FadeOut(topic), FadeOut(goal), FadeOut(clock), run_time=0.6)
            self.until(0.72)  # "from one sentence"
            self.play(FadeIn(ask, scale=0.8), run_time=0.6)

        self.clear()


# ---------- 2. Studio (analogy) ----------

class Studio(Scene_):
    def construct(self):
        crew = VGroup(person("W", "Writer"), person("V", "Voice actor"),
                      person("A", "Animator"), person("E", "Editor"))
        crew.arrange(RIGHT, buff=1.5, aligned_edge=UP).move_to(DOWN * 1.0)
        hands = VGroup(*[Arrow(a.head.get_right(), b.head.get_left(), buff=0.15, color=T.MUTED,
                               stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.15)
                         for a, b in zip(crew[:-1], crew[1:])])
        boss = person("D", "Director", T.PROGRESS).move_to(UP * 2.0)
        checks = VGroup(*[DashedLine(boss.get_bottom(), h.get_center() + UP * 0.12, color=T.PROGRESS,
                                     stroke_width=2, buff=0.15) for h in hands])

        with self.voiceover("a1"):
            for i, at in enumerate((0.13, 0.28, 0.41, 0.52)):
                self.until(at)
                new = [FadeIn(crew[i], shift=UP * 0.2)] + ([GrowArrow(hands[i - 1])] if i else [])
                self.play(*new, run_time=0.5)
            self.until(0.68)  # "and a director checks"
            self.play(FadeIn(boss, shift=DOWN * 0.2), run_time=0.5)
            self.play(LaggedStart(*[Create(c) for c in checks], lag_ratio=0.35), run_time=1.4)

        agent = LLM("AI agent").scale(1.3).move_to(RIGHT * 1.2 + DOWN * 0.2)
        book = Document("Playbook").scale(1.2).move_to(LEFT * 3.2 + DOWN * 0.2)
        link = connect(book, agent)
        with self.voiceover("a2"):
            self.until(0.3)  # "except the whole crew is one AI agent"
            self.play(FadeOut(crew), FadeOut(hands), FadeOut(boss), FadeOut(checks), FadeIn(agent), run_time=0.8)
            self.until(0.72)  # "a written playbook"
            self.play(FadeIn(book, shift=RIGHT * 0.2), GrowArrow(link), run_time=0.6)

        self.clear()


# ---------- 3. Pipeline (the anchor diagram) ----------

class Pipeline(Scene_):
    def construct(self):
        steps, arrows = pipeline()
        topic = label("how a load balancer works", size=22, color=T.PROGRESS)
        topic.next_to(steps[0], DOWN, buff=0.35, aligned_edge=LEFT)

        with self.voiceover("m1"):
            self.play(FadeIn(steps[0], shift=RIGHT * 0.2), run_time=0.6)
            self.until(0.55)  # "like... how a load balancer works"
            self.play(Write(topic), run_time=0.9)

        parts = VGroup(*[chip(n, T.NORMAL, size=18) for n in
                         ("Problem", "Analogy", "Mechanism", "Failure case", "Trade-offs")])
        parts.arrange(DOWN, buff=0.14).next_to(steps[1], DOWN, buff=0.35)
        with self.voiceover("m2"):
            self.play(FadeOut(topic), GrowArrow(arrows[0]), FadeIn(steps[1]), run_time=0.6)
            for part, at in zip(parts, (0.34, 0.46, 0.58, 0.72, 0.88)):
                self.until(at)
                self.play(FadeIn(part, shift=DOWN * 0.1), run_time=0.35)

        with self.voiceover("m3"):
            self.play(FadeOut(parts), GrowArrow(arrows[1]), FadeIn(steps[2]), run_time=0.6)
            self.play(Indicate(steps[2].body, color=T.PROGRESS, scale_factor=1.08), run_time=0.8)

        film = RoundedRectangle(width=1.5, height=0.95, corner_radius=0.12, stroke_color=T.SUCCESS,
                                stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
        film.add(Triangle(stroke_width=0, fill_color=T.SUCCESS, fill_opacity=1).rotate(-PI / 2).scale(0.22).move_to(film))
        film.next_to(steps[5], DOWN, buff=0.9)
        film_name = label("Video + subtitles", size=20).next_to(film, DOWN, buff=0.15)
        out = Arrow(steps[5].get_bottom(), film.get_top(), buff=0.08, color=T.MUTED, stroke_width=T.STROKE,
                    max_tip_length_to_length_ratio=0.2)
        with self.voiceover("m4"):
            for i, at in ((3, 0.03), (4, 0.3), (5, 0.6)):
                self.until(at)
                self.play(GrowArrow(arrows[i - 1]), FadeIn(steps[i]), run_time=0.5)
            self.until(0.74)  # "into one video, with subtitles"
            self.play(GrowArrow(out), FadeIn(film), FadeIn(film_name), run_time=0.5)
            self.play(Succession(*[send(a, T.PROGRESS, run_time=0.32) for a in arrows]),
                      run_time=1.6)

        gates = VGroup(gate(arrows[1]), gate(arrows[2]), gate(out, LEFT))
        ramp = Arrow(LEFT * 5.6 + DOWN * 2.75, LEFT * 0.2 + DOWN * 2.75, buff=0, color=T.MUTED, stroke_width=T.STROKE,
                     max_tip_length_to_length_ratio=0.05)
        cheap = label("cheap to fix", size=22, color=T.SUCCESS).next_to(ramp.get_start(), UP, buff=0.15, aligned_edge=LEFT)
        costly = label("expensive to fix", size=22, color=T.FAILURE).next_to(ramp.get_end(), UP, buff=0.15, aligned_edge=RIGHT)
        with self.voiceover("m5"):
            for g, at in zip(gates, (0.36, 0.46, 0.56)):
                self.until(at)
                self.play(FadeIn(g, scale=0.7), run_time=0.4)
            self.until(0.7)  # "cheap to fix early"
            self.play(GrowArrow(ramp), FadeIn(cheap), run_time=0.6)
            self.until(0.86)  # "expensive to fix late"
            self.play(FadeIn(costly), run_time=0.4)

        self.clear()


# ---------- 4. Script ----------

class Script(Scene_):
    def construct(self):
        head = heading("The script")
        file = Document("script.json").move_to(LEFT * 5.4 + UP * 1.3)
        ids = ("p1", "p2", "p3", "a1", "a2", "m1", "m2", "m3")
        cells = VGroup(*[bar(0.95, T.NORMAL, i, height=0.6, opacity=0.15) for i in ids])
        cells.arrange(RIGHT, buff=0.08).next_to(file.body, RIGHT, buff=0.7)

        with self.voiceover("s1"):
            self.play(FadeIn(head), run_time=0.5)
            self.until(0.22)  # "one small file"
            self.play(FadeIn(file, shift=UP * 0.2), run_time=0.5)
            self.until(0.5)   # "split into segments"
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.15) for c in cells], lag_ratio=0.12), run_time=1.3)
            self.until(0.75)  # "one beat of animation"
            self.play(cells[1][0].animate.set_stroke(T.PROGRESS).set_fill(T.PROGRESS, opacity=0.3), run_time=0.5)

        said = "The queue fills up..."
        panel = text_panel([('"id":     "p2"', T.FG), ('"scene":  "Problem"', T.FG), (f'"text":   "{said}"', T.PROGRESS)],
                           mono=True, size=24, width=6.2).move_to(DOWN * 0.7)
        zoom = Line(cells[1].get_bottom(), panel.get_top(), buff=0.1, color=T.PROGRESS, stroke_width=2)
        sub_cap = label("Subtitle", size=20, color=T.MUTED)
        sub = bubble(said, size=26)
        subtitle = VGroup(sub_cap, sub).arrange(RIGHT, buff=0.3).move_to(DOWN * 3.0)
        same = Arrow(panel.get_bottom(), sub.get_top(), buff=0.1, color=T.PROGRESS, stroke_width=T.STROKE,
                     max_tip_length_to_length_ratio=0.25)
        with self.voiceover("s2"):
            self.play(Create(zoom), FadeIn(panel[0]), run_time=0.5)
            for row, at in zip(panel[1], (0.12, 0.24, 0.38)):
                self.until(at)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.4)
            self.until(0.5)  # "the subtitles come from this same text"
            self.play(GrowArrow(same), FadeIn(subtitle), run_time=0.6)
            self.until(0.8)  # "never drift"
            self.play(Indicate(panel[1][2], color=T.SUCCESS, scale_factor=1.05),
                      Indicate(sub, color=T.SUCCESS, scale_factor=1.05), run_time=0.9)

        self.clear()


# ---------- 5. Voice ----------

class Voice(Scene_):
    def construct(self):
        head = heading("Voice")
        ys = (1.1, -0.3, -1.7)
        segs = VGroup(*[chip(n, T.NORMAL, size=26).move_to([-5.3, y, 0]) for n, y in zip(("p1", "p2", "p3"), ys)])
        model = LLM("Speech model").move_to(LEFT * 1.3 + DOWN * 0.3)
        clips = VGroup(*[waveform(seed=i + 3).move_to([3.0, y, 0]) for i, y in enumerate(ys)])
        ins = VGroup(*[connect(s, model, end_shift=UP * 0.3 * (1 - i)) for i, s in enumerate(segs)])
        outs = VGroup(*[Arrow(model.body.get_right() + UP * 0.3 * (1 - i), c.get_left(), buff=0.15, color=T.MUTED,
                              stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.12)
                        for i, c in enumerate(clips)])

        with self.voiceover("v1"):
            self.play(FadeIn(head), FadeIn(segs), run_time=0.6)
            self.until(0.3)  # "a text to speech model"
            self.play(FadeIn(model), *[GrowArrow(a) for a in ins], run_time=0.6)
            self.play(LaggedStart(*[send(a, T.NORMAL, run_time=0.8) for a in ins], lag_ratio=0.2))
            self.play(*[GrowArrow(a) for a in outs],
                      LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in clips], lag_ratio=0.2), run_time=0.9)

        durs = VGroup(*[label(t, size=24, color=T.PROGRESS).next_to(c, RIGHT, buff=0.3)
                        for t, c in zip(("7.6 s", "9.7 s", "8.6 s"), clips)])
        notes = VGroup(*[label(t, size=18, color=T.PROGRESS).next_to(s, DOWN, buff=0.1)
                         for t, s in zip(("7.6 s", "9.7 s", "8.6 s"), segs)])
        with self.voiceover("v2"):
            self.until(0.32)  # "how long every clip is"
            self.play(LaggedStart(*[FadeIn(d) for d in durs], lag_ratio=0.25), run_time=0.9)
            self.until(0.68)  # "back into the script"
            self.play(*[TransformFromCopy(d, n) for d, n in zip(durs, notes)], run_time=1.0)

        tags = VGroup(*[label(t, size=18, color=T.MUTED).next_to(c, DOWN, buff=0.08)
                        for t, c in zip(("#49c110", "#df7d52", "#deccb5"), clips)])
        kept = VGroup(*[label("cached", size=22, color=T.SUCCESS).next_to(durs[i], RIGHT, buff=0.3) for i in (0, 2)])
        new_clip = waveform(seed=11, color=T.PROGRESS).move_to(clips[1])
        new_tag = label("#a07e3b", size=18, color=T.PROGRESS).move_to(tags[1])
        with self.voiceover("v3"):
            self.until(0.12)  # "cached under a fingerprint"
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.1) for t in tags], lag_ratio=0.2), run_time=0.8)
            self.until(0.5)   # "change one line"
            self.play(tint(segs[1], T.PROGRESS), clips[1].animate.set_opacity(0.2), tags[1].animate.set_opacity(0.2),
                      run_time=0.5)
            self.until(0.68)  # "only that one line is spoken again"
            self.play(send(ins[1], T.PROGRESS, run_time=0.6), FadeIn(kept), run_time=0.6)
            self.play(send(outs[1], T.PROGRESS, run_time=0.5), run_time=0.5)
            self.play(FadeOut(clips[1]), FadeOut(tags[1]), FadeIn(new_clip), FadeIn(new_tag), run_time=0.4)

        self.clear()


# ---------- 6. Sync ----------

class Sync(Scene_):
    def construct(self):
        head = heading("Audio is the clock")
        left = -4.2
        anim = bar(6.0, T.PROGRESS, "Animation")
        voice = bar(8.0, T.NORMAL, "Voice")
        anim.move_to([left, 0.9, 0], aligned_edge=LEFT)
        voice.move_to([left, -0.3, 0], aligned_edge=LEFT)
        motto = chip("Voice = the clock", T.SUCCESS, size=28).move_to(DOWN * 2.2)

        with self.voiceover("y1"):
            self.play(FadeIn(head), run_time=0.5)
            self.until(0.2)   # "animate first"
            self.play(FadeIn(anim, shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.36)  # "then squeeze the voice in"
            self.play(FadeIn(voice, shift=RIGHT * 0.2), run_time=0.4)
            self.play(voice[0].animate.stretch_to_fit_width(6.0, about_edge=LEFT).set_stroke(T.FAILURE)
                      .set_fill(T.FAILURE, opacity=0.3), voice[1].animate.shift(LEFT * 1.0), run_time=0.8)
            self.until(0.68)  # "we flip that"
            self.play(voice[0].animate.stretch_to_fit_width(8.0, about_edge=LEFT).set_stroke(T.NORMAL)
                      .set_fill(T.NORMAL, opacity=0.3).shift(UP * 1.2), voice[1].animate.shift(RIGHT * 1.0 + UP * 1.2),
                      anim[0].animate.stretch_to_fit_width(8.0, about_edge=LEFT).shift(DOWN * 1.2),
                      anim[1].animate.shift(RIGHT * 1.0 + DOWN * 1.2), run_time=0.9)
            self.until(0.85)  # "the audio is the clock"
            self.play(FadeIn(motto, scale=0.8), run_time=0.5)

        # y2: the playhead below follows the real narration of this very line
        track = Rectangle(width=10.0, height=0.8, stroke_color=T.NORMAL, stroke_width=2,
                          fill_color=T.NORMAL, fill_opacity=0.12).move_to(UP * 1.5)
        wave = waveform(width=9.7, height=0.6, seed=7, n=110).move_to(track)
        x_at = lambda f: track.get_left()[0] + track.width * f
        tick = Line(UP * 0.55, DOWN * 0.55, color=T.PROGRESS, stroke_width=2).move_to([x_at(0.6), 1.5, 0])
        pct = label("60%", size=22, color=T.PROGRESS).next_to(tick, UP, buff=0.1)
        playhead = Line(UP * 0.6, DOWN * 0.6, color=T.FG, stroke_width=5).move_to([x_at(0), 1.5, 0])
        code = CodeSnippet('with self.voiceover("y2"):\n    self.until(0.6)\n    self.play(server.set_status(RED))',
                           max_width=6.6, size=22).move_to(LEFT * 2.6 + DOWN * 1.5)
        server = Server("Server").move_to(RIGHT * 4.2 + DOWN * 1.4)

        with self.voiceover("y2") as seg:
            clock = {"t": 0.0}

            def follow(m, dt):
                clock["t"] += dt
                m.set_x(x_at(min(1.0, clock["t"] / seg.duration)))
            playhead.add_updater(follow)
            self.play(FadeOut(anim), FadeOut(voice), FadeOut(motto), FadeIn(track), FadeIn(wave), FadeIn(playhead),
                      run_time=0.6)
            self.until(0.14)  # "opens a block"
            self.play(FadeIn(code), FadeIn(server), run_time=0.6)
            self.until(0.42)  # "wait until sixty percent"
            self.play(Create(tick), FadeIn(pct), run_time=0.4)
            self.until(0.6)   # "now, turn the server red"
            self.play(server.set_status(T.FAILURE), Flash(server.body, color=T.FAILURE, flash_radius=1.0),
                      Indicate(pct, color=T.FAILURE), run_time=0.5)
            self.until(1.0)
            playhead.clear_updaters()

        row1, row2 = 1.3, 0.2
        line1 = bar(3.2, T.NORMAL, "Line 1").move_to([-5.0, row1, 0], aligned_edge=LEFT)
        work = bar(5.2, T.PROGRESS, "Animation").move_to([-5.0, row2, 0], aligned_edge=LEFT)
        line2 = bar(3.2, T.NORMAL, "Line 2").move_to([-1.8, row1, 0], aligned_edge=LEFT)
        edge = DashedLine([0.2, row1 + 0.6, 0], [0.2, row2 - 0.6, 0], color=T.MUTED, stroke_width=2)
        waits = label("waits", size=22, color=T.PROGRESS).move_to([-0.8, row1, 0])
        rule = chip("Never rush the picture", T.SUCCESS, size=28).move_to(DOWN * 2.0)
        with self.voiceover("y3"):
            self.play(FadeOut(track), FadeOut(wave), FadeOut(playhead), FadeOut(tick), FadeOut(pct), FadeOut(code),
                      FadeOut(server), FadeIn(line1), FadeIn(line2), run_time=0.6)
            self.until(0.16)  # "runs longer than its line"
            self.play(FadeIn(work[0]), FadeIn(work[1]), run_time=0.3)
            self.play(Create(edge), Indicate(work, color=T.PROGRESS, scale_factor=1.03), run_time=0.7)
            self.until(0.5)   # "the next line simply starts later"
            self.play(line2.animate.shift(RIGHT * 2.0), run_time=0.7)
            self.play(FadeIn(waits), run_time=0.3)
            self.until(0.78)  # "we never rush the picture"
            self.play(FadeIn(rule, scale=0.8), run_time=0.5)

        self.clear()


# ---------- 7. Components ----------

class Components(Scene_):
    def construct(self):
        head = heading("Shared kit")
        client, server, db, cache, queue = Client("Client"), Server("Server"), Database("Database"), \
            Cache("Cache"), Queue(4, "Queue")
        kit = VGroup(client, server, db, cache, queue).arrange(RIGHT, buff=0.95).move_to(UP * 0.5)

        canvas = DashedVMobject(RoundedRectangle(width=4.2, height=2.4, corner_radius=0.15, color=T.MUTED), num_dashes=40)
        blank = VGroup(canvas, label("Blank canvas", size=28, color=T.MUTED)).move_to(UP * 0.3)
        cross = VGroup(Line(canvas.get_corner(UL), canvas.get_corner(DR)), Line(canvas.get_corner(UR), canvas.get_corner(DL)))
        cross.set_stroke(T.FAILURE, 4)
        with self.voiceover("c1"):
            self.play(FadeIn(head), FadeIn(blank), run_time=0.5)
            self.until(0.2)   # "does not draw from scratch"
            self.play(Create(cross), run_time=0.5)
            self.until(0.52)  # "it builds from a shared kit"
            self.play(FadeOut(blank), FadeOut(cross), run_time=0.4)
            for part, at in zip(kit, (0.6, 0.68, 0.77, 0.86, 0.94)):
                self.until(at)
                self.play(FadeIn(part, shift=UP * 0.2), run_time=0.4)

        names = (("Normal", T.NORMAL), ("Success", T.SUCCESS), ("Failure", T.FAILURE), ("In progress", T.PROGRESS))
        tags = VGroup(*[chip(n, c, size=26) for n, c in names]).arrange(RIGHT, buff=0.6).move_to(DOWN * 2.4)
        with self.voiceover("c2"):
            self.until(0.2)   # "blue is normal"
            self.play(FadeIn(tags[0]), Indicate(client.body, color=T.NORMAL, scale_factor=1.1), run_time=0.6)
            self.until(0.34)  # "green is success"
            self.play(FadeIn(tags[1]), cache.flash(True), run_time=0.6)
            self.until(0.48)  # "red is failure"
            self.play(FadeIn(tags[2]), server.set_status(T.FAILURE), run_time=0.6)
            self.until(0.61)  # "yellow is in progress"
            self.play(FadeIn(tags[3]), Succession(*[queue.push(T.PROGRESS) for _ in range(3)]), run_time=0.9)

        self.clear()


# ---------- 8. Build ----------

class Build(Scene_):
    def construct(self):
        head = heading("Build")

        def tile(i):
            frame = RoundedRectangle(width=2.2, height=1.3, corner_radius=0.1, stroke_color=T.NORMAL, stroke_width=2,
                                     fill_color=T.PANEL, fill_opacity=1)
            name = label(f"Scene {i}", size=22).move_to(frame).shift(UP * 0.18)
            slot = Rectangle(width=1.7, height=0.14, stroke_width=0, fill_color=T.MUTED, fill_opacity=0.4)
            slot.move_to(frame).shift(DOWN * 0.32)
            fill = Rectangle(width=1.7, height=0.14, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=1).move_to(slot)
            g = VGroup(frame, name, slot, fill)
            g.frame, g.fill = frame, fill
            return g

        tiles = VGroup(*[tile(i + 1) for i in range(4)]).arrange_in_grid(2, 2, buff=0.35).move_to(DOWN * 0.3)
        for t in tiles:
            t.remove(t.fill)

        with self.voiceover("b1"):
            self.play(FadeIn(head), run_time=0.5)
            self.until(0.22)  # "every scene renders on its own"
            self.play(LaggedStart(*[FadeIn(t, scale=0.9) for t in tiles], lag_ratio=0.1), run_time=0.7)
            self.until(0.48)  # "several at once"
            self.play(*[GrowFromEdge(t.fill, LEFT, run_time=rt, rate_func=linear)
                        for t, rt in zip(tiles, (1.3, 1.9, 1.5, 1.7))])
            for t in tiles:
                t.add(t.fill)
            self.until(0.76)  # "joined end to end"
            self.play(*[t.animate.move_to([-3.3 + 2.2 * i, 1.0, 0]) for i, t in enumerate(tiles)], run_time=0.9)

        rng = np.random.RandomState(4)
        xs = sorted(-4.3 + 8.6 * x for x in rng.uniform(0.02, 0.98, 9))
        ticks = VGroup(*[Line([x, 0.25, 0], [x, 0.0, 0], color=T.PROGRESS, stroke_width=3) for x in xs])
        cues = VGroup(*[RoundedRectangle(width=max(b - a - 0.12, 0.2), height=0.26, corner_radius=0.08, stroke_width=0,
                                         fill_color=T.MUTED, fill_opacity=0.7).move_to([(a + b) / 2, -0.45, 0])
                        for a, b in zip(xs, xs[1:] + [4.4])])
        cue_name = label("Subtitles", size=22, color=T.MUTED).next_to(cues, LEFT, buff=0.3)
        preview = chip("Preview · 480p", T.PROGRESS, size=26)
        okay = chip("Approve", T.PROGRESS, size=20)
        final = chip("Final · 1080p60", T.SUCCESS, size=26)
        flow = VGroup(preview, okay, final).arrange(RIGHT, buff=1.3).move_to(DOWN * 2.4)
        go1, go2 = connect(preview, okay, buff=0.1), connect(okay, final, buff=0.1)
        with self.voiceover("b2"):
            self.play(LaggedStart(*[Create(t) for t in ticks], lag_ratio=0.12), run_time=1.3)
            self.until(0.26)  # "becomes the subtitle file"
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.1) for c in cues], lag_ratio=0.1), FadeIn(cue_name),
                      run_time=1.0)
            self.until(0.5)   # "a fast, low quality preview"
            self.play(FadeIn(preview, shift=UP * 0.2), run_time=0.5)
            self.until(0.72)  # "only after approval"
            self.play(GrowArrow(go1), FadeIn(okay), run_time=0.5)
            self.until(0.85)  # "the full 1080p render"
            self.play(GrowArrow(go2), FadeIn(final), run_time=0.5)

        self.clear()


# ---------- 9. Failure ----------

class Failure(Scene_):
    def construct(self):
        head = heading("Where it broke")
        pipe = Step("Pipeline", width=2.3, height=1.0).move_to(LEFT * 4.0 + UP * 0.5)
        api = CDN(None, radius=0.75).move_to(RIGHT * 3.4 + UP * 0.5)
        api_name = label("Cloud speech API").next_to(api, DOWN, buff=0.2)
        wire = connect(pipe, api)
        cap = label("Requests today", size=22, color=T.MUTED)
        count = bold("0 / 10", 34, T.SUCCESS)
        meter = VGroup(cap, count).arrange(DOWN, buff=0.12).to_corner(UR, buff=0.5)

        with self.voiceover("f1"):
            self.play(FadeIn(head), FadeIn(pipe), run_time=0.5)
            self.until(0.3)   # "a free cloud speech API"
            self.play(FadeIn(api), FadeIn(api_name), GrowArrow(wire), run_time=0.6)
            self.until(0.58)  # "about ten requests a day"
            self.play(FadeIn(meter), run_time=0.3)
            for i in range(1, 11):
                color = T.FAILURE if i == 10 else T.PROGRESS if i >= 7 else T.SUCCESS
                self.play(send(wire, T.NORMAL, run_time=0.24), swap(count, f"{i} / 10", 34, color, run_time=0.24))

        snooze = label("z z z", size=34, color=T.MUTED).next_to(pipe, UP, buff=0.25).shift(RIGHT * 0.6)
        wait = chip("waiting 1 h 42 m", T.MUTED, size=22).next_to(pipe, DOWN, buff=0.35)
        slow, stuck = bar(3.4, T.MUTED, None, height=0.3, opacity=0.25), bar(3.4, T.MUTED, None, height=0.3, opacity=0.25)
        twins = VGroup(slow, stuck).arrange(RIGHT, buff=1.6).move_to(DOWN * 2.1)
        fills = VGroup(*[Rectangle(width=1.3, height=0.3, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.9)
                         .move_to(b, aligned_edge=LEFT) for b in twins])
        names = VGroup(label("Slow?", size=22).next_to(slow, UP, buff=0.15),
                       label("Stuck?", size=22).next_to(stuck, UP, buff=0.15))
        verdict = label("No error. Just silence.", size=30, color=T.FAILURE).move_to(DOWN * 3.1)
        with self.voiceover("f2"):
            self.until(0.05)  # "when the limit hit"
            self.play(send(wire, T.NORMAL, run_time=0.9, lost_at=0.8), outline(api, T.FAILURE, "ball"), run_time=0.9)
            self.until(0.36)  # "quietly went to sleep"
            self.play(FadeIn(snooze, shift=UP * 0.2), pipe.animate.set_opacity(0.45), run_time=0.6)
            self.until(0.5)   # "waiting for the quota to reset"
            self.play(FadeIn(wait), run_time=0.4)
            self.until(0.72)  # "looks exactly like slow progress"
            self.play(FadeIn(twins), FadeIn(fills), FadeIn(names), run_time=0.6)
            self.until(0.9)
            self.play(Write(verdict), run_time=0.8)

        self.clear()


# ---------- 10. Key pool ----------

class KeyPool(Scene_):
    def construct(self):
        head = heading("Pool the keys")
        env = text_panel([(".env", T.MUTED), ("speech_api_key1=****", T.FG), ("speech_api_key2=****", T.FG),
                          ("speech_api_key3=****", T.FG)], mono=True, size=22, width=4.4).move_to(LEFT * 4.3 + UP * 0.2)
        ys = (1.4, 0.2, -1.0)
        keys = VGroup(*[chip(f"Key {i + 1}", T.NORMAL, size=24).move_to([0.2, y, 0]) for i, y in enumerate(ys)])
        api = CDN(None, radius=0.7).move_to(RIGHT * 5.0 + UP * 0.2)
        api_name = label("Speech API", size=24).next_to(api, DOWN, buff=0.2)
        wires = VGroup(*[connect(k, api, end_shift=UP * 0.3 * (1 - i)) for i, k in enumerate(keys)])

        with self.voiceover("k1"):
            self.play(FadeIn(head), run_time=0.5)
            self.until(0.22)  # "in the secrets file"
            self.play(FadeIn(env[0]), FadeIn(env[1][0]), run_time=0.5)
            for row, at in zip(env[1][1:], (0.5, 0.59, 0.67)):
                self.until(at)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.35)
            self.until(0.8)   # "the code finds however many are there"
            self.play(LaggedStart(*[TransformFromCopy(r, k) for r, k in zip(env[1][1:], keys)], lag_ratio=0.2),
                      run_time=1.1)

        def use(i, rt=0.5):
            return AnimationGroup(Indicate(keys[i], color=T.PROGRESS, scale_factor=1.1), send(wires[i], T.NORMAL, run_time=rt),
                                  run_time=rt)

        stop = bubble("STOP · resets in 1 h 42 m", color=T.FAILURE, size=26).move_to(RIGHT * 2.4 + DOWN * 2.6)
        with self.voiceover("k2"):
            self.play(FadeIn(api), FadeIn(api_name), *[GrowArrow(w) for w in wires], run_time=0.5)
            for i in (0, 1, 2, 0):
                self.play(use(i))
            self.until(0.3)   # "if one runs dry"
            self.play(send(wires[1], T.NORMAL, run_time=0.6, lost_at=0.7), tint(keys[1], T.FAILURE), run_time=0.6)
            self.until(0.42)  # "marked and skipped"
            for i in (2, 0, 2):
                self.play(use(i, 0.45))
            self.until(0.62)  # "if all of them run dry"
            self.play(tint(keys[0], T.FAILURE), tint(keys[2], T.FAILURE), run_time=0.5)
            self.until(0.74)  # "stops at once, and says when they reset"
            self.play(FadeIn(stop, scale=0.8), run_time=0.5)

        shared = SurroundingRectangle(VGroup(*keys), color=T.FAILURE, buff=0.22, corner_radius=0.12, stroke_width=2)
        shared_name = label("1 account = 1 quota", size=22, color=T.FAILURE).next_to(shared, UP, buff=0.15)
        own = VGroup(*[SurroundingRectangle(k, color=T.SUCCESS, buff=0.14, corner_radius=0.12, stroke_width=2)
                       for k in keys])
        own_name = label("Separate accounts", size=22, color=T.SUCCESS).move_to(shared_name)
        terms = chip("Check the provider's terms", T.PROGRESS, size=24).move_to(RIGHT * 2.4 + DOWN * 2.6)
        with self.voiceover("k3"):
            self.play(FadeOut(stop), *[tint(k, T.NORMAL) for k in keys], run_time=0.5)
            self.until(0.14)  # "quota usually belongs to the account"
            self.play(Create(shared), FadeIn(shared_name), run_time=0.7)
            self.until(0.48)  # "must come from separate accounts"
            self.play(FadeOut(shared), FadeOut(shared_name), FadeIn(own), FadeIn(own_name), run_time=0.7)
            self.until(0.76)  # "the provider's terms have to allow it"
            self.play(FadeIn(terms, shift=UP * 0.2), run_time=0.5)

        box = Server("Our machine").move_to(LEFT * 5.3 + DOWN * 0.1)
        local = LLM("Local speech model").scale(1.15).move_to(LEFT * 1.3 + DOWN * 0.1)
        head2 = heading("Or: no keys at all")
        link = connect(box, local)
        wins = VGroup(*[chip(t, T.SUCCESS, size=28) for t in ("No keys", "No quota", "Under 1 min per video")])
        wins.arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(RIGHT * 4.0 + DOWN * 0.1)
        with self.voiceover("k4"):
            self.play(*[FadeOut(m) for m in self.mobjects], FadeIn(head2), run_time=0.6)
            self.until(0.27)  # "a small open speech model"
            self.play(FadeIn(local, scale=0.9), run_time=0.5)
            self.until(0.42)  # "running on our own CPU"
            self.play(FadeIn(box), GrowArrow(link), run_time=0.5)
            for w, at in zip(wins, (0.57, 0.66, 0.76)):
                self.until(at)
                self.play(FadeIn(w, shift=LEFT * 0.2), run_time=0.4)

        self.clear()


# ---------- 11. Preflight ----------

class Preflight(Scene_):
    def construct(self):
        head = heading("Fail fast")
        cap = bold("Preflight", 30)
        rows = VGroup(*[VGroup(Dot(radius=0.11, color=T.MUTED), label(t, size=26)).arrange(RIGHT, buff=0.3)
                        for t in ("manim + ffmpeg", "Font", "Voice model", "API keys")])
        rows.arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        check = VGroup(cap, rows).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(LEFT * 3.8 + UP * 0.6)
        free = chip("Free calls only", T.SUCCESS, size=26).move_to(RIGHT * 3.4 + UP * 1.4)

        with self.voiceover("g1"):
            self.play(FadeIn(head), run_time=0.5)
            self.until(0.3)   # "a preflight check"
            self.play(FadeIn(check), run_time=0.6)
            for row, at in zip(rows, (0.47, 0.57, 0.66, 0.76)):
                self.until(at)
                self.play(row[0].animate.set_color(T.SUCCESS), Flash(row[0], color=T.SUCCESS, flash_radius=0.25),
                          run_time=0.35)
            self.until(0.88)  # "using only free calls"
            self.play(FadeIn(free, scale=0.8), run_time=0.5)

        names = ("Outline", "Script", "Voice", "Animate", "Build")
        steps = VGroup(*[Step(n, width=1.7, height=0.75) for n in names]).arrange(RIGHT, buff=0.5).move_to(DOWN * 2.5)
        links = VGroup(*[connect(a, b, buff=0.06) for a, b in zip(steps[:-1], steps[1:])])
        stop = bubble("STOP", color=T.FAILURE, size=44).move_to(RIGHT * 3.4 + DOWN * 0.2)
        with self.voiceover("g2"):
            self.play(FadeIn(steps), FadeIn(links), run_time=0.5)
            self.until(0.12)  # "would make the final video impossible"
            self.play(rows[2][0].animate.set_color(T.FAILURE), Flash(rows[2][0], color=T.FAILURE, flash_radius=0.25),
                      steps[2].set_state(T.FAILURE), run_time=0.6)
            self.until(0.34)  # "the pipeline stops right there"
            self.play(FadeIn(stop, scale=0.7), run_time=0.5)
            self.until(0.58)  # "a perfect animation"
            self.play(steps[3].set_state(T.SUCCESS), run_time=0.5)
            self.until(0.8)   # "is just wasted time"
            self.play(steps[3].animate.set_opacity(0.3), steps[4].animate.set_opacity(0.3), links[2:].animate.set_opacity(0.3),
                      run_time=0.6)

        self.clear()


# ---------- 12. Trade-offs / when NOT ----------

class Tradeoffs(Scene_):
    def construct(self):
        head = heading("When not to use it")
        good = ToolCard("Great for", pros=("Diagram explainers", "Boxes, arrows, motion", "Many videos, one look"),
                        width=5.6, size=24)
        bad = ToolCard("Wrong tool for", cons=("Live footage", "Hand-crafted brand look", "Unreviewed, high-stakes facts"),
                       width=5.6, size=24)
        VGroup(good, bad).arrange(RIGHT, buff=0.7, aligned_edge=UP).move_to(UP * 0.5)

        with self.voiceover("t1"):
            self.play(FadeIn(head), run_time=0.5)
            self.until(0.2)  # "great for diagram explainers"
            self.play(FadeIn(good.header), run_time=0.4)
            for row, at in zip(good.pro_rows, (0.32, 0.6, 0.8)):
                self.until(at)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.4)

        with self.voiceover("t2"):
            self.play(FadeIn(bad.header), run_time=0.4)
            for row, at in zip(bad.con_rows, (0.14, 0.3, 0.52)):
                self.until(at)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.4)

        look = chip("Always watch the frames", T.PROGRESS, size=26).move_to(LEFT * 3.4 + DOWN * 2.6)
        one = label("Server", size=30, color=T.FAILURE).move_to(RIGHT * 2.9 + DOWN * 2.6)
        two = label("Database", size=30, color=T.FAILURE).move_to(RIGHT * 3.5 + DOWN * 2.55)
        with self.voiceover("t3"):
            self.until(0.12)  # "look at its own frames"
            self.play(FadeIn(look, shift=UP * 0.2), run_time=0.5)
            self.until(0.42)  # "overlapping labels"
            self.play(FadeIn(one), FadeIn(two), run_time=0.4)
            self.until(0.78)  # "when you actually watch"
            self.play(one.animate.shift(LEFT * 0.8).set_color(T.SUCCESS), two.animate.shift(RIGHT * 1.0).set_color(T.SUCCESS),
                      run_time=0.6)

        self.clear()


# ---------- 13. Recap ----------

class Recap(Scene_):
    def construct(self):
        steps, arrows = pipeline(y=1.2)
        gates = VGroup(gate(arrows[1]), gate(arrows[2]), gate(steps[5]))
        gates[2].set_y(gates[0].get_y())

        with self.voiceover("r1"):
            self.play(FadeIn(steps), FadeIn(arrows), run_time=0.6)
            for step, at in zip(steps, (0.08, 0.2, 0.28, 0.36, 0.46, 0.66)):
                self.until(at)
                self.play(step.set_state(T.SUCCESS), run_time=0.35)
            self.until(0.8)  # "a human approving three times"
            self.play(LaggedStart(*[FadeIn(g, scale=0.7) for g in gates], lag_ratio=0.3), run_time=0.9)

        words = VGroup(*[bold(w, 44, T.PROGRESS) for w in ("Small.", "Cached.", "Checkable.")])
        words.arrange(RIGHT, buff=0.9).move_to(DOWN * 1.3)
        last = label("Fail fast. Redo one piece.", size=30).move_to(DOWN * 2.6)
        with self.voiceover("r2"):
            for w, at in zip(words, (0.34, 0.42, 0.49)):
                self.until(at)
                self.play(FadeIn(w, shift=UP * 0.2), run_time=0.4)
            self.until(0.68)  # "when something fails, it fails fast"
            self.play(steps[3].set_state(T.FAILURE), Flash(steps[3].body, color=T.FAILURE, flash_radius=1.0),
                      run_time=0.5)
            self.until(0.85)  # "you only redo that one piece"
            self.play(steps[3].set_state(T.SUCCESS), FadeIn(last), run_time=0.6)

        self.wait(0.8)
        self.clear(run_time=1.0)
