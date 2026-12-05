"""AI/ML Playlist #76: Capstone 2 — retrieval and answers with citations (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

CODE = """def ask(question, history):
    q = rewrite(question, history)              # standalone query
    hits = rerank(q, hybrid_search(q, k=20))[:5]
    context = "\\n".join(f"[{i+1}] ({h.file} p.{h.page}) {h.text}"
                        for i, h in enumerate(hits))
    msg = client.messages.create(
        model="claude-sonnet-5-5", max_tokens=500,
        system="Answer ONLY from the excerpts. Cite like [1]. "
               "If the answer is missing, say so.",
        messages=history + [{"role": "user",
                             "content": f"{context}\\n\\nQ: {q}"}])
    return msg.content[0].text, hits"""


class Hook(MLReel):
    def construct(self):
        badge = series_badge(76).move_to(UP * 4.9)
        db = Database("knowledge base").scale(0.8).move_to(UP * 3.4 + LEFT * 2.0)
        ok = tag("ready ✓", T.SUCCESS, 22).next_to(db, DOWN, buff=0.15)
        brain = Step("find + answer + cite", width=3.0, height=0.8, size=22, color=T.PROGRESS).move_to(UP * 3.4 + RIGHT * 1.6)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(db), FadeIn(ok), run_time=0.6)
            self.until(0.4)
            self.play(FadeIn(brain), GrowArrow(Arrow(db.get_right(), brain.get_left(), buff=0.1, color=T.MUTED)), run_time=0.5)
            t = big_text("Capstone part 2", T.PROGRESS, 40).move_to(UP * 1.0)
            self.play(Write(t), run_time=0.5)
        self.clear()


class Retrieve(MLReel):
    def construct(self):
        h = heading("1. Hybrid search + rerank")
        q = tag("question", T.NORMAL, 22).move_to(UP * 4.3)
        vs = Step("vector search", width=2.4, height=0.55, size=20, color=T.NORMAL).move_to(UP * 3.3 + LEFT * 1.7)
        bm = Step("BM25 keywords", width=2.4, height=0.55, size=20, color=T.PROGRESS).move_to(UP * 3.3 + RIGHT * 1.7)
        top20 = VGroup(*[Rectangle(width=0.22, height=0.45, stroke_width=0, fill_color=T.MUTED, fill_opacity=0.7) for _ in range(20)])
        top20.arrange(RIGHT, buff=0.04).move_to(UP * 2.2)
        tl = label("top 20", size=20, color=T.MUTED).next_to(top20, RIGHT, buff=0.15)
        with self.voiceover("r1"):
            self.play(FadeIn(q), run_time=0.3)
            self.play(FadeIn(vs), FadeIn(bm), run_time=0.5)
            self.until(0.6)
            self.play(LaggedStart(*[FadeIn(r) for r in top20], lag_ratio=0.03), FadeIn(tl), run_time=0.8)
        ce = Step("cross-encoder rerank", width=3.2, height=0.6, size=20, color=T.SUCCESS).move_to(UP * 1.1)
        top5 = VGroup(*[Rectangle(width=0.5, height=0.45, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.85) for _ in range(5)])
        top5.arrange(RIGHT, buff=0.08).move_to(UP * 0.0)
        with self.voiceover("r2"):
            self.play(FadeIn(ce), run_time=0.4)
            self.until(0.3)
            self.play(TransformFromCopy(top20[:5], top5), run_time=0.7)
            t5 = label("best 5", size=20, color=T.SUCCESS).next_to(top5, RIGHT, buff=0.15)
            self.play(FadeIn(t5), run_time=0.3)
        self.clear()


class Prompt(MLReel):
    def construct(self):
        h = heading("2. Numbered excerpts")
        ex = VGroup(mono_tag("[1] (handbook p.12) Students must maintain 75%...", T.NORMAL, 16),
                    mono_tag("[2] (fees p.2) Last date: 15 March. Late fee ₹500...", T.NORMAL, 16),
                    mono_tag("[3] (hostel p.4) Gates close at 10 PM...", T.NORMAL, 16)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        if ex.width > 7.1:
            ex.scale_to_fit_width(7.1)
        ex.move_to(UP * 3.6)
        rules = VGroup(tag("answer ONLY from excerpts", T.PROGRESS, 22), tag("cite like [2]", T.SUCCESS, 22),
                       tag("missing? say so", T.FAILURE, 22)).arrange(DOWN, buff=0.15).move_to(UP * 1.6)
        with self.voiceover("p1"):
            self.play(Write(h), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(e, shift=RIGHT * 0.1) for e in ex], lag_ratio=0.25), run_time=1.0)
            for i, f in enumerate((0.55, 0.7, 0.85)):
                self.until(f)
                self.play(FadeIn(rules[i]), run_time=0.3)
        self.clear()


class Memory(MLReel):
    def construct(self):
        h = heading("3. Conversation memory")
        hist = VGroup(tag("What's the attendance rule?", T.NORMAL, 20), tag("75%, medical leave excepted [1]", T.SUCCESS, 20),
                      tag("And for hostel students?", T.NORMAL, 20)).arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to(UP * 3.5)
        rw = tag("→ \"attendance rule for hostel students?\"", T.PROGRESS, 20).move_to(UP * 1.9)
        with self.voiceover("m1"):
            self.play(Write(h), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(x) for x in hist], lag_ratio=0.3), run_time=1.0)
            self.until(0.55)
            self.play(FadeIn(rw, shift=DOWN * 0.1), run_time=0.5)
        self.clear()


class Generate(MLReel):
    def construct(self):
        h = heading("4. Generate + sources")
        inputs = VGroup(*[tag(t, c, 20) for t, c in (("system rules", T.PROGRESS), ("history", T.MUTED), ("excerpts", T.NORMAL),
                                                     ("question", T.NORMAL))]).arrange(RIGHT, buff=0.1)
        if inputs.width > 7.1:
            inputs.scale_to_fit_width(7.1)
        inputs.move_to(UP * 4.0)
        llm = Step("LLM", width=1.8, height=0.7, size=26, color=T.SUCCESS).move_to(UP * 2.8)
        out = VGroup(tag("15 March; ₹500 late fee after [2]", T.SUCCESS, 20),
                     mono_tag("sources: fees.pdf p.2", T.MUTED, 18)).arrange(DOWN, buff=0.12).move_to(UP * 1.4)
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(inputs), run_time=0.6)
            self.play(FadeIn(llm), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(out), run_time=0.6)
        self.clear()


class Code(MLReel):
    def construct(self):
        h = heading("ask()")
        code = CodeBlock(CODE, size=15, title="answer.py")
        code.shift(UP * (4.3 - code.get_top()[1]))
        with self.voiceover("c1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            for idx, f in ((1, 0.15), (2, 0.3), ([3, 4], 0.5), ([5, 6, 7, 8, 9, 10], 0.7)):
                self.until(f)
                self.play(code.focus(idx, T.PROGRESS), run_time=0.3)
        self.clear()


class Eval(MLReel):
    def construct(self):
        h = heading("Test before shipping")
        checks = VGroup(tag("30 real questions", T.NORMAL, 24), tag("answer correct?", T.SUCCESS, 24),
                        tag("citation → right page?", T.SUCCESS, 24), tag("tune chunk size + k", T.PROGRESS, 24)).arrange(DOWN, buff=0.18)
        checks.move_to(UP * 3.0)
        with self.voiceover("e1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.05, 0.3, 0.45, 0.75)):
                self.until(f)
                self.play(FadeIn(checks[i], shift=UP * 0.1), run_time=0.35)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Hybrid search + rerank", T.NORMAL), ("Numbered excerpts, strict rules", T.PROGRESS),
                          ("Rewrite follow-ups", T.SUCCESS), ("Evaluate citations", T.FAILURE)],
                   "o2", "A student asks about the canteen menu,\nwhich isn't in any PDF. What should the bot say?",
                   "Capstone part 3: interface + deployment", 77)
