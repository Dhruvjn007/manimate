"""DSA Playlist #01: Two Sum (LeetCode 1), vertical Reel."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import Reel, big_text, tag
from common.dsa import ArrayRow, Pointer, HashMapPanel, CodeBlock, complexity, intro_card, followup_card, MONO

T.apply(vertical=True)

NUMS = [3, 8, 1, 6, 4]
TARGET = 10

BRUTE = """
for i in range(n):
  for j in range(i + 1, n):
    if nums[i] + nums[j] == target:
      return [i, j]
"""

OPTIMAL = """
seen = {}
for i, x in enumerate(nums):
  need = target - x
  if need in seen:
    return [seen[need], i]
  seen[x] = i
"""


def eq(text, color=T.FG, size=44):
    return Text(text, font=MONO, font_size=size, color=color, weight="BOLD")


class Intro(Reel):
    def construct(self):
        card = intro_card(1, "Two Sum", "Arrays & Hashing", "Easy", series_no=1, series_total=78)
        card.move_to(UP * 2.4)
        with self.voiceover("i1"):
            self.play(FadeIn(card.series), FadeIn(card.badge, scale=0.8), run_time=0.6)
            self.play(Write(card.title), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in card.tags], lag_ratio=0.3), run_time=0.7)
        hook = tag("The #1 interview warm-up", T.SUCCESS, 30).move_to(DOWN * 0.4)
        with self.voiceover("i2"):
            self.play(FadeIn(hook, shift=UP * 0.2), run_time=0.6)
            self.until(0.6)  # "the most useful trick"
            self.play(Indicate(card.title, color=T.PROGRESS), run_time=0.9)
        self.clear()


class Question(Reel):
    def construct(self):
        h = heading("The question")
        arr = ArrayRow([2, 7, 11, 15]).move_to(UP * 3.2)
        tgt = tag("target = 9", T.PROGRESS, 32).move_to(UP * 1.9)
        with self.voiceover("q1"):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in arr.cells], lag_ratio=0.2),
                      FadeIn(arr.indices), run_time=1.2)
            self.until(0.75)
            self.play(FadeIn(tgt, scale=0.9), run_time=0.5)
        e = eq("2 + 7 = 9", T.SUCCESS).move_to(UP * 0.95)
        out = tag("return [0, 1]", T.SUCCESS, 32).move_to(UP * 0.05)
        with self.voiceover("q2"):
            self.until(0.45)  # "two plus seven is nine"
            self.play(arr.highlight([0, 1]), run_time=0.5)
            self.play(Write(e), run_time=0.6)
            self.until(0.75)  # "index zero and index one"
            self.play(Indicate(arr.indices[0], color=T.SUCCESS, scale_factor=1.6),
                      Indicate(arr.indices[1], color=T.SUCCESS, scale_factor=1.6), run_time=0.7)
            self.play(FadeIn(out, shift=UP * 0.2), run_time=0.5)
        r1 = tag("Exactly one answer", T.NORMAL, 28).move_to(DOWN * 0.9)
        r2 = tag("Same element twice: not allowed", T.FAILURE, 28).move_to(DOWN * 1.6)
        with self.voiceover("q3"):
            self.until(0.2)
            self.play(FadeIn(r1, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(r2, shift=UP * 0.2), run_time=0.5)
        self.clear()


class BruteIdea(Reel):
    def check(self, arr, pi, pj, read, i, j, run_time=0.55):
        s = NUMS[i] + NUMS[j]
        ok = s == TARGET
        new = eq(f"{NUMS[i]} + {NUMS[j]} = {s}", T.SUCCESS if ok else T.FAILURE).move_to(read)
        self.play(pj.to(arr.cell(j), buff=0.5), run_time=run_time * 0.5)
        self.play(Transform(read, new), arr.highlight(j, T.SUCCESS if ok else T.FAILURE, 0.3), run_time=run_time * 0.5)
        if not ok:
            self.play(arr.reset(j), run_time=0.15)
        return ok

    def construct(self):
        h = heading(f"Brute force  ·  target = {TARGET}")
        arr = ArrayRow(NUMS).move_to(UP * 2.7)
        pi = Pointer("i", T.PROGRESS, side=UP).at(arr.cell(0))
        pj = Pointer("j", T.NORMAL, side=DOWN).at(arr.cell(1), buff=0.5)
        read = eq(" ", T.FG).move_to(UP * 0.3)
        hint = label("try every pair", size=30, color=T.MUTED).move_to(UP * 0.3)
        with self.voiceover("b1"):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in arr.cells], lag_ratio=0.15),
                      FadeIn(arr.indices), run_time=1.0)
            self.play(FadeIn(hint), run_time=0.4)
        self.add(read)
        with self.voiceover("b2"):
            self.play(FadeIn(pi, shift=DOWN * 0.2), arr.highlight(0, T.PROGRESS, 0.3), FadeOut(hint), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(pj, shift=UP * 0.2), run_time=0.3)
            self.until(0.5)
            for j in range(1, 5):
                self.check(arr, pi, pj, read, 0, j)
        with self.voiceover("b3"):
            self.play(arr.reset(0), pi.to(arr.cell(1)), pj.to(arr.cell(2), buff=0.5), run_time=0.5)
            self.play(arr.highlight(1, T.PROGRESS, 0.3), run_time=0.2)
            self.until(0.15)
            for j in range(2, 5):
                self.check(arr, pi, pj, read, 1, j, run_time=0.9)
                self.wait(0.6)
        with self.voiceover("b4"):
            self.play(arr.reset(1), pi.to(arr.cell(2)), pj.to(arr.cell(3), buff=0.5), run_time=0.5)
            self.play(arr.highlight(2, T.PROGRESS, 0.3), run_time=0.2)
            self.until(0.08)
            for j in (3, 4):
                self.check(arr, pi, pj, read, 2, j, run_time=0.9)
                self.wait(0.5)
            self.until(0.5)  # "then six plus four"
            self.play(arr.reset(2), pi.to(arr.cell(3)), run_time=0.4)
            self.play(arr.highlight(3, T.PROGRESS, 0.3), run_time=0.2)
            self.check(arr, pi, pj, read, 3, 4, run_time=0.8)
            self.play(arr.highlight([3, 4], T.SUCCESS, 0.35), Indicate(read, color=T.SUCCESS), run_time=0.7)
            count = tag("10 checks for 5 numbers", T.FAILURE, 28).move_to(DOWN * 0.7)
            self.play(FadeIn(count, shift=UP * 0.2), run_time=0.5)
        self.clear()


class BruteCost(Reel):
    def construct(self):
        h = heading("Brute force: cost")
        code = CodeBlock(BRUTE, size=24).move_to(UP * 3.3)
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code.frame), run_time=0.5)
            self.play(FadeIn(code.lines[0]), code.focus(0), run_time=0.5)
            self.until(0.38)  # "j walks everything after i"
            self.play(FadeIn(code.lines[1]), code.focus(1), run_time=0.5)
            self.until(0.7)
            self.play(FadeIn(code.lines[2:]), code.focus([2, 3]), run_time=0.6)
        # triangle of pair checks: row i has n-1-i dots
        tri = VGroup()
        for r in range(4):
            row = VGroup(*[Dot(radius=0.12, color=T.FAILURE) for _ in range(4 - r)]).arrange(RIGHT, buff=0.22)
            tri.add(row)
        tri.arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to(UP * 0.9 + LEFT * 1.6)
        tri_l = label("≈ n² / 2 checks", size=32, color=T.FAILURE).next_to(tri, RIGHT, buff=0.6)
        chips = complexity("O(n²)", "O(1)").move_to(DOWN * 0.5)
        with self.voiceover("c2"):
            self.play(code.unfocus(), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for row in tri for d in row], lag_ratio=0.08),
                      run_time=1.6)
            self.play(FadeIn(tri_l, shift=LEFT * 0.2), run_time=0.5)
            self.until(0.7)  # "time is O of n squared"
            self.play(FadeIn(chips[0], shift=UP * 0.2), run_time=0.5)
        slow = tag("n = 10,000  →  50 million checks", T.FAILURE, 28).move_to(DOWN * 1.4)
        with self.voiceover("c3"):
            self.play(FadeIn(chips[1], shift=UP * 0.2), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(slow, shift=UP * 0.2), run_time=0.5)
            self.until(0.85)
            self.play(Wiggle(slow), run_time=0.7)
        self.clear()


class OptimalIdea(Reel):
    def construct(self):
        h = heading("The flip")
        old = big_text("Which pair works?", T.MUTED, 44).move_to(UP * 3.3)
        cross = Line(old.get_left(), old.get_right(), color=T.FAILURE, stroke_width=5)
        new = big_text("What partner do I need?", T.SUCCESS, 44).move_to(UP * 2.2)
        with self.voiceover("o1"):
            self.play(Write(h), run_time=0.5)
            self.play(FadeIn(old), run_time=0.5)
            self.until(0.35)
            self.play(Create(cross), run_time=0.4)
            self.until(0.7)
            self.play(FadeIn(new, shift=UP * 0.2), run_time=0.6)
        hold = ArrayRow([3], show_index=False)
        hold_l = label("holding", size=24, color=T.MUTED).next_to(hold, LEFT, buff=0.2)
        need = eq("need = 10 − 3 = 7", T.PROGRESS, 32).next_to(hold, RIGHT, buff=0.3)
        VGroup(hold_l, hold, need).move_to(UP * 0.8)
        formula = tag("need = target − x", T.PROGRESS, 34).move_to(DOWN * 0.3)
        with self.voiceover("o2"):
            self.play(FadeIn(hold), FadeIn(hold_l), run_time=0.5)
            self.until(0.35)
            self.play(Write(need), run_time=0.8)
            self.until(0.7)
            self.play(FadeIn(formula, scale=0.9), run_time=0.5)
        mp = tag("hash map:  number → index", T.NORMAL, 30).move_to(DOWN * 1.05)
        fast = tag("lookup  O(1)", T.SUCCESS, 28).move_to(DOWN * 1.65)
        with self.voiceover("o3"):
            self.until(0.45)  # "that memory is a hash map"
            self.play(FadeIn(mp, shift=UP * 0.2), run_time=0.5)
            self.until(0.8)
            self.play(FadeIn(fast, shift=UP * 0.2), run_time=0.5)
        self.clear()


class HashWalk(Reel):
    def construct(self):
        h = heading(f"One pass  ·  target = {TARGET}")
        arr = ArrayRow(NUMS).move_to(UP * 2.75)
        pi = Pointer("i", T.PROGRESS, side=UP).at(arr.cell(0))
        mp = HashMapPanel("seen", ("num", "idx"), col_w=1.1)
        mp.move_to(LEFT * 1.9 + UP * (1.6 - mp.height / 2))
        status = VGroup().move_to(RIGHT * 1.7 + UP * 1.0)
        with self.voiceover("h1"):
            self.play(Write(h), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in arr.cells], lag_ratio=0.15),
                      FadeIn(arr.indices), run_time=1.0)
            self.play(FadeIn(mp), run_time=0.5)

        def status_for(i):
            n = TARGET - NUMS[i]
            g = VGroup(eq(f"x = {NUMS[i]}", T.FG, 32), eq(f"need {n}", T.PROGRESS, 32)).arrange(DOWN, buff=0.25)
            return g.move_to(RIGHT * 1.75 + UP * 1.0)

        def step(i, quick=False):
            rt = 0.35 if quick else 0.5
            anims = [arr.highlight(i, T.PROGRESS, 0.3)]
            if i > 0:
                anims += [arr.reset(i - 1), pi.to(arr.cell(i))]
            else:
                anims += [FadeIn(pi, shift=DOWN * 0.2)]
            self.play(*anims, run_time=rt)
            new = status_for(i)
            self.play(*([FadeOut(status)] if len(status) else []), FadeIn(new), run_time=rt)
            return new

        def miss(st):
            m = label("not in map", size=26, color=T.MUTED).next_to(st, DOWN, buff=0.25)
            self.play(FadeIn(m), run_time=0.3)
            return VGroup(*st, m)

        def store(i, rt=0.5):
            row, anim = mp.put(NUMS[i], i)
            self.play(anim, run_time=rt)

        with self.voiceover("h2"):
            status = step(0)
            self.until(0.4)
            status = miss(status)
            self.until(0.65)
            store(0)
        with self.voiceover("h3"):
            status = step(1)
            self.until(0.4)
            status = miss(status)
            self.until(0.6)
            store(1)
        with self.voiceover("h4"):
            status = step(2, quick=True)
            status = miss(status)
            self.until(0.3)
            store(2, 0.35)
            self.until(0.45)
            status = step(3, quick=True)
            status = miss(status)
            self.until(0.82)
            store(3, 0.35)
        with self.voiceover("h5"):
            status = step(4)
            self.until(0.3)  # "and six is in the map"
            hit = label("found!", size=30, color=T.SUCCESS).next_to(status, DOWN, buff=0.25)
            self.play(mp.flash(6), FadeIn(hit), run_time=0.5)
            self.until(0.55)
            ans = tag("return [3, 4]", T.SUCCESS, 34).move_to(DOWN * 1.3 + RIGHT * 1.75)
            self.play(arr.highlight([3, 4], T.SUCCESS, 0.35), FadeIn(ans, shift=UP * 0.2), run_time=0.6)
            self.until(0.85)
            self.play(Indicate(ans, color=T.SUCCESS), run_time=0.6)
        self.clear()


class OptimalCode(Reel):
    def construct(self):
        h = heading("Optimal: hash map")
        code = CodeBlock(OPTIMAL, size=24).move_to(UP * 2.8)
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(code.frame), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(code.lines[0]), code.focus(0), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(code.lines[1]), code.focus(1), run_time=0.5)
        with self.voiceover("p2"):
            self.play(FadeIn(code.lines[2]), code.focus(2), run_time=0.5)
            self.until(0.45)
            self.play(FadeIn(code.lines[3:5]), code.focus([3, 4]), run_time=0.6)
        note = tag("check first, then store", T.PROGRESS, 28).move_to(DOWN * 0.1)
        with self.voiceover("p3"):
            self.play(FadeIn(code.lines[5]), code.focus(5), run_time=0.5)
            self.until(0.45)  # "we check before we store"
            self.play(code.focus([3, 5]), FadeIn(note, shift=UP * 0.2), run_time=0.6)
        chips = complexity("O(n)", "O(n)").move_to(DOWN * 0.9)
        trade = label("memory  →  speed", size=30, color=T.SUCCESS).move_to(DOWN * 1.7)
        with self.voiceover("p4"):
            self.play(code.unfocus(), FadeOut(note), run_time=0.3)
            self.play(FadeIn(chips[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(chips[1], shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            self.play(FadeIn(trade, shift=UP * 0.2), run_time=0.5)
        self.clear()


class FollowUp(Reel):
    def construct(self):
        card = followup_card("Array already sorted?\nSolve it in O(1) extra space.", "two pointers")
        card.move_to(UP * 3.0)
        with self.voiceover("f1"):
            self.play(FadeIn(card[0]), FadeIn(card.head), run_time=0.5)
            self.until(0.3)
            self.play(FadeIn(card.q[0], shift=UP * 0.2), run_time=0.5)
            self.until(0.62)
            self.play(FadeIn(card.q[1], shift=UP * 0.2), run_time=0.5)
        cm = Text("Comment your answer ↓", font=T.FONT, font_size=40, color=T.SUCCESS, weight="BOLD")
        if cm.width > T.STAGE_W:
            cm.scale_to_fit_width(T.STAGE_W)
        cm.move_to(UP * 0.4)
        nxt = VGroup(label("Next:", size=26, color=T.MUTED),
                     label("Contains Duplicate (LeetCode 217)", size=30, color=T.PROGRESS)).arrange(DOWN, buff=0.12)
        nxt.move_to(DOWN * 1.0)
        with self.voiceover("f2"):
            self.play(FadeIn(card.hint), run_time=0.4)
            self.until(0.3)
            self.play(FadeIn(cm, scale=0.9), run_time=0.5)
            self.play(Indicate(cm, color=T.SUCCESS), run_time=0.7)
            self.until(0.75)
            self.play(FadeIn(nxt, shift=UP * 0.2), run_time=0.5)
        self.wait(0.6)
