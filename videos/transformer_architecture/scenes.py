"""Transformer architecture: how attention replaced reading word by word (~6.5 min).

Audio:    python -m common.tts videos/transformer_architecture
Preview:  python -m common.build videos/transformer_architecture
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

import numpy as np
from manim import *  # noqa: F403

from common import theme as T
from common.components import (Step, Vector, CodeSnippet, AttentionGrid, Request,
                               send, label, heading, bubble, chip)
from common.narration import NarratedScene

T.apply()


# ---------- the running example ----------

WORDS = ["The", "animal", "didn't", "cross", "the", "street", "because", "it", "was", "tired"]
ANIMAL, STREET, IT, WAS = 1, 5, 7, 8
SCORES = np.array([0.3, 2.6, 0.4, 0.6, 0.2, 1.3, 0.5, 0.9, 0.8, 1.0])   # query "it" . each key
WEIGHTS = np.exp(1.7 * SCORES) / np.exp(1.7 * SCORES).sum()            # softmax


def sentence(size=24, words=WORDS, buff=0.14):
    return VGroup(*[chip(w, size=size) for w in words]).arrange(RIGHT, buff=buff)


def recolor(c, color, fill=0.3):
    """Animation: tint a chip/bubble. Animates the whole group so the box never covers its text."""
    c.generate_target()
    c.target[0].set_stroke(color).set_fill(color, opacity=fill)
    return MoveToTarget(c)


def word_vector(word, cells=5, size=0.22, color=T.NORMAL, noise=0.0, vertical=True):
    """Embedding for a word: the same word (any case) always gets the same vector."""
    v = Vector(cells, seed=sum(map(ord, word.lower())), noise=noise, color=color, size=size)
    return v.rotate(PI / 2) if vertical else v


def attention_matrix(n=10, seed=3):
    """Plausible attention weights, each row scaled so its max is 1 (for display)."""
    rng = np.random.RandomState(seed)
    m = rng.uniform(0, 0.35, (n, n))
    m[np.arange(n), np.arange(n)] += 0.5
    if n == len(WORDS):
        m[IT] = WEIGHTS
    return np.clip(m / m.max(axis=1, keepdims=True), 0.06, 1)


def pattern(pairs, n=10, base=0.06, diag=0.25):
    m = np.full((n, n), base)
    m[np.arange(n), np.arange(n)] = diag
    for (i, j), w in pairs.items():
        m[i, j] = w
    return m


def gpu(lanes=8):
    """GPU drawn as parallel lanes; .bars[i] is one lane."""
    frame = RoundedRectangle(width=3.0, height=2.6, corner_radius=0.15, stroke_color=T.NORMAL,
                             stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    bars = VGroup(*[RoundedRectangle(width=2.4, height=0.18, corner_radius=0.06, stroke_width=0,
                                     fill_color=T.MUTED, fill_opacity=0.3) for _ in range(lanes)])
    bars.arrange(DOWN, buff=0.1).move_to(frame)
    g = VGroup(frame, bars, label("GPU").next_to(frame, DOWN, buff=0.2))
    g.bars = bars
    return g


def person(color=T.FG):
    head = Circle(radius=0.2, stroke_color=color, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    body = Arc(radius=0.36, start_angle=0, angle=PI, stroke_color=color, stroke_width=T.STROKE)
    body.next_to(head, DOWN, buff=0.06)
    return VGroup(body, head)


def bullet(text, color, size=26, text_color=T.FG):
    return VGroup(Dot(radius=0.08, color=color), label(text, size=size, color=text_color)).arrange(RIGHT, buff=0.25)


# ---------- the block map (the anchor diagram) ----------

MAP = [("embed", "Embed + position"), ("attn", "Multi-head attention"), ("norm1", "Add & Norm"),
       ("ffn", "Feed-forward"), ("norm2", "Add & Norm"), ("out", "Next word")]


def up_arrow(a, b):
    return Arrow(a.get_top(), b.get_bottom(), buff=0.04, color=T.MUTED, stroke_width=T.STROKE,
                 max_tip_length_to_length_ratio=0.45, max_stroke_width_to_length_ratio=20)


def block_map(width=3.6):
    """One transformer block, bottom-up, plus embed below and output on top.
    m.steps[key] -> Step, m.arrows[i] links step i to i+1, m.res1 / m.res2 are the
    residual shortcuts (each has .path for a travelling dot), m.brace / m.n_label = 'x N'."""
    steps = VGroup(*[Step(n, width=width, height=0.62, size=24) for _, n in MAP]).arrange(UP, buff=0.38)
    arrows = VGroup(*[up_arrow(a, b) for a, b in zip(steps, steps[1:])])

    def skip(lo, hi):
        x0, x1 = steps.get_center()[0], steps.get_right()[0] + 0.45
        y0 = (steps[lo - 1].get_top()[1] + steps[lo].get_bottom()[1]) / 2
        y1 = steps[hi].get_y()
        pts = [np.array(p) for p in ([x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [steps[hi].get_right()[0] + 0.03, y1, 0])]
        g = VGroup(Line(pts[0], pts[1]), Line(pts[1], pts[2]),
                   Arrow(pts[2], pts[3], buff=0, max_tip_length_to_length_ratio=0.5,
                         max_stroke_width_to_length_ratio=20))
        g.set_color(T.MUTED).set_stroke(width=T.STROKE)
        g.path = VMobject().set_points_as_corners(pts)
        return g

    res1, res2 = skip(1, 2), skip(3, 4)
    brace = Brace(VGroup(*steps[1:5]), LEFT, buff=0.38, color=T.MUTED)
    n_label = label("× N", color=T.MUTED).next_to(brace, LEFT, buff=0.15)
    m = VGroup(steps, arrows, res1, res2, brace, n_label)
    m.steps = dict(zip([k for k, _ in MAP], steps))
    m.arrows, m.res1, m.res2, m.brace, m.n_label = arrows, res1, res2, brace, n_label
    return m


class TScene(NarratedScene):
    """Adds the mini-map: the block diagram shrinks into the top-right corner and shows
    which part this scene is about (yellow) and which are done (green)."""

    def show_map(self, current, done=(), intro=True):
        m = block_map()
        for k in done:
            m.steps[k].mark(T.SUCCESS)
        m.steps[current].mark(T.PROGRESS)
        if intro:
            self.play(FadeIn(m), run_time=0.7)
            self.play(Indicate(m.steps[current], color=T.PROGRESS, scale_factor=1.1), run_time=0.8)
            self.play(m.animate.scale(0.3).to_corner(UR, buff=0.25), run_time=0.8)
        else:
            m.scale(0.3).to_corner(UR, buff=0.25)
            self.play(FadeIn(m), run_time=0.4)
        self.map, self.current = m, current

    def finish_stage(self):
        self.play(self.map.steps[self.current].set_state(T.SUCCESS), run_time=0.5)

    def clear(self, run_time=0.6, keep_map=True, keep=()):
        keep = list(keep) + ([self.map] if keep_map and hasattr(self, "map") else [])
        gone = [m for m in self.mobjects if m not in keep]
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)


# ---------- 1. Problem ----------

class Problem(TScene):
    def construct(self):
        s = sentence(26).move_to(UP * 2.0)
        link = CurvedArrow(s[IT].get_top() + UP * 0.08, s[ANIMAL].get_top() + UP * 0.08,
                           angle=PI / 3, color=T.SUCCESS, stroke_width=T.STROKE)
        with self.voiceover("p1"):
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in s], lag_ratio=0.15), run_time=2.5)
            self.until(0.5)  # "what does it refer to?"
            self.play(recolor(s[IT], T.PROGRESS), run_time=0.5)
            self.until(0.82)  # "the animal"
            self.play(Create(link), recolor(s[ANIMAL], T.SUCCESS), run_time=0.8)

        box = RoundedRectangle(width=1.5, height=0.8, corner_radius=0.15, stroke_color=T.NORMAL,
                               stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
        mem = VGroup(box, label("Memory", size=22, color=T.MUTED).next_to(box, DOWN, buff=0.15))
        mem.move_to([s[0].get_x(), 0.3, 0])
        caption = label("RNN: one word at a time", color=T.MUTED).move_to(DOWN * 2.6)
        echo = label("animal", size=22, color=T.SUCCESS)

        def step(i, fade=0.78):
            anims = [mem.animate.set_x(s[i].get_x())]
            if i > ANIMAL:
                anims.append(echo.animate.move_to([s[i].get_x(), box.get_y(), 0]).set_opacity(fade ** (i - ANIMAL)))
            self.play(*anims, run_time=0.45)
            self.play(send(Line(s[i].get_bottom(), box.get_top() + DOWN * 0.05), T.NORMAL, run_time=0.4),
                      Indicate(s[i], color=T.NORMAL, scale_factor=1.08), run_time=0.4)
            if i == ANIMAL:
                self.play(FadeIn(echo.move_to(box), scale=0.6), run_time=0.3)

        with self.voiceover("p2"):
            self.play(FadeOut(link), recolor(s[IT], T.NORMAL, fill=0.15), recolor(s[ANIMAL], T.NORMAL, fill=0.15),
                      FadeIn(mem), FadeIn(caption), run_time=0.7)
            for i in range(IT):
                step(i)

        broken = DashedVMobject(ArcBetweenPoints(s[IT].get_top() + UP * 0.08, s[ANIMAL].get_top() + UP * 0.08,
                                                 angle=PI / 3), num_dashes=24).set_stroke(T.FAILURE, 3, opacity=0.6)
        fade_lbl = label("Early words fade", color=T.FAILURE).move_to(DOWN * 2.6)
        with self.voiceover("p3"):
            step(IT)
            self.play(recolor(s[IT], T.PROGRESS), echo.animate.set_color(T.FAILURE), run_time=0.5)
            self.until(0.45)  # "a faded echo"
            self.play(Create(broken), run_time=0.8)
            self.until(0.7)   # "lose their beginnings"
            self.play(ReplacementTransform(caption, fade_lbl), run_time=0.6)

        self.clear()
        chain = VGroup(*[Step(f"Word {i}", width=1.7) for i in range(1, 5)]).arrange(RIGHT, buff=0.8).move_to(UP * 1.9)
        links = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.08, color=T.MUTED, stroke_width=T.STROKE)
                         for a, b in zip(chain, chain[1:])])
        g = gpu().move_to(DOWN * 1.3)
        idle = label("7 of 8 lanes idle", color=T.FAILURE).next_to(g[0], RIGHT, buff=0.6)
        with self.voiceover("p4"):
            self.play(FadeIn(chain), FadeIn(links), run_time=0.6)
            for k, st in enumerate(chain):
                self.play(st.set_state(T.PROGRESS), run_time=0.3)
                self.play(st.set_state(T.SUCCESS), run_time=0.3)
                if k < len(links):
                    self.play(send(links[k], T.NORMAL, run_time=0.5))
            self.until(0.5)  # "So a GPU"
            self.play(FadeIn(g), run_time=0.6)
            self.play(g.bars[0].animate.set_fill(T.PROGRESS, opacity=0.95), run_time=0.4)
            self.until(0.82)  # "sits mostly idle"
            self.play(FadeIn(idle, shift=LEFT * 0.2), run_time=0.5)

        self.clear()


# ---------- 2. Analogy ----------

class Analogy(TScene):
    def construct(self):
        divider = DashedLine(UP * 3.2, DOWN * 3.2, color=T.MUTED, stroke_width=2)
        chain = VGroup(*[person() for _ in range(5)]).arrange(RIGHT, buff=0.45).move_to(LEFT * 3.6 + DOWN * 0.2)
        chain_lbl = label("Telephone game").next_to(chain, DOWN, buff=0.6)
        texts = ["Meet at 5", "Meet at 5", "Meat at 5", "Meat at 9?", "Eat at 9?"]
        colors = [T.FG, T.FG, T.PROGRESS, T.PROGRESS, T.FAILURE]
        msg = bubble(texts[0], size=22).next_to(chain[0], UP, buff=0.35)

        with self.voiceover("a1"):
            self.play(Create(divider), LaggedStart(*[FadeIn(p) for p in chain], lag_ratio=0.15),
                      FadeIn(chain_lbl), run_time=1.0)
            self.play(FadeIn(msg, shift=UP * 0.2), run_time=0.4)
            for k in range(1, 5):
                self.play(Transform(msg, bubble(texts[k], color=colors[k], size=22).next_to(chain[k], UP, buff=0.35)),
                          run_time=0.8)

        room = VGroup(*[person() for _ in range(5)])
        for k, p in enumerate(room):
            p.move_to(RIGHT * 3.6 + DOWN * 0.2 + 1.5 * np.array([np.sin(TAU * k / 5), np.cos(TAU * k / 5), 0]))
        lines = VGroup(*[Line(room[a][1].get_center(), room[b][1].get_center(), buff=0.25)
                         .set_stroke(T.SUCCESS, 2.5, opacity=0.8) for a in range(5) for b in range(a + 1, 5)])
        room_lbl = label("One room").move_to([3.6, chain_lbl.get_y(), 0])

        s = sentence(22).move_to(DOWN * 1.2)
        arcs = VGroup()
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                hit = IT in (i, j)
                arcs.add(ArcBetweenPoints(s[i].get_top() + UP * 0.05, s[j].get_top() + UP * 0.05, angle=-PI / 2)
                         .set_stroke(T.SUCCESS if hit else T.NORMAL, 2.5 if hit else 1.5, opacity=0.9 if hit else 0.45))
        caption = label("Every word sees every word").move_to(UP * 2.9)

        with self.voiceover("a2"):
            self.play(LaggedStart(*[FadeIn(p) for p in room], lag_ratio=0.1), FadeIn(room_lbl), run_time=0.8)
            self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.1), run_time=1.6)
            self.until(0.5)  # "That's the idea behind the transformer"
            self.play(*[FadeOut(m) for m in (divider, chain, chain_lbl, msg, room, lines, room_lbl)], run_time=0.6)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in s], lag_ratio=0.08), run_time=1.0)
            self.play(LaggedStart(*[Create(a) for a in arcs], lag_ratio=0.03), FadeIn(caption), run_time=2.2)

        self.clear(keep_map=False)


# ---------- 3. Embeddings ----------

class Embeddings(TScene):
    def construct(self):
        raw = Text(" ".join(WORDS), font=T.FONT, font_size=30, color=T.FG).move_to(UP * 1.3)
        s = sentence(22).move_to(UP * 1.3 + LEFT * 0.3)
        tok_lbl = label("Tokens", size=22, color=T.MUTED).next_to(s, UP, buff=0.3).align_to(s, LEFT)

        with self.voiceover("e1"):
            self.show_map("embed")
            self.play(FadeIn(raw), run_time=0.5)
            self.play(ReplacementTransform(raw, s), FadeIn(tok_lbl), run_time=1.0)

        vecs = VGroup(*[word_vector(w).move_to([c.get_x(), -0.2, 0]) for w, c in zip(WORDS, s)])
        same = VGroup(SurroundingRectangle(VGroup(s[0], vecs[0]), color=T.SUCCESS, buff=0.08),
                      SurroundingRectangle(VGroup(s[4], vecs[4]), color=T.SUCCESS, buff=0.08))
        with self.voiceover("e2"):
            self.play(LaggedStart(*[FadeIn(v, shift=DOWN * 0.3) for v in vecs], lag_ratio=0.08), run_time=1.6)
            self.until(0.6)  # "Similar words get similar numbers"
            self.play(Create(same), run_time=0.7)

        cols = [VGroup(c, v) for c, v in zip(s, vecs)]
        homes = [c.get_center() for c in cols]
        order = [4, 8, 0, 6, 2, 9, 1, 5, 3, 7]
        lost = label("Order?", color=T.FAILURE).move_to(DOWN * 1.8)
        plus = VGroup(*[label("+", size=26, color=T.PROGRESS).move_to([c.get_x(), -1.15, 0]) for c in s])
        pos = VGroup(*[Vector(5, seed=200 + k, color=T.PROGRESS, size=0.22).rotate(PI / 2).move_to([c.get_x(), -2.1, 0])
                       for k, c in enumerate(s)])
        nums = VGroup(*[label(str(k + 1), size=18, color=T.PROGRESS).next_to(p, DOWN, buff=0.12) for k, p in enumerate(pos)])
        with self.voiceover("e3"):
            self.play(FadeOut(same), run_time=0.3)
            self.play(*[cols[k].animate.move_to([homes[order[k]][0], homes[k][1], 0]) for k in range(10)],
                      FadeIn(lost), run_time=0.9)
            self.until(0.42)  # "So we add a position vector"
            self.play(*[cols[k].animate.move_to(homes[k]) for k in range(10)], FadeOut(lost), run_time=0.8)
            self.play(FadeIn(plus), LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in pos], lag_ratio=0.06),
                      FadeIn(nums), run_time=1.4)
            self.until(0.8)  # "Now it knows which word came first"
            self.play(*[p.animate.move_to(v).set_opacity(0) for p, v in zip(pos, vecs)],
                      FadeOut(plus), FadeOut(nums),
                      *[Transform(v, word_vector(w, noise=0.25).move_to(v)) for w, v in zip(WORDS, vecs)],
                      run_time=1.0)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 4. Attention ----------

class Attention(TScene):
    def construct(self):
        head = heading("Attention")
        s = sentence(20, buff=0.1).move_to(UP * 1.2).set_x(-5.3, LEFT)

        with self.voiceover("t1"):
            self.show_map("attn", done=["embed"])
            self.play(FadeIn(head), LaggedStart(*[FadeIn(c) for c in s], lag_ratio=0.05), run_time=0.8)
            self.play(recolor(s[IT], T.PROGRESS), run_time=0.4)

        query = Vector(4, seed=99, color=T.PROGRESS, size=0.22).move_to([s[IT].get_x(), 2.2, 0])
        q_lbl = label("Query", size=22, color=T.PROGRESS).next_to(query, LEFT, buff=0.25)
        ask = bubble("Who's relevant to me?", color=T.PROGRESS, size=20).next_to(q_lbl, LEFT, buff=0.3)
        with self.voiceover("t2"):
            self.play(FadeIn(query, shift=UP * 0.3), FadeIn(q_lbl), run_time=0.7)
            self.until(0.45)  # "a question"
            self.play(FadeIn(ask, shift=LEFT * 0.2), run_time=0.5)

        keys = VGroup(*[Vector(4, seed=10 + k, size=0.18).rotate(PI / 2).move_to([c.get_x(), 0.4, 0])
                        for k, c in enumerate(s)])
        k_lbl = label("Keys", size=20, color=T.NORMAL).next_to(keys, LEFT, buff=0.35)
        with self.voiceover("t3"):
            self.play(FadeOut(ask), LaggedStart(*[FadeIn(k, shift=DOWN * 0.2) for k in keys], lag_ratio=0.08),
                      FadeIn(k_lbl), run_time=1.4)

        base_y = -2.7
        baseline = Line([s.get_left()[0], base_y, 0], [s.get_right()[0], base_y, 0], color=T.MUTED, stroke_width=2)

        def bars_for(values, scale):
            return VGroup(*[Rectangle(width=0.36, height=max(v * scale, 0.02), stroke_width=0,
                                      fill_color=T.NORMAL, fill_opacity=0.85)
                            .move_to([c.get_x(), base_y, 0], aligned_edge=DOWN) for v, c in zip(values, s)])

        bars = bars_for(SCORES, 0.6)
        sc_lbl = label("Scores", size=20, color=T.MUTED).next_to(baseline, LEFT, buff=0.35).align_to(k_lbl, RIGHT)
        sc_lbl.shift(UP * 0.4)
        with self.voiceover("t4"):
            self.play(LaggedStart(*[send(Line(query.get_bottom(), k.get_top()), T.PROGRESS, run_time=1.0, scale=0.7)
                                    for k in keys], lag_ratio=0.08), run_time=1.8)
            self.play(Create(baseline), FadeIn(sc_lbl),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.05), run_time=1.2)
            self.until(0.55)  # "Animal scores high"
            self.play(bars[ANIMAL].animate.set_fill(T.SUCCESS), recolor(s[ANIMAL], T.SUCCESS), run_time=0.5)
            self.until(0.8)   # "Street, not so much"
            self.play(Indicate(VGroup(s[STREET], bars[STREET]), color=T.MUTED, scale_factor=1.1), run_time=0.7)

        w_bars = bars_for(WEIGHTS, 2.2)
        w_bars[ANIMAL].set_fill(T.SUCCESS)
        nums = VGroup(*[label(f"{w:.2f}".lstrip("0"), size=16, color=T.FG).next_to(b, UP, buff=0.08)
                        for w, b in zip(WEIGHTS, w_bars)])
        w_lbl = label("Weights", size=20, color=T.MUTED).move_to(sc_lbl, aligned_edge=RIGHT)
        sum_lbl = label("sum = 1", size=22, color=T.PROGRESS).next_to(w_bars[ANIMAL], RIGHT, buff=0.3).shift(UP * 0.6)
        with self.voiceover("t5"):
            self.play(Transform(bars, w_bars), ReplacementTransform(sc_lbl, w_lbl), run_time=1.0)
            self.play(FadeIn(nums), FadeIn(sum_lbl), run_time=0.6)

        values = VGroup(*[Vector(4, seed=40 + k, color=T.NORMAL, size=0.18).rotate(PI / 2).move_to(key)
                          for k, key in enumerate(keys)])
        v_lbl = label("Values", size=20, color=T.NORMAL).move_to(k_lbl, aligned_edge=RIGHT)
        target = RIGHT * 5.95 + DOWN * 0.5
        result = Vector(4, seed=40 + ANIMAL, noise=0.08, color=T.SUCCESS, size=0.3).rotate(PI / 2).move_to(target)
        res_lbl = label("it ≈ animal", size=22, color=T.SUCCESS).next_to(result, DOWN, buff=0.25)
        with self.voiceover("t6"):
            self.play(FadeOut(sum_lbl), ReplacementTransform(keys, values), ReplacementTransform(k_lbl, v_lbl),
                      run_time=0.9)
            self.until(0.45)  # "We blend the values"
            copies = VGroup(*[v.copy() for v in values])
            self.play(*[c.animate.move_to(target).set_opacity(min(1, 0.15 + 2 * w)) for c, w in zip(copies, WEIGHTS)],
                      run_time=1.4)
            self.play(ReplacementTransform(copies, result), run_time=0.6)
            self.until(0.78)  # "mostly... animal"
            self.play(FadeIn(res_lbl), Indicate(s[ANIMAL], color=T.SUCCESS), run_time=0.7)

        self.clear(keep=[head])
        rows = VGroup(*[VGroup(chip(name, color=c, size=24), label("→", color=T.MUTED), label(desc))
                        .arrange(RIGHT, buff=0.35)
                        for name, c, desc in [("Query", T.PROGRESS, "What you search for"),
                                              ("Key", T.NORMAL, "Title on the spine"),
                                              ("Value", T.SUCCESS, "What's inside the book")]])
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(UP * 0.7)
        code = CodeSnippet("softmax(Q @ K.T / sqrt(d)) @ V", size=26).move_to(DOWN * 2.1)
        with self.voiceover("t7"):
            self.play(FadeIn(rows[0], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.35)  # "the key is the title"
            self.play(FadeIn(rows[1], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.58)  # "the value is what's inside"
            self.play(FadeIn(rows[2], shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.82)  # "In code, it's one line"
            self.play(FadeIn(code, shift=UP * 0.2), run_time=0.6)

        self.clear(keep_map=False)


# ---------- 5. All at once ----------

class AllAtOnce(TScene):
    def construct(self):
        self.show_map("attn", done=["embed"], intro=False)
        head = heading("All at once")
        grid = AttentionGrid(10, WORDS, cell=0.38, size=18)
        grid.shift(np.array([-2.4, -0.9, 0]) - grid.cells.get_center())
        m = attention_matrix()
        cap = label("Every word × every word", size=24, color=T.MUTED).next_to(grid.cells, DOWN, buff=0.3)

        with self.voiceover("l1"):
            self.play(FadeIn(head), FadeIn(grid), run_time=0.8)
            self.play(grid.set_weights(m, rows=[IT]), run_time=0.8)
            self.until(0.4)  # "Every word asks its question at the same moment"
            self.play(grid.set_weights(m), run_time=1.0)
            self.play(FadeIn(cap), run_time=0.5)

        g = gpu().move_to(RIGHT * 3.6 + DOWN * 0.3)
        mm = label("One matrix multiply", size=26).next_to(g[0], UP, buff=0.35)
        fast = chip("Faster training", color=T.SUCCESS, size=24).next_to(g, DOWN, buff=0.3)
        with self.voiceover("l2"):
            self.play(FadeIn(g), FadeIn(mm), run_time=0.7)
            self.until(0.4)  # "Exactly what GPUs are good at"
            self.play(*[b.animate.set_fill(T.SUCCESS, opacity=0.95) for b in g.bars], run_time=0.8)
            self.until(0.72)  # "training gets dramatically faster"
            self.play(FadeIn(fast, shift=UP * 0.2), run_time=0.5)

        self.clear(keep_map=False)


# ---------- 6. Multi-head ----------

class MultiHead(TScene):
    def construct(self):
        self.show_map("attn", done=["embed"], intro=False)
        head = heading("Multi-head attention")
        grids = VGroup(*[AttentionGrid(10, cell=0.22) for _ in range(3)]).arrange(RIGHT, buff=1.4).move_to(UP * 0.4 + LEFT * 0.3)
        names = VGroup(*[label(f"Head {k + 1}", size=24).next_to(g, DOWN, buff=0.25) for k, g in enumerate(grids)])

        with self.voiceover("m1"):
            self.play(FadeIn(head), run_time=0.5)
            self.until(0.4)  # "several attention heads"
            self.play(LaggedStart(*[FadeIn(VGroup(g, n), shift=UP * 0.2) for g, n in zip(grids, names)],
                                  lag_ratio=0.3), run_time=1.5)

        grammar = pattern({(IT, WAS): 1, (1, 2): 0.8, (2, 3): 0.8, (3, 5): 0.7, (6, 8): 0.6,
                           (8, 9): 0.9, (0, 1): 0.8, (4, 5): 0.8, (5, 3): 0.6, (9, 8): 0.7})
        meaning = pattern({(IT, ANIMAL): 1, (9, 1): 0.7, (8, 7): 0.5, (5, 3): 0.5, (3, 5): 0.4, (2, 1): 0.5}, diag=0.4)
        neighbours = pattern({(i, i + 1): 1 for i in range(9)} | {(9, 9): 1}, diag=0.15)
        roles = [("Grammar", "it → was", grammar, (IT, WAS)),
                 ("Meaning", "it → animal", meaning, (IT, ANIMAL)),
                 ("Neighbours", "next word", neighbours, None)]
        role_lbls, marks = VGroup(), VGroup()
        with self.voiceover("m2"):
            for k, (role, pair, m, cell) in enumerate(roles):
                self.until([0.03, 0.4, 0.75][k])
                r = VGroup(label(role, size=24, color=T.PROGRESS),
                           label(pair, size=20, color=T.MUTED)).arrange(DOWN, buff=0.12).next_to(names[k], DOWN, buff=0.2)
                anims = [grids[k].set_weights(m), FadeIn(r)]
                if cell:
                    marks.add(grids[k].outline_cell(*cell))
                    anims.append(Create(marks[-1]))
                self.play(*anims, run_time=1.0)
                role_lbls.add(r)

        learned = label("Learned, not programmed", color=T.SUCCESS).move_to(UP * 2.4 + LEFT * 0.3)
        outs = VGroup(*[Vector(4, seed=60 + k, size=0.22).next_to(g, DOWN, buff=0).move_to([g.get_x(), -2.55, 0])
                        for k, g in enumerate(grids)])
        joined = VGroup(*[o.copy() for o in outs]).arrange(RIGHT, buff=0).move_to(DOWN * 3.3 + LEFT * 0.3)
        concat = label("Concat", size=22, color=T.MUTED).next_to(joined, LEFT, buff=0.3)
        with self.voiceover("m3"):
            self.play(FadeIn(learned), run_time=0.6)
            self.until(0.45)  # "The outputs of all the heads"
            self.play(LaggedStart(*[FadeIn(o, shift=DOWN * 0.2) for o in outs], lag_ratio=0.2), run_time=0.8)
            self.play(ReplacementTransform(outs, joined), FadeIn(concat), run_time=0.9)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 7. Block ----------

class Block(TScene):
    def construct(self):
        head = heading("One transformer block")
        m = block_map().move_to(LEFT * 1.6 + UP * 0.45)
        st, ar = m.steps, m.arrows
        st["embed"].mark(T.SUCCESS)
        right_x = m.res1.get_right()[0] + 0.35

        def note(text, step, color=T.FG):
            return label(text, size=24, color=color).next_to(step, RIGHT, buff=0).set_x(right_x, LEFT)

        talk = note("Words talk", st["attn"])
        with self.voiceover("b1"):
            self.play(FadeIn(head), FadeIn(st["embed"]), run_time=0.6)
            self.until(0.35)  # "At the bottom, multi-head attention"
            self.play(GrowArrow(ar[0]), FadeIn(st["attn"], shift=UP * 0.2), run_time=0.7)
            self.play(st["attn"].set_state(T.PROGRESS), FadeIn(talk), run_time=0.5)

        shortcut = note("Residual shortcut", m.res1, T.PROGRESS).set_y(m.res1[1].get_y())
        with self.voiceover("b2"):
            self.play(st["attn"].set_state(T.SUCCESS), GrowArrow(ar[1]), FadeIn(st["norm1"], shift=UP * 0.2),
                      FadeOut(talk), run_time=0.7)
            self.until(0.22)  # "The input skips around the attention"
            self.play(Create(m.res1), run_time=0.8)
            self.play(m.res1.animate.set_color(T.PROGRESS), FadeIn(shortcut), run_time=0.4)
            dot, dot2 = Request(T.PROGRESS), Request(T.NORMAL)
            main = Line(m.res1.path.get_start(), st["norm1"].get_bottom())
            self.play(MoveAlongPath(dot, m.res1.path), MoveAlongPath(dot2, main), run_time=1.5, rate_func=linear)
            self.play(FadeOut(dot), FadeOut(dot2), Indicate(st["norm1"], color=T.PROGRESS), run_time=0.6)
            self.play(st["norm1"].set_state(T.SUCCESS), run_time=0.4)

        alone = note("Each word alone", st["ffn"])
        with self.voiceover("b3"):
            self.play(GrowArrow(ar[2]), FadeIn(st["ffn"], shift=UP * 0.2), run_time=0.7)
            self.until(0.3)  # "each word thinks on its own"
            self.play(st["ffn"].set_state(T.PROGRESS), FadeIn(alone), run_time=0.5)

        box = DashedVMobject(SurroundingRectangle(VGroup(st["attn"], st["norm2"], m.res1, m.res2), buff=0.18,
                                                  corner_radius=0.1), num_dashes=60).set_stroke(T.MUTED, 2)
        one = label("1 block", size=24, color=T.MUTED).next_to(box, UP, buff=0.12).align_to(box, LEFT)
        with self.voiceover("b4"):
            self.play(st["ffn"].set_state(T.SUCCESS), GrowArrow(ar[3]), FadeIn(st["norm2"], shift=UP * 0.2),
                      Create(m.res2), run_time=0.8)
            self.play(st["norm2"].set_state(T.SUCCESS), Create(box), FadeIn(one), run_time=0.8)

        tiles = VGroup(*[Step("Block", width=2.2, height=0.42, size=20).mark(T.SUCCESS) for _ in range(6)])
        tiles.arrange(UP, buff=0.12).move_to(RIGHT * 4.6 + DOWN * 0.3)
        dots = label("⋮", size=36, color=T.MUTED).next_to(tiles, UP, buff=0.1)
        gpt = label("GPT-3: 96 blocks", size=26, color=T.PROGRESS).next_to(dots, UP, buff=0.15)
        with self.voiceover("b5"):
            self.play(FadeOut(shortcut), FadeOut(alone), FadeIn(m.brace), FadeIn(m.n_label),
                      m.res1.animate.set_color(T.MUTED), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(t, shift=DOWN * 0.3) for t in tiles], lag_ratio=0.3), run_time=2.0)
            self.play(FadeIn(dots), run_time=0.3)
            self.until(0.72)  # "GPT-3 has ninety-six"
            self.play(FadeIn(gpt, shift=UP * 0.2), run_time=0.5)

        self.clear(keep_map=False)


# ---------- 8. Generate ----------

def prob_rows(cands, probs, x=1.9, top=-0.2):
    rows = VGroup()
    for k, (w, p) in enumerate(zip(cands, probs)):
        y = top - 0.5 * k
        word = label(w, size=22).move_to([x, y, 0], aligned_edge=RIGHT)
        bar = Rectangle(width=max(p * 4.2, 0.05), height=0.3, stroke_width=0, fill_color=T.NORMAL,
                        fill_opacity=0.85).move_to([x + 0.25, y, 0], aligned_edge=LEFT)
        pct = label(f"{round(p * 100)}%", size=18, color=T.MUTED).next_to(bar, RIGHT, buff=0.12)
        rows.add(VGroup(word, bar, pct))
    return rows


class Generate(TScene):
    def construct(self):
        head = heading("Generating text")
        row = VGroup(*[chip(w, size=22) for w in ["...", "street", "because", "it", "was"]])
        ask = chip("?", color=T.PROGRESS, size=22)
        line = VGroup(*row, ask).arrange(RIGHT, buff=0.14).move_to(UP * 1.75).set_x(-5.3, LEFT)

        def place_next(c):
            c.next_to(line[-1], RIGHT, buff=0.14)
            return c

        with self.voiceover("g1"):
            self.show_map("out", done=["embed", "attn", "norm1", "ffn", "norm2"])
            self.play(FadeIn(head), LaggedStart(*[FadeIn(c) for c in row], lag_ratio=0.1), run_time=0.8)
            self.play(FadeIn(ask, scale=1.3), run_time=0.4)

        grid = AttentionGrid(10, WORDS, cell=0.28, size=15)
        grid.shift(np.array([-3.6, -1.5, 0]) - grid.cells.get_center()).paint(attention_matrix(seed=5))
        mask_lbl = label("No peeking ahead", size=22, color=T.MUTED).next_to(grid.cells, DOWN, buff=0.25)
        with self.voiceover("g2"):
            self.play(FadeIn(grid), run_time=0.7)
            self.until(0.4)  # "That's the causal mask"
            self.play(grid.mask_causal(), run_time=1.0)
            self.play(FadeIn(mask_lbl), run_time=0.4)

        steps = [(["tired", "hungry", "slow", "late"], [0.62, 0.18, 0.12, 0.08]),
                 (["and", "so", "then", "today"], [0.48, 0.22, 0.2, 0.1]),
                 (["sleepy", "hungry", "slow", "cold"], [0.55, 0.25, 0.12, 0.08])]
        cap = label("Next word?", size=24, color=T.MUTED).move_to([2.4, 0.45, 0])
        probs = prob_rows(*steps[0])

        def pick(rows, word):
            """Top row goes green and its word becomes a chip that joins the input."""
            new = chip(word, color=T.SUCCESS, size=22).move_to(line[-1], aligned_edge=LEFT)
            return [rows[0][1].animate.set_fill(T.SUCCESS), new]

        with self.voiceover("g3"):
            self.play(FadeIn(cap), LaggedStart(*[FadeIn(r[0]) for r in probs], lag_ratio=0.1),
                      LaggedStart(*[GrowFromEdge(r[1], LEFT) for r in probs], lag_ratio=0.1),
                      LaggedStart(*[FadeIn(r[2]) for r in probs], lag_ratio=0.1), run_time=1.2)
            self.until(0.45)  # "It picks one"
            fill, new = pick(probs, "tired")
            self.play(fill, run_time=0.4)
            self.until(0.6)   # "adds it to the input"
            self.play(ReplacementTransform(probs[0][0].copy(), new), FadeOut(line[-1]), run_time=0.8)
            line.remove(line[-1])
            line.add(new)
            q = place_next(chip("?", color=T.PROGRESS, size=22))
            self.play(recolor(new, T.NORMAL, fill=0.15), FadeIn(q), run_time=0.4)
            line.add(q)

        with self.voiceover("g4"):
            for cands, ps in steps[1:]:
                rows = prob_rows(cands, ps)
                self.play(Transform(probs, rows), run_time=0.5)
                fill, new = pick(probs, cands[0])
                self.play(fill, ReplacementTransform(probs[0][0].copy(), new), FadeOut(line[-1]), run_time=0.6)
                line.remove(line[-1])
                line.add(new)
                q = place_next(chip("?", color=T.PROGRESS, size=22))
                self.play(recolor(new, T.NORMAL, fill=0.15), FadeIn(q), run_time=0.3)
                line.add(q)

        cached = ["because", "it", "was", "tired", "and", "sleepy"]

        def kv_row(word, color, seed):
            return VGroup(chip(word, color=color, size=16),
                          Vector(4, seed=seed, color=color, size=0.17),
                          Vector(4, seed=seed + 50, color=color, size=0.17)).arrange(RIGHT, buff=0.25)

        rows = VGroup(*[kv_row(w, T.SUCCESS, 300 + k) for k, w in enumerate(cached)])
        rows.arrange(DOWN, buff=0.08, aligned_edge=RIGHT)
        for r in rows:  # line up the K and V columns
            r[0].next_to(r[1], LEFT, buff=0.25)
        newrow = kv_row("?", T.PROGRESS, 399).next_to(rows, DOWN, buff=0.08, aligned_edge=RIGHT)
        newrow[0].next_to(newrow[1], LEFT, buff=0.25)
        body = VGroup(rows, newrow).move_to(DOWN * 1.6 + LEFT * 1.2)
        kh = VGroup(label("K", size=20, color=T.MUTED).next_to(rows[0][1], UP, buff=0.12),
                    label("V", size=20, color=T.MUTED).next_to(rows[0][2], UP, buff=0.12))
        panel = SurroundingRectangle(VGroup(body, kh), buff=0.25, corner_radius=0.12,
                                     stroke_color=T.NORMAL, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
        title_lbl = label("KV cache", size=26).next_to(panel, UP, buff=0.15).align_to(panel, LEFT)
        reused = label("Reused", size=24, color=T.SUCCESS).next_to(panel, RIGHT, buff=0.4).align_to(rows, UP)
        fresh = label("Only this is new", size=24, color=T.PROGRESS).next_to(panel, RIGHT, buff=0.4).set_y(newrow.get_y())
        with self.voiceover("g5"):
            self.play(*[FadeOut(x) for x in (grid, mask_lbl, cap, probs)], run_time=0.5)
            self.play(FadeIn(panel), FadeIn(kh), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rows], lag_ratio=0.12),
                      run_time=1.4)
            self.until(0.45)  # "That's the KV cache"
            self.play(FadeIn(title_lbl), FadeIn(reused), run_time=0.5)
            self.until(0.62)  # "why the second word comes out much faster"
            self.play(FadeIn(newrow, shift=UP * 0.2), FadeIn(fresh), run_time=0.6)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 9. Families ----------

def dots_row(n=4, color=T.NORMAL):
    return VGroup(*[Dot(radius=0.11, color=color) for _ in range(n)]).arrange(RIGHT, buff=0.45)


def family_card(name, icon, examples, use, width=3.9):
    frame = RoundedRectangle(width=width, height=3.9, corner_radius=0.15, stroke_color=T.NORMAL,
                             stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
    name_t = Text(name, font=T.FONT, font_size=30, color=T.FG, weight="BOLD")
    ex = label(examples, size=26, color=T.PROGRESS)
    use_t = label(use, size=22, color=T.MUTED)
    VGroup(name_t, icon, ex, use_t).arrange(DOWN, buff=0.45).move_to(frame)
    card = VGroup(frame, name_t, icon, ex, use_t)
    card.header, card.icon, card.ex, card.use = VGroup(frame, name_t), icon, ex, use_t
    return card


class Families(TScene):
    def construct(self):
        head = heading("Three families")
        enc = dots_row()
        enc = VGroup(enc, DoubleArrow(enc.get_left(), enc.get_right(), buff=0, color=T.MUTED, stroke_width=3,
                                      tip_length=0.18).next_to(enc, DOWN, buff=0.2))
        dec = dots_row()
        dec = VGroup(dec, Arrow(dec.get_left(), dec.get_right(), buff=0, color=T.MUTED, stroke_width=3,
                                max_tip_length_to_length_ratio=0.12).next_to(dec, DOWN, buff=0.2))
        a, b = Step("Read", width=1.2, height=0.55, size=20), Step("Write", width=1.2, height=0.55, size=20)
        ed = VGroup(a, b).arrange(RIGHT, buff=0.5)
        ed.add(Arrow(a.get_right(), b.get_left(), buff=0.06, color=T.MUTED, stroke_width=3))
        cards = VGroup(family_card("Encoder only", enc, "BERT", "Search · classify"),
                       family_card("Decoder only", dec, "GPT · Llama", "Chatbots"),
                       family_card("Encoder–decoder", ed, "T5 · original", "Translation"))
        cards.arrange(RIGHT, buff=0.3).move_to(DOWN * 0.35)

        for k, (seg, marks) in enumerate([("f1", (0.35, 0.7)), ("f2", (0.4, 0.7)), ("f3", (0.4, 0.8))]):
            c = cards[k]
            with self.voiceover(seg):
                anims = [FadeIn(c.header, shift=UP * 0.2), FadeIn(c.icon)] + ([FadeIn(head)] if k == 0 else [])
                self.play(*anims, run_time=0.8)
                self.until(marks[0])
                self.play(FadeIn(c.ex), run_time=0.4)
                self.until(marks[1])
                self.play(FadeIn(c.use), run_time=0.4)

        self.clear(keep_map=False)


# ---------- 10. Quadratic ----------

class Quadratic(TScene):
    def construct(self):
        head = heading("The catch")
        small = AttentionGrid(6, cell=0.36).paint(attention_matrix(6, seed=8)).move_to(LEFT * 3.4 + DOWN * 0.4)
        c1 = label("6 words → 36 cells", size=28).move_to([2.2, 1.2, 0])

        with self.voiceover("q1"):
            self.play(FadeIn(head), FadeIn(small), run_time=0.8)
            self.play(FadeIn(c1), run_time=0.5)

        big = AttentionGrid(12, cell=0.36).paint(attention_matrix(12, seed=9)).move_to(LEFT * 3.4 + DOWN * 0.4)
        c2 = label("12 words → 144 cells", size=28).next_to(c1, DOWN, buff=0.4).align_to(c1, LEFT)
        x4 = chip("× 4", color=T.FAILURE, size=28).next_to(c2, RIGHT, buff=0.3)
        law = label("Cost grows as n²", size=30, color=T.PROGRESS).next_to(c2, DOWN, buff=0.7).align_to(c1, LEFT)
        with self.voiceover("q2"):
            self.until(0.15)  # "Double the length"
            self.play(ReplacementTransform(small, big), FadeIn(c2), run_time=1.2)
            self.until(0.45)  # "It quadruples"
            self.play(FadeIn(x4, scale=1.4), run_time=0.5)
            self.until(0.65)  # "with the square of the length"
            self.play(FadeIn(law, shift=UP * 0.2), run_time=0.5)

        frame = Rectangle(width=0.9, height=3.4, stroke_color=T.FG, stroke_width=T.STROKE).move_to([5.7, -0.6, 0])
        fill = Rectangle(width=0.9, height=0.01, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.9)
        fill.move_to(frame.get_bottom(), aligned_edge=DOWN)
        mem_lbl = label("Memory", size=22, color=T.MUTED).next_to(frame, DOWN, buff=0.2)
        oom = label("Out of memory", size=24, color=T.FAILURE).next_to(frame, UP, buff=0.2)

        n_cells, size = 22, 0.38
        strip = VGroup(*[Square(size, stroke_color=T.NORMAL, stroke_width=1.5, fill_color=T.NORMAL, fill_opacity=0.5)
                         for _ in range(n_cells + 3)]).arrange(RIGHT, buff=0.07)
        strip.move_to(ORIGIN, aligned_edge=LEFT).set_x(-6.0, LEFT).shift(DOWN * 0.2)
        step = size + 0.07
        for sq in strip[:10]:
            sq.set_style(fill_color=T.MUTED, fill_opacity=0.2, stroke_color=T.MUTED)
        for sq in strip[n_cells:]:
            sq.set_opacity(0)
        wall_x = (strip[9].get_right()[0] + strip[10].get_left()[0]) / 2
        wall = DashedLine([wall_x, 1.0, 0], [wall_x, -1.4, 0], color=T.FAILURE, stroke_width=4)
        win = label("Context window", size=26).next_to(strip[10:n_cells], UP, buff=0.5)
        with self.voiceover("q3"):
            self.play(Create(frame), FadeIn(mem_lbl), run_time=0.4)
            self.play(fill.animate.stretch_to_fit_height(2.4).move_to(frame.get_bottom(), aligned_edge=DOWN), run_time=0.8)
            self.play(fill.animate.stretch_to_fit_height(3.4).move_to(frame.get_bottom(), aligned_edge=DOWN)
                      .set_fill(T.FAILURE), FadeIn(oom), run_time=0.6)
            self.until(0.42)  # "every model has a context window"
            self.play(*[FadeOut(x) for x in (big, c1, c2, x4, law, frame, fill, mem_lbl, oom)], run_time=0.5)
            self.play(FadeIn(strip), Create(wall), FadeIn(win), run_time=0.8)
            self.until(0.72)  # "Anything older falls off the edge"
            strip.generate_target()
            strip.target.shift(LEFT * 3 * step)
            for sq in strip.target[n_cells:]:
                sq.set_stroke(opacity=1).set_fill(opacity=0.5)
            self.play(MoveToTarget(strip), run_time=1.0)
            self.play(*[sq.animate.set_style(fill_color=T.FAILURE, fill_opacity=0.3, stroke_color=T.FAILURE)
                        for sq in strip[10:13]], run_time=0.4)
            self.play(*[sq.animate.set_style(fill_color=T.MUTED, fill_opacity=0.2, stroke_color=T.MUTED)
                        for sq in strip[10:13]], run_time=0.4)

        fixes = VGroup(chip("FlashAttention", color=T.SUCCESS, size=24),
                       chip("Sliding window", color=T.SUCCESS, size=24)).arrange(RIGHT, buff=0.4).move_to(UP * 2.1)
        still = label("Still n² underneath", size=28, color=T.PROGRESS).move_to(DOWN * 2.2)
        with self.voiceover("q4"):
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.2) for f in fixes], lag_ratio=0.3), run_time=0.9)
            self.until(0.35)  # "push that wall back"
            self.play(wall.animate.shift(LEFT * 3 * step),
                      *[sq.animate.set_style(fill_color=T.NORMAL, fill_opacity=0.5, stroke_color=T.NORMAL)
                        for sq in strip[10:13]], run_time=1.0)
            self.until(0.65)  # "the basic trade-off is still there"
            self.play(FadeIn(still), run_time=0.5)

        self.clear(keep_map=False)


# ---------- 11. When not ----------

class WhenNot(TScene):
    def construct(self):
        head = heading("When to use it")
        use_h = label("Use it", size=34, color=T.SUCCESS).move_to([-3.6, 1.9, 0])
        skip_h = label("Skip it", size=34, color=T.FAILURE).move_to([3.0, 1.9, 0])
        use = VGroup(*[bullet(t, T.SUCCESS) for t in ["Language, code, images", "Long-range patterns", "Lots of training data"]])
        use.arrange(DOWN, aligned_edge=LEFT, buff=0.45).next_to(use_h, DOWN, buff=0.5).set_x(-6.0, LEFT)
        use_h.align_to(use, LEFT)
        skip = VGroup(bullet("Small or tabular data", T.FAILURE),
                      label("→ tree models", size=24, color=T.MUTED),
                      bullet("Tiny real-time devices", T.FAILURE),
                      bullet("Endless streams", T.FAILURE),
                      label("→ RNN / state space", size=24, color=T.MUTED))
        skip.arrange(DOWN, aligned_edge=LEFT, buff=0.35).next_to(skip_h, DOWN, buff=0.5).set_x(0.9, LEFT)
        skip_h.align_to(skip, LEFT)
        for sub in (skip[1], skip[4]):
            sub.shift(RIGHT * 0.4)

        with self.voiceover("w1"):
            self.play(FadeIn(head), FadeIn(use_h), run_time=0.6)
            for k, t in enumerate((0.25, 0.5, 0.72)):
                self.until(t)
                self.play(FadeIn(use[k], shift=RIGHT * 0.2), run_time=0.4)

        with self.voiceover("w2"):
            self.play(FadeIn(skip_h), run_time=0.4)
            self.until(0.25)  # "With a small dataset"
            self.play(FadeIn(skip[0], shift=RIGHT * 0.2), run_time=0.4)
            self.until(0.6)   # "simple tree models usually win"
            self.play(FadeIn(skip[1], shift=RIGHT * 0.2), run_time=0.4)

        with self.voiceover("w3"):
            self.play(FadeIn(skip[2], shift=RIGHT * 0.2), run_time=0.4)
            self.until(0.3)   # "endless streams"
            self.play(FadeIn(skip[3], shift=RIGHT * 0.2), run_time=0.4)
            self.until(0.62)  # "fixed-size memory, like RNNs"
            self.play(FadeIn(skip[4], shift=RIGHT * 0.2), run_time=0.4)

        self.clear(keep_map=False)


# ---------- 12. Recap ----------

class Recap(TScene):
    def construct(self):
        head = heading("Recap")
        lines = VGroup(bullet("Every word sees every word", T.SUCCESS, size=30),
                       bullet("Parallel → fast training", T.SUCCESS, size=30),
                       bullet("Cost: n² memory", T.FAILURE, size=30))
        lines.arrange(DOWN, aligned_edge=LEFT, buff=0.55).move_to(LEFT * 2.6 + UP * 0.2)
        m = block_map()
        for st in m.steps.values():
            st.mark(T.SUCCESS)
        m.scale(0.62).move_to(RIGHT * 4.0 + DOWN * 0.1)

        with self.voiceover("r1"):
            self.play(FadeIn(head), run_time=0.5)
            for k, t in enumerate((0.1, 0.42, 0.68)):
                self.until(t)
                self.play(FadeIn(lines[k], shift=RIGHT * 0.2), run_time=0.5)

        with self.voiceover("r2"):
            self.play(FadeIn(m, shift=UP * 0.2), run_time=1.0)

        self.wait(0.8)
        self.clear(keep_map=False, run_time=1.0)
