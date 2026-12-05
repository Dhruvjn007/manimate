"""AI/ML Playlist #77: Capstone 3 — interface, deployment and series finale (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

UI = """import streamlit as st

st.title("Ask your college PDFs")
st.session_state.setdefault("history", [])
for m in st.session_state.history:
    st.chat_message(m["role"]).write(m["content"])

if q := st.chat_input("Ask about fees, exams, hostel..."):
    st.chat_message("user").write(q)
    answer, hits = ask(q, st.session_state.history)
    st.chat_message("assistant").write(answer)
    with st.expander("Sources"):
        for h in hits:
            st.write(f"{h.file}, page {h.page}")
    st.session_state.history += [{"role": "user", "content": q},
                                 {"role": "assistant", "content": answer}]"""


class Hook(MLReel):
    def construct(self):
        badge = series_badge(77).move_to(UP * 4.9)
        fn = mono_tag("ask(question) → answer + citations ✓", T.SUCCESS, 22).move_to(UP * 3.9)
        phone = RoundedRectangle(width=2.2, height=3.6, corner_radius=0.3, stroke_color=T.FG, stroke_width=3).move_to(UP * 1.8)
        msgs = VGroup(tag("hostel curfew?", T.NORMAL, 16), tag("10 PM [hostel p.4]", T.SUCCESS, 16)).arrange(DOWN, buff=0.15)
        msgs.move_to(phone)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(fn), run_time=0.5)
            self.until(0.45)
            self.play(Create(phone), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.1) for m in msgs], lag_ratio=0.4), run_time=0.8)
        self.clear()


class Backend(MLReel):
    def construct(self):
        h = heading("Backend: FastAPI")
        ep1 = VGroup(mono_tag("POST /ask", T.SUCCESS, 24), label("question + history → answer + sources", size=20)).arrange(DOWN, buff=0.1)
        ep2 = VGroup(mono_tag("POST /ingest  (admin)", T.PROGRESS, 24), label("upload new circulars", size=20)).arrange(DOWN, buff=0.1)
        VGroup(ep1, ep2).arrange(DOWN, buff=0.45).move_to(UP * 3.0)
        with self.voiceover("b1"):
            self.play(Write(h), run_time=0.3)
            self.until(0.1)
            self.play(FadeIn(ep1, shift=UP * 0.1), run_time=0.5)
            self.until(0.6)
            self.play(FadeIn(ep2, shift=UP * 0.1), run_time=0.5)
        self.clear()


class Interface(MLReel):
    def construct(self):
        code = CodeBlock(UI, size=14, title="app.py")
        code.shift(UP * (4.8 - code.get_top()[1]))
        with self.voiceover("u1"):
            self.play(FadeIn(code), run_time=0.6)
            for idx, f in (([4, 5], 0.25), (7, 0.4), (9, 0.55), (10, 0.65), ([11, 12, 13], 0.8)):
                self.until(f)
                self.play(code.focus(idx, T.SUCCESS if f > 0.6 else T.PROGRESS), run_time=0.25)
        self.clear()


class Deploy(MLReel):
    def construct(self):
        h = heading("Deploy")
        boxes = VGroup(Step("api", width=1.8, height=0.6, size=22, color=T.NORMAL), Step("ui", width=1.8, height=0.6, size=22, color=T.SUCCESS),
                       Step("chroma volume", width=2.4, height=0.6, size=20, color=T.PROGRESS)).arrange(RIGHT, buff=0.2)
        if boxes.width > 7.0:
            boxes.scale_to_fit_width(7.0)
        frame = SurroundingRectangle(boxes, color=T.MUTED, buff=0.2, corner_radius=0.12)
        fl = label("docker compose", size=22, color=T.MUTED).next_to(frame, UP, buff=0.1)
        g = VGroup(frame, boxes, fl).move_to(UP * 3.3)
        with self.voiceover("d1"):
            self.play(Write(h), run_time=0.3)
            self.play(Create(frame), FadeIn(fl), LaggedStart(*[FadeIn(b) for b in boxes], lag_ratio=0.2), run_time=1.0)
            self.until(0.5)
            host = tag("cloud service or small VM", T.NORMAL, 22).move_to(UP * 1.8)
            self.play(FadeIn(host), run_time=0.4)
            self.until(0.8)
            sec = tag("keys as secrets", T.FAILURE, 22).move_to(UP * 1.0)
            self.play(FadeIn(sec), run_time=0.3)
        self.clear()


class Guard(MLReel):
    def construct(self):
        h = heading("Guardrails")
        g = VGroup(*[tag(t, c, 22) for t, c in (("rate limit per user", T.NORMAL), ("refuse non-college questions", T.PROGRESS),
                                                ("store no unneeded personal data", T.FAILURE), ("\"confirm with the official notice\"", T.SUCCESS))])
        g.arrange(DOWN, buff=0.18).move_to(UP * 3.0)
        with self.voiceover("g1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.1, 0.3, 0.5, 0.75)):
                self.until(f)
                self.play(FadeIn(g[i], shift=UP * 0.1), run_time=0.35)
        self.clear()


class Extend(MLReel):
    def construct(self):
        h = heading("Take it further")
        ideas = VGroup(*[tag(t, T.SUCCESS, 22) for t in ("questions in Hindi", "WhatsApp bot", "auto-ingest circulars daily",
                                                         "👍 / 👎 feedback" if False else "thumbs up / down feedback")])
        ideas.arrange(DOWN, buff=0.18).move_to(UP * 3.0)
        with self.voiceover("x1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.15, 0.35, 0.5, 0.7)):
                self.until(f)
                self.play(FadeIn(ideas[i], shift=UP * 0.1), run_time=0.35)
        self.clear()


class Finale(MLReel):
    def construct(self):
        t = big_text("Series complete: 77 / 77", T.SUCCESS, 40).move_to(UP * 4.3)
        path = ["regression", "gradient descent", "neural nets", "CNNs", "transformers", "LLMs", "agents", "your own app"]
        steps = VGroup(*[tag(p, T.NORMAL if i < 7 else T.PROGRESS, 22) for i, p in enumerate(path)]).arrange_in_grid(4, 2, buff=(0.4, 0.2))
        steps.move_to(UP * 2.0)
        with self.voiceover("f1"):
            self.play(Write(t), run_time=0.8)
            self.until(0.15)
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.1) for s in steps], lag_ratio=0.2), run_time=2.0)
            self.until(0.8)
            th = big_text("Thank you for learning with me", T.PROGRESS, 30).move_to(DOWN * 0.4)
            self.play(Write(th), run_time=0.8)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("FastAPI backend", T.NORMAL), ("Streamlit chat UI", T.SUCCESS),
                          ("Docker Compose deploy", T.PROGRESS), ("Guardrails for real users", T.FAILURE)],
                   "o2", "What feature would you add\nto this app first?")
