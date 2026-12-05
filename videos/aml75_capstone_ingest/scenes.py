"""AI/ML Playlist #75: Capstone 1 — Chat with your college PDFs: planning and ingestion (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Database, Document, Step, label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

CODE = """from pypdf import PdfReader
import chromadb, glob

db = chromadb.PersistentClient("kb").get_or_create_collection("college")

for path in glob.glob("pdfs/*.pdf"):
    for page_no, page in enumerate(PdfReader(path).pages, 1):
        text = clean(page.extract_text())
        for i, chunk in enumerate(split(text, size=400, overlap=50)):
            db.add(ids=[f"{path}:{page_no}:{i}"], documents=[chunk],
                   metadatas=[{"file": path, "page": page_no}])"""


def phase(n, title, color, active=False):
    s = Step(f"Part {n}: {title}", width=6.0, height=0.7, size=22, color=color)
    if not active:
        s.set_opacity(0.45)
    return s


class Hook(MLReel):
    def construct(self):
        badge = series_badge(75).move_to(UP * 4.9)
        t = big_text("Capstone: Chat with your college PDFs", T.PROGRESS, 30).move_to(UP * 4.1)
        docs = VGroup(*[Document(n).scale(0.55) for n in ("handbook", "fees", "hostel", "exams")]).arrange(RIGHT, buff=0.3).move_to(UP * 2.8)
        q = tag("When is the last date to pay sem 2 fees?", T.NORMAL, 20).move_to(UP * 1.4)
        a = tag("15 March, with ₹500 late fee after. [fees.pdf, p.2]", T.SUCCESS, 18).move_to(UP * 0.6)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Write(t), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d) for d in docs], lag_ratio=0.2), run_time=0.9)
            self.until(0.6)
            self.play(FadeIn(q), run_time=0.4)
            self.play(FadeIn(a, shift=DOWN * 0.1), run_time=0.5)
        self.clear()


class Plan(MLReel):
    def construct(self):
        h = heading("The plan")
        ps = VGroup(phase(1, "ingestion", T.NORMAL, True), phase(2, "retrieval + answers", T.PROGRESS),
                    phase(3, "interface + deploy", T.SUCCESS)).arrange(DOWN, buff=0.3).move_to(UP * 2.9)
        with self.voiceover("p1"):
            self.play(Write(h), run_time=0.3)
            for i, f in enumerate((0.1, 0.4, 0.7)):
                self.until(f)
                self.play(FadeIn(ps[i], shift=UP * 0.1), run_time=0.4)
            here = tag("today", T.NORMAL, 22).next_to(ps[0], LEFT, buff=0.1)
            here.shift(RIGHT * max(0, -3.6 - here.get_left()[0]))
        self.clear()


class Extract(MLReel):
    def construct(self):
        h = heading("1. Extract text")
        pdf = Document("handbook.pdf").scale(0.8).move_to(UP * 3.4 + LEFT * 2.3)
        txt = VGroup(*[label(t, size=20) for t in ("§3 Attendance", "Students must maintain", "75% attendance in...")]).arrange(DOWN, buff=0.06,
                                                                                                                  aligned_edge=LEFT)
        txt.move_to(UP * 3.4 + RIGHT * 1.5)
        ar = Arrow(pdf.get_right(), txt.get_left(), buff=0.15, color=T.MUTED)
        al = label("pypdf", size=20, color=T.PROGRESS).next_to(ar, UP, buff=0.05)
        scan = tag("scanned notice → OCR first", T.PROGRESS, 22).move_to(UP * 1.9)
        with self.voiceover("e1"):
            self.play(Write(h), FadeIn(pdf), run_time=0.5)
            self.until(0.2)
            self.play(GrowArrow(ar), FadeIn(al), FadeIn(txt), run_time=0.7)
            self.until(0.6)
            self.play(FadeIn(scan), run_time=0.4)
        junk = VGroup(*[tag(t, T.FAILURE, 20) for t in ("headers / footers", "page numbers", "broken line breaks")]).arrange(RIGHT, buff=0.12)
        if junk.width > 7.1:
            junk.scale_to_fit_width(7.1)
        junk.move_to(UP * 0.8)
        with self.voiceover("e2"):
            self.play(FadeIn(junk), run_time=0.5)
            self.play(*[Create(Line(j.get_left(), j.get_right(), color=T.FAILURE, stroke_width=4)) for j in junk], run_time=0.5)
            self.until(0.6)
            g = label("garbage in, garbage answers out", size=22, color=T.MUTED).move_to(DOWN * 0.1)
            self.play(FadeIn(g), run_time=0.3)
        self.clear()


class Chunk(MLReel):
    def construct(self):
        h = heading("2. Chunk + metadata")
        chunks = VGroup(*[RoundedRectangle(width=2.0, height=1.0, corner_radius=0.08, stroke_color=T.NORMAL, stroke_width=2,
                                           fill_color=T.NORMAL, fill_opacity=0.15) for _ in range(3)]).arrange(RIGHT, buff=0.2)
        chunks.move_to(UP * 3.6)
        cl = label("~400 words, split by headings, small overlap", size=20, color=T.MUTED).next_to(chunks, DOWN, buff=0.12)
        meta = VGroup(mono_tag("file: handbook.pdf", T.PROGRESS, 18), mono_tag("page: 12", T.PROGRESS, 18),
                      mono_tag("section: §3 Attendance", T.PROGRESS, 18), mono_tag("date: 2026-07", T.PROGRESS, 18))
        meta.arrange(DOWN, buff=0.08, aligned_edge=LEFT).move_to(UP * 1.35)
        with self.voiceover("c1"):
            self.play(Write(h), LaggedStart(*[FadeIn(c) for c in chunks], lag_ratio=0.2), run_time=0.8)
            self.play(FadeIn(cl), run_time=0.3)
            self.until(0.55)
            self.play(LaggedStart(*[FadeIn(m, shift=RIGHT * 0.1) for m in meta], lag_ratio=0.2), run_time=0.9)
        with self.voiceover("c2"):
            cite = tag("cite: [handbook, p.12]", T.SUCCESS, 22).move_to(DOWN * 0.4 + LEFT * 1.6)
            filt = tag("filter: this semester", T.SUCCESS, 22).move_to(DOWN * 0.4 + RIGHT * 1.7)
            self.play(FadeIn(cite), run_time=0.4)
            self.until(0.5)
            self.play(FadeIn(filt), run_time=0.4)
        self.clear()


class Embed(MLReel):
    def construct(self):
        h = heading("3. Embed + store")
        chunks = VGroup(*[Rectangle(width=0.5, height=0.35, stroke_width=1, stroke_color=T.NORMAL, fill_color=T.NORMAL, fill_opacity=0.3)
                          for _ in range(8)]).arrange(RIGHT, buff=0.06).move_to(UP * 4.0)
        model = Step("embedding model", width=2.8, height=0.6, size=22, color=T.PROGRESS).move_to(UP * 2.9)
        db = Database("Chroma (on disk)").scale(0.8).move_to(UP * 1.4)
        a1 = Arrow(chunks.get_bottom(), model.get_top(), buff=0.06, color=T.MUTED, stroke_width=3)
        a2 = Arrow(model.get_bottom(), db.get_top(), buff=0.06, color=T.MUTED, stroke_width=3)
        with self.voiceover("m1"):
            self.play(Write(h), FadeIn(chunks), run_time=0.5)
            self.play(GrowArrow(a1), FadeIn(model), run_time=0.5)
            self.until(0.5)
            self.play(GrowArrow(a2), FadeIn(db), run_time=0.6)
            s = label("vectors + text + metadata", size=22, color=T.SUCCESS).next_to(db, DOWN, buff=0.15)
            self.play(FadeIn(s), run_time=0.3)
        self.clear()


class Code(MLReel):
    def construct(self):
        h = heading("ingest.py")
        code = CodeBlock(CODE, size=15, title="ingest.py")
        code.shift(UP * (4.3 - code.get_top()[1]))
        with self.voiceover("k1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            for idx, f in (([5, 6], 0.1), (7, 0.3), (8, 0.45), ([9, 10], 0.6)):
                self.until(f)
                self.play(code.focus(idx, T.SUCCESS if f > 0.55 else T.PROGRESS), run_time=0.3)
            self.until(0.8)
            rr = tag("re-run when new circulars arrive", T.NORMAL, 22).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(rr), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Extract + clean text", T.NORMAL), ("Chunk with metadata", T.PROGRESS),
                          ("Embed + store in Chroma", T.SUCCESS)],
                   "o2", "Which PDFs from your college\nwould you load first?",
                   "Capstone part 2: retrieval + cited answers", 76)
