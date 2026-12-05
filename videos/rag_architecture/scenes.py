"""RAG, end to end: building a production-grade system (~12.5 min).

Audio:    python -m common.tts videos/rag_architecture
Preview:  python -m common.build videos/rag_architecture
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

import numpy as np
from manim import *  # noqa: F403

from common import theme as T
from common.components import (Client, Database, Cache, Document, LLM, Step, Vector,
                               CodeSnippet, ToolCard, connect, send, label, title)
from common.narration import NarratedScene

T.apply()


# ---------- the pipeline map (the anchor diagram) ----------

TOP = ["Docs", "Parse", "Chunk", "Embed", "Vector store"]
BOTTOM = ["Question", "Rewrite", "Search", "Rerank", "LLM", "Answer"]


def pipeline_map():
    """Two lanes: indexing (offline) on top, query (per question) below.
    m.steps[name] -> Step, m.top_arrows / m.bottom_arrows, m.link (store -> search)."""
    top = VGroup(*[Step(n, width=1.9) for n in TOP]).arrange(RIGHT, buff=0.55).move_to(UP * 1.2)
    bottom = VGroup(*[Step(n, width=1.7) for n in BOTTOM]).arrange(RIGHT, buff=0.4).move_to(DOWN * 1.2)
    top_arrows = VGroup(*[connect(a, b, buff=0.06) for a, b in zip(top, top[1:])])
    bottom_arrows = VGroup(*[connect(a, b, buff=0.06) for a, b in zip(bottom, bottom[1:])])
    link = Arrow(top[4].get_bottom(), bottom[2].get_top(), buff=0.1, color=T.MUTED,
                 stroke_width=T.STROKE, max_tip_length_to_length_ratio=0.06)
    lane_top = label("Indexing: offline", size=24, color=T.MUTED).next_to(top, UP, buff=0.35).align_to(top, LEFT)
    lane_bottom = label("Query: every question", size=24, color=T.MUTED).next_to(bottom, DOWN, buff=0.35).align_to(bottom, LEFT)
    m = VGroup(top, bottom, top_arrows, bottom_arrows, link, lane_top, lane_bottom)
    m.top, m.bottom, m.top_arrows, m.bottom_arrows, m.link = top, bottom, top_arrows, bottom_arrows, link
    m.lane_top, m.lane_bottom = lane_top, lane_bottom
    m.steps = dict(zip(TOP + BOTTOM, list(top) + list(bottom)))
    return m


def heading(text):
    return title(text).scale(0.7).to_corner(UL, buff=0.45)


def bubble(text, color=T.FG, size=26):
    t = label(text, size=size, color=color)
    box = RoundedRectangle(width=t.width + 0.5, height=t.height + 0.4, corner_radius=0.15,
                           stroke_color=color, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
    return VGroup(box, t.move_to(box))


def chip(text, color=T.NORMAL, size=22):
    """Small rounded tag."""
    t = label(text, size=size, color=T.FG)
    box = RoundedRectangle(width=t.width + 0.4, height=t.height + 0.25, corner_radius=0.12,
                           stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=0.15)
    return VGroup(box, t.move_to(box))


def chunk_box(text, width=3.2, color=T.NORMAL, size=20):
    t = label(text, size=size)
    box = RoundedRectangle(width=max(width, t.width + 0.4), height=t.height + 0.35, corner_radius=0.08,
                           stroke_color=color, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
    return VGroup(box, t.move_to(box))


def recolor(group, color, fill=0.2, text_color=None):
    """Animation: change a chunk_box / bubble / chip outline (+ tint, + text color).
    Animates the whole group so the box never jumps in front of its text."""
    group.generate_target()
    group.target[0].set_stroke(color).set_fill(color if fill else T.PANEL, opacity=fill if fill else 1)
    if text_color:
        group.target[1].set_color(text_color)
    return MoveToTarget(group)


def outline(component, color):
    """Animation: recolor a component's .box outline, animating the whole component
    (animating .box alone would hide the icon inside it)."""
    component.generate_target()
    component.target.box.set_stroke(color)
    return MoveToTarget(component)


class RagScene(NarratedScene):
    """Adds the mini-map: the pipeline shrinks into the top-right corner and shows
    which stage this scene is about (yellow) and which are done (green)."""

    def show_map(self, current, done=(), intro=True):
        m = pipeline_map()
        for name in done:
            m.steps[name].mark(T.SUCCESS)
        m.steps[current].mark(T.PROGRESS)
        if intro:
            self.play(FadeIn(m), run_time=0.7)
            self.play(Indicate(m.steps[current], color=T.PROGRESS, scale_factor=1.15), run_time=0.8)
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

class Problem(RagScene):
    def construct(self):
        user = Client("Customer").move_to(LEFT * 4.8)
        bot = LLM("Chatbot").move_to(RIGHT * 1.0)
        arrow = connect(user, bot)

        with self.voiceover("p1"):
            self.play(FadeIn(user), FadeIn(bot), GrowArrow(arrow), run_time=1.0)
            q = bubble("Refund policy?").next_to(arrow, UP, buff=0.3)
            self.until(0.6)
            self.play(FadeIn(q, shift=UP * 0.2), send(arrow, T.NORMAL, run_time=1.2))

        answer = bubble("30 days, full refund").next_to(bot, RIGHT, buff=0.5).shift(UP * 0.9)
        tag = label("Hallucination", color=T.FAILURE).next_to(answer, DOWN, buff=0.3)
        truth = label("Real policy: 14 days", color=T.SUCCESS).next_to(tag, DOWN, buff=0.4)
        with self.voiceover("p2"):
            self.play(FadeIn(answer, shift=LEFT * 0.2), run_time=0.6)
            self.until(0.5)  # "completely made up"
            self.play(recolor(answer, T.FAILURE, text_color=T.FAILURE), outline(bot, T.FAILURE),
                      FadeIn(tag), run_time=0.6)
            self.until(0.8)  # "fourteen days"
            self.play(FadeIn(truth), run_time=0.5)

        q2 = bubble("Last week's doc?").next_to(arrow, UP, buff=0.3)
        doc = Document("New doc").move_to(RIGHT * 5.2 + DOWN * 1.6)
        no = bubble("No idea", color=T.MUTED).move_to(answer)
        tag2 = label("No private data", color=T.FAILURE).next_to(no, DOWN, buff=0.3)
        with self.voiceover("p3"):
            self.play(FadeOut(q), FadeOut(answer), FadeOut(tag), FadeOut(truth),
                      outline(bot, T.NORMAL), run_time=0.5)
            self.play(FadeIn(q2), send(arrow, T.NORMAL, run_time=1.0))
            self.play(FadeIn(no), run_time=0.5)
            self.until(0.45)  # "only knows what it saw in training"
            self.play(FadeIn(doc, shift=UP * 0.2), run_time=0.6)
            cross = VGroup(Line(UL, DR), Line(UR, DL)).scale(0.45).set_stroke(T.FAILURE, 5).move_to(doc.body)
            self.until(0.75)  # "never seen your private data"
            self.play(Create(cross), FadeIn(tag2), run_time=0.6)

        self.clear(keep_map=False)


# ---------- 2. Open book ----------

def head_icon(mark="?", color=T.NORMAL):
    head = Circle(radius=0.55, stroke_color=color, stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1)
    return VGroup(head, label(mark, size=40, color=color).move_to(head))


def book_icon():
    left = Rectangle(width=0.9, height=1.2, stroke_color=T.FG, stroke_width=T.STROKE,
                     fill_color=T.PANEL, fill_opacity=1)
    right = left.copy().next_to(left, RIGHT, buff=0)
    lines = VGroup(*[Line(LEFT * 0.3, RIGHT * 0.3).set_stroke(T.MUTED, 2) for _ in range(3)])
    lines.arrange(DOWN, buff=0.2)
    return VGroup(left, right, lines.copy().move_to(left), lines.move_to(right))


class OpenBook(RagScene):
    def construct(self):
        divider = DashedLine(UP * 3.2, DOWN * 3.2, color=T.MUTED, stroke_width=2)
        closed_head = head_icon("?").move_to(LEFT * 3.5 + UP * 0.3)
        closed_name = label("Closed book").next_to(closed_head, DOWN, buff=0.4)
        guess = bubble("Guess...", color=T.FAILURE).next_to(closed_head, UP, buff=0.4)

        with self.voiceover("o1"):
            self.play(Create(divider), FadeIn(closed_head), FadeIn(closed_name), run_time=0.8)
            self.until(0.7)  # "you guess"
            self.play(FadeIn(guess, shift=UP * 0.2), run_time=0.5)

        book = book_icon().move_to(RIGHT * 2.0 + UP * 0.3)
        open_head = head_icon("!", T.SUCCESS).move_to(RIGHT * 5.0 + UP * 0.3)
        read = Arrow(book.get_right(), open_head.get_left(), buff=0.2, color=T.MUTED, stroke_width=T.STROKE)
        open_name = label("Open book").next_to(VGroup(book, open_head), DOWN, buff=0.6)
        answer = bubble("Answer", color=T.SUCCESS).next_to(open_head, UP, buff=0.4)
        with self.voiceover("o2"):
            self.play(FadeIn(book), FadeIn(open_name), run_time=0.6)
            self.play(Indicate(book, color=T.PROGRESS), run_time=0.8)   # "flip to the right page"
            self.play(GrowArrow(read), FadeIn(open_head), run_time=0.7)
            self.play(FadeIn(answer, shift=UP * 0.2), run_time=0.5)

        flow = VGroup(Step("Question"), Step("Retrieve"), Step("Generate"), Step("Answer")).arrange(RIGHT, buff=0.7)
        flow.move_to(UP * 0.6)
        arrows = VGroup(*[connect(a, b, buff=0.08) for a, b in zip(flow, flow[1:])])
        docs = Database("Your docs").scale(0.7).next_to(flow[1], DOWN, buff=0.9)
        docs_arrow = Arrow(docs.body.get_top(), flow[1].get_bottom(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE)
        rag = title("RAG").set_color(T.NORMAL).to_edge(UP, buff=0.6)
        with self.voiceover("o3"):
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.6)
            self.play(Write(rag), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(s) for s in flow], lag_ratio=0.3),
                      LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.3), run_time=1.5)
            self.play(FadeIn(docs), GrowArrow(docs_arrow), run_time=0.6)
            self.until(0.45)  # "retrieve the right information first"
            self.play(flow[1].set_state(T.PROGRESS), send(docs_arrow, T.PROGRESS, run_time=0.8))
            self.until(0.7)   # "then let the model generate"
            self.play(flow[1].set_state(T.SUCCESS), flow[2].set_state(T.PROGRESS),
                      send(arrows[1], T.NORMAL, run_time=0.8))
            self.play(flow[2].set_state(T.SUCCESS), send(arrows[2], T.SUCCESS, run_time=0.8),
                      flow[3].set_state(T.SUCCESS))

        self.clear(keep_map=False)


# ---------- 3. Pipeline map ----------

class PipelineMap(RagScene):
    def construct(self):
        m = pipeline_map()
        top, bottom = m.top, m.bottom

        with self.voiceover("m1"):
            self.play(FadeIn(m.lane_top), FadeIn(top[0]), run_time=0.6)
            # "parse" / "chunks" / "embeddings" / "vector database"
            for i, at in zip(range(1, 5), (0.32, 0.45, 0.62, 0.85)):
                self.until(at)
                self.play(GrowArrow(m.top_arrows[i - 1]), FadeIn(top[i], shift=RIGHT * 0.2), run_time=0.5)

        with self.voiceover("m2"):
            self.play(FadeIn(m.lane_bottom), FadeIn(bottom[0]), run_time=0.6)
            # "clean up" / "search" / "rerank" / "language model" / "answer"
            for i, at in zip(range(1, 6), (0.25, 0.4, 0.55, 0.75, 0.92)):
                self.until(at)
                extra = [GrowArrow(m.link)] if i == 2 else []
                self.play(GrowArrow(m.bottom_arrows[i - 1]), FadeIn(bottom[i], shift=RIGHT * 0.2),
                          *extra, run_time=0.5)

        with self.voiceover("m3"):
            self.play(Succession(*[send(a, T.NORMAL, run_time=0.45) for a in m.bottom_arrows]))

        self.play(FadeOut(m), run_time=0.6)


# ---------- 4. Parsing ----------

def text_panel(lines, color, width=4.6, mono=False, size=20):
    font = "DejaVu Sans Mono" if mono else T.FONT
    rows = VGroup(*[Text(l, font=font, font_size=size, color=c) for l, c in lines])
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    frame = RoundedRectangle(width=max(width, rows.width + 0.6), height=rows.height + 0.6, corner_radius=0.12,
                             stroke_color=color, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
    rows.move_to(frame).align_to(frame, LEFT).shift(RIGHT * 0.3)
    return VGroup(frame, rows)


class Parsing(RagScene):
    def construct(self):
        head = heading("Parsing")
        sources = VGroup(Document("PDF"), Document("Web page"), Document("Slides"), Document("Sheet"))
        sources.arrange_in_grid(2, 2, buff=(0.5, 0.4)).move_to(LEFT * 4.6 + DOWN * 0.4)

        with self.voiceover("pa1"):
            self.show_map("Parse")
            self.play(FadeIn(head), LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in sources], lag_ratio=0.25),
                      run_time=1.4)

        arrow = Arrow(sources.get_right(), sources.get_right() + RIGHT * 1.4, color=T.MUTED, stroke_width=T.STROKE)
        R = T.FAILURE
        messy = text_panel([("ACME Corp   Page 3 of 12", R), ("Refund Plan Price within", R),
                            ("Basic 19 Pro 49 14 days", R), ("ACME Corp   Page 3 of 12", R)],
                           T.FAILURE, mono=True).next_to(arrow, RIGHT, buff=0.3)
        messy_name = label("Naive extraction", color=T.FAILURE).next_to(messy, UP, buff=0.25)
        with self.voiceover("pa2"):
            self.play(GrowArrow(arrow), run_time=0.5)
            self.play(FadeIn(messy), FadeIn(messy_name), run_time=0.8)
            self.until(0.4)  # "tables turn into word soup"
            self.play(Indicate(messy[1][1:3], color=T.FAILURE), run_time=0.8)
            self.until(0.65)  # "page headers repeat"
            self.play(Indicate(VGroup(messy[1][0], messy[1][3]), color=T.FAILURE), run_time=0.8)

        G = T.SUCCESS
        table = VGroup(*[label(t, size=20) for t in ("Plan", "Price", "Basic", "19", "Pro", "49")])
        table.arrange_in_grid(3, 2, buff=(0.8, 0.15), col_alignments="ll")
        clean = text_panel([("# Refund policy", T.FG), ("Returns within 14 days.", T.FG)], T.SUCCESS)
        clean_body = VGroup(clean[1], table).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        clean_frame = RoundedRectangle(width=messy[0].width, height=clean_body.height + 0.6, corner_radius=0.12,
                                       stroke_color=G, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
        clean_frame.move_to(messy)
        clean_body.move_to(clean_frame).align_to(clean_frame, LEFT).shift(RIGHT * 0.3)
        clean_name = label("Structure kept", color=T.SUCCESS).next_to(clean_frame, UP, buff=0.25)
        tools = label("Docling · Unstructured · PyMuPDF", size=22, color=T.MUTED).next_to(clean_frame, DOWN, buff=0.35)
        gigo = label("Garbage in, garbage out", size=30, color=T.PROGRESS).to_edge(DOWN, buff=0.45)
        with self.voiceover("pa3"):
            self.until(0.08)
            self.play(ReplacementTransform(messy[0], clean_frame), FadeOut(messy[1]),
                      ReplacementTransform(messy_name, clean_name), run_time=0.8)
            self.play(FadeIn(clean_body), FadeIn(tools), run_time=0.8)
            self.until(0.85)  # "garbage in, garbage out"
            self.play(Write(gigo), run_time=0.8)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 5. Chunking ----------

# A document as paragraphs: (width, topic opacity, starts a new heading?)
PARAS = [(1.2, 0.85, True), (1.6, 0.85, False), (0.9, 0.55, False),
         (1.4, 0.35, True), (1.1, 0.35, False), (1.5, 0.18, True), (1.3, 0.18, False)]
DOC_W = sum(w for w, _, _ in PARAS)


def doc_bar(x0=-3.2, y=0.0, scale=1.0):
    """The same document drawn as a strip of paragraphs. Returns (bar, x_of(position))."""
    bar = VGroup()
    x = 0
    for w, op, head in PARAS:
        r = Rectangle(width=(w - 0.05) * scale, height=0.55, stroke_width=0,
                      fill_color=T.NORMAL, fill_opacity=op)
        r.move_to([x0 + (x + w / 2) * scale, y, 0])
        bar.add(r)
        if head:
            bar.add(label("#", size=20, color=T.PROGRESS).next_to(r, UP, buff=0.05).align_to(r, LEFT))
        x += w
    return bar, (lambda pos: x0 + pos * scale)


def cuts(x_of, y, positions, color):
    return VGroup(*[Line([x_of(p), y - 0.38, 0], [x_of(p), y + 0.38, 0], color=color, stroke_width=4)
                    for p in positions])


class Chunking(RagScene):
    def construct(self):
        head = heading("Chunking")
        rows_y = [1.2, 0.0, -1.2, -2.4]
        names = ["Fixed + overlap", "Recursive", "By headings", "Semantic"]

        bars, row_labels = [], []
        for y, n in zip(rows_y, names):
            b, x_of = doc_bar(y=y)
            bars.append(b)
            row_labels.append(label(n, size=22, color=T.MUTED).move_to([-5.3, y, 0]))

        with self.voiceover("c1"):
            self.show_map("Chunk", done=["Parse"])
            self.play(FadeIn(head), run_time=0.4)
            bars[0].shift(DOWN * rows_y[0])  # start in the middle of the screen
            self.play(FadeIn(bars[0], shift=RIGHT * 0.3), run_time=0.8)
            self.until(0.7)  # "cut it into smaller pieces"
            self.play(bars[0].animate.shift(UP * rows_y[0]), run_time=0.6)

        fixed_at = [1.5, 3.0, 4.5, 6.0, 7.5]
        overlap = VGroup(*[Rectangle(width=0.3, height=0.6, stroke_width=0, fill_color=T.PROGRESS,
                                     fill_opacity=0.45).move_to([x_of(p), rows_y[0], 0]) for p in fixed_at])
        with self.voiceover("c2"):
            self.play(FadeIn(row_labels[0]), run_time=0.4)
            self.until(0.3)  # "every five hundred tokens"
            self.play(Create(cuts(x_of, rows_y[0], fixed_at, T.FG)), run_time=0.8)
            self.until(0.6)  # "a little overlap"
            self.play(FadeIn(overlap), run_time=0.6)

        snippet = CodeSnippet("RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=64)", size=20)
        snippet.to_edge(DOWN, buff=0.2)
        with self.voiceover("c3"):
            self.play(FadeIn(row_labels[1]), FadeIn(bars[1]), run_time=0.5)
            self.until(0.3)  # "paragraphs first"
            self.play(Create(cuts(x_of, rows_y[1], [2.8, 5.1, 7.7], T.SUCCESS)), run_time=0.8)
            self.until(0.75)  # "the usual default"
            self.play(FadeIn(snippet, shift=UP * 0.2), run_time=0.5)

        with self.voiceover("c4"):
            self.play(FadeOut(snippet), FadeIn(row_labels[2]), FadeIn(bars[2]), run_time=0.5)
            self.play(Create(cuts(x_of, rows_y[2], [3.7, 6.2], T.SUCCESS)), run_time=0.8)
            self.until(0.5)  # "semantic chunking"
            self.play(FadeIn(row_labels[3]), FadeIn(bars[3]), run_time=0.5)
            self.play(Create(cuts(x_of, rows_y[3], [2.8, 3.7, 6.2], T.SUCCESS)), run_time=0.8)

        small = chunk_box("14 days.", width=1.6, color=T.FAILURE)
        big = chunk_box("Refunds, shipping, warranty, pricing, contacts, ...", width=7.0, color=T.FAILURE)
        right = chunk_box("Refunds: returns within 14 days of purchase.", width=4.0, color=T.SUCCESS)
        sizes = VGroup(small, right, big).arrange(DOWN, buff=0.9).move_to(LEFT * 0.6 + DOWN * 0.4)
        notes = [label("Too small: no context", size=22, color=T.FAILURE),
                 label("A few hundred tokens", size=22, color=T.SUCCESS),
                 label("Too big: diluted", size=22, color=T.FAILURE)]
        for n, box in zip(notes, sizes):
            n.next_to(box, UP, buff=0.15)
        with self.voiceover("c5"):
            self.clear(run_time=0.5, keep=[head])
            self.until(0.15)  # "too small lose their context"
            self.play(FadeIn(small), FadeIn(notes[0]), run_time=0.5)
            self.until(0.38)  # "too big mix several topics"
            self.play(FadeIn(big), FadeIn(notes[2]), run_time=0.5)
            self.until(0.7)   # "a few hundred tokens is a good start"
            self.play(FadeIn(right), FadeIn(notes[1]), run_time=0.5)

        self.clear(keep_map=False)


# ---------- 6. Smart chunks ----------

class SmartChunks(RagScene):
    def construct(self):
        head = heading("Smarter chunks")
        parent = RoundedRectangle(width=3.2, height=4.0, corner_radius=0.15, stroke_color=T.NORMAL,
                                  stroke_width=2, fill_color=T.PANEL, fill_opacity=1).move_to(LEFT * 3.6 + DOWN * 0.4)
        children = VGroup(*[RoundedRectangle(width=2.6, height=0.6, corner_radius=0.08, stroke_color=T.MUTED,
                                             stroke_width=2, fill_color=T.NORMAL, fill_opacity=0.25)
                            for _ in range(4)]).arrange(DOWN, buff=0.3).move_to(parent)
        children.set_z_index(1)
        p_name = label("Parent section", size=22, color=T.MUTED).next_to(parent, UP, buff=0.2)
        bot = LLM("LLM").move_to(RIGHT * 3.6 + DOWN * 0.4)
        query = label("Question", size=24, color=T.PROGRESS).move_to(LEFT * 0.2 + DOWN * 0.4)

        with self.voiceover("s1"):
            self.show_map("Chunk", done=["Parse"], intro=False)
            self.play(FadeIn(head), FadeIn(parent), FadeIn(p_name), FadeIn(children), FadeIn(bot), run_time=0.8)
            self.until(0.3)  # "search over small, precise chunks"
            self.play(FadeIn(query), run_time=0.4)
            hit = Arrow(query.get_left(), children[2].get_right(), buff=0.15, color=T.PROGRESS, stroke_width=T.STROKE)
            self.play(GrowArrow(hit), children[2].animate.set_fill(T.SUCCESS, opacity=0.6).set_stroke(T.SUCCESS),
                      run_time=0.6)
            self.until(0.6)  # "hand the model its whole parent section"
            self.play(parent.animate.set_stroke(T.SUCCESS, 4), FadeOut(hit), FadeOut(query), run_time=0.5)
            whole = VGroup(parent, children).copy()
            self.play(whole.animate.scale(0.35).move_to(bot.get_left() + LEFT * 0.7), run_time=0.8)
            self.play(FadeOut(whole, target_position=bot.get_center(), scale=0.5), Indicate(bot, color=T.SUCCESS),
                      run_time=0.6)

        plain = chunk_box("The limit is 14 days.", width=5.2, color=T.FAILURE, size=24).move_to(DOWN * 0.2)
        alone = label("Alone: which limit?", size=24, color=T.FAILURE).next_to(plain, DOWN, buff=0.35)
        context = label("2024 refund policy > Returns", size=22, color=T.PROGRESS)
        with self.voiceover("s2"):
            self.clear(run_time=0.5, keep=[head])
            self.play(FadeIn(plain), run_time=0.5)
            self.until(0.22)  # "useless on its own"
            self.play(FadeIn(alone), run_time=0.4)
            self.until(0.5)   # "add one line saying where it came from"
            new = VGroup(context, plain[1].copy()).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
            frame = RoundedRectangle(width=5.6, height=new.height + 0.5, corner_radius=0.08,
                                     stroke_color=T.SUCCESS, stroke_width=2, fill_color=T.PANEL, fill_opacity=1)
            frame.move_to(plain)
            new.move_to(frame).align_to(frame, LEFT).shift(RIGHT * 0.3)
            self.play(ReplacementTransform(plain[0], frame), ReplacementTransform(plain[1], new[1]),
                      FadeOut(alone), run_time=0.7)
            self.play(Write(context), run_time=0.9)
            ctx = VGroup(frame, new)

        results = VGroup(*[chunk_box(t, width=4.6, size=20) for t in
                           ("Shipping times", "Warranty terms", "Pricing plans")]).arrange(DOWN, buff=0.2)
        results.move_to(RIGHT * 3.4 + DOWN * 0.6)
        r_name = label("Search results", size=22, color=T.MUTED).next_to(results, UP, buff=0.25)
        with self.voiceover("s3"):
            self.play(ctx.animate.scale(0.75).move_to(LEFT * 3.4 + DOWN * 0.6), FadeIn(results), FadeIn(r_name),
                      run_time=0.6)
            self.play(ctx.animate.next_to(r_name, DOWN, buff=0.25), results.animate.shift(DOWN * 1.2), run_time=0.8)
            self.play(Indicate(ctx, color=T.SUCCESS), run_time=0.6)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 7. Embeddings ----------

class Embeddings(RagScene):
    def construct(self):
        head = heading("Embeddings")
        t1 = label("refund policy", size=26).move_to(LEFT * 4.2 + UP * 0.8)
        t2 = label("get my money back", size=26).move_to(LEFT * 4.2 + DOWN * 0.4)
        same = label("same meaning?", size=24, color=T.PROGRESS).move_to(LEFT * 4.2 + DOWN * 1.6)

        with self.voiceover("e1"):
            self.show_map("Embed", done=["Parse", "Chunk"])
            self.play(FadeIn(head), FadeIn(t1), FadeIn(t2), run_time=0.6)
            self.play(FadeIn(same), run_time=0.4)

        v1 = Vector(seed=3).move_to(RIGHT * 2.0 + UP * 0.8)
        v2 = Vector(seed=3, noise=0.06).move_to(RIGHT * 2.0 + DOWN * 0.4)
        a1 = Arrow(t1.get_right(), v1.get_left(), buff=0.25, color=T.MUTED, stroke_width=T.STROKE)
        a2 = Arrow(t2.get_right(), v2.get_left(), buff=0.25, color=T.MUTED, stroke_width=T.STROKE)
        model = label("embedding model", size=22, color=T.MUTED).next_to(VGroup(a1, a2), DOWN, buff=0.9)
        with self.voiceover("e2"):
            self.play(FadeOut(same), GrowArrow(a1), GrowArrow(a2), FadeIn(model), run_time=0.7)
            self.until(0.3)  # "long list of numbers, a vector"
            self.play(FadeIn(v1, shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.6)  # "similar meaning get similar vectors"
            self.play(FadeIn(v2, shift=RIGHT * 0.2), run_time=0.5)
            self.play(Indicate(VGroup(v1, v2), color=T.SUCCESS), run_time=0.8)

        plane = NumberPlane(x_range=[-4, 4, 1], y_range=[-2.5, 2.5, 1], x_length=8, y_length=5,
                            background_line_style={"stroke_color": T.MUTED, "stroke_opacity": 0.2},
                            axis_config={"stroke_opacity": 0}).move_to(DOWN * 0.6)
        p = lambda x, y: plane.c2p(x, y)
        refund, money, rack = p(1.6, 1.3), p(2.1, 0.9), p(-2.6, 1.5)
        dots = VGroup(*[Dot(p(x, y), radius=0.06, color=T.MUTED) for x, y in
                        [(-3, -1.5), (-1, -2), (0.5, -1.2), (3.2, -1.8), (-1.8, 0.2), (0.2, 1.9)]])
        d_refund, d_money = Dot(refund, radius=0.1, color=T.SUCCESS), Dot(money, radius=0.1, color=T.SUCCESS)
        d_rack = Dot(rack, radius=0.1, color=T.FAILURE)
        l_refund = label("refund policy", size=20).next_to(d_refund, UP, buff=0.12)
        l_money = label("get my money back", size=20).next_to(d_money, RIGHT, buff=0.15)
        l_rack = label("server rack", size=20).next_to(d_rack, UP, buff=0.12)
        with self.voiceover("e3"):
            self.clear(run_time=0.5, keep=[head])
            self.play(FadeIn(plane), FadeIn(dots), run_time=0.6)
            self.until(0.2)  # "refund policy and get my money back"
            self.play(FadeIn(d_refund, scale=2), FadeIn(l_refund), run_time=0.5)
            self.play(FadeIn(d_money, scale=2), FadeIn(l_money), run_time=0.5)
            self.until(0.8)  # "server rack lands far away"
            self.play(FadeIn(d_rack, scale=2), FadeIn(l_rack), run_time=0.5)

        origin = Dot(p(0, -1.0), radius=0.07, color=T.FG)
        o = origin.get_center()
        r1 = Arrow(o, refund, buff=0, color=T.SUCCESS, stroke_width=T.STROKE)
        r2 = Arrow(o, money, buff=0, color=T.SUCCESS, stroke_width=T.STROKE)
        r3 = Arrow(o, rack, buff=0, color=T.FAILURE, stroke_width=T.STROKE)
        ang = lambda v: np.arctan2(v[1] - o[1], v[0] - o[0])
        small_arc = Arc(radius=0.8, start_angle=ang(money), angle=ang(refund) - ang(money), arc_center=o,
                        color=T.SUCCESS, stroke_width=4)
        big_arc = Arc(radius=0.55, start_angle=ang(refund), angle=ang(rack) - ang(refund), arc_center=o,
                      color=T.FAILURE, stroke_width=4)
        cos = label("cosine similarity = angle", size=24, color=T.FG).to_edge(DOWN, buff=0.35)
        with self.voiceover("e4"):
            self.play(FadeIn(origin), GrowArrow(r1), GrowArrow(r2), GrowArrow(r3), run_time=0.8)
            self.play(FadeIn(cos), run_time=0.4)
            self.until(0.6)  # "the angle between them"
            self.play(Create(small_arc), run_time=0.5)
            self.play(Create(big_arc), run_time=0.5)

        self.clear(keep_map=False)


# ---------- 8. Embedding models ----------

class EmbeddingModels(RagScene):
    def construct(self):
        head = heading("Embedding models")
        bge = ToolCard("BGE-M3", kind="BAAI · open source",
                       pros=["MIT license, runs locally", "100+ languages", "Up to ~8k tokens",
                             "Dense + sparse + multi-vector"],
                       cons=["You host & maintain it", "Needs your hardware"], width=5.9)
        gem = ToolCard("Gemini embedding 2", kind="Google · API",
                       pros=["Managed, very strong", "Text, images, PDFs", "Size 128 to 3072 dims"],
                       cons=["Paid per use", "Data leaves your network", "New model = re-embed all"], width=5.9)
        cards = VGroup(bge, gem).arrange(RIGHT, buff=0.5, aligned_edge=UP).move_to(DOWN * 0.15)
        snippet = CodeSnippet('SentenceTransformer("BAAI/bge-m3").encode(chunks)', size=20).to_edge(DOWN, buff=0.25)

        with self.voiceover("em1"):
            self.show_map("Embed", done=["Parse", "Chunk"], intro=False)
            self.play(FadeIn(head), FadeIn(bge.header), FadeIn(gem.header), run_time=0.8)

        with self.voiceover("em2"):
            for row, at in zip(bge.pro_rows, (0.05, 0.3, 0.45, 0.7)):
                self.until(at)
                self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.4)
            self.until(0.85)
            self.play(FadeIn(snippet, shift=UP * 0.2), run_time=0.5)

        with self.voiceover("em3"):
            self.play(FadeOut(snippet), run_time=0.3)
            for row in bge.con_rows:
                self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.4)

        with self.voiceover("em4"):
            for row, at in zip(gem.pro_rows, (0.05, 0.3, 0.6)):
                self.until(at)
                self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.4)

        with self.voiceover("em5"):
            for row, at in zip(gem.con_rows, (0.05, 0.3, 0.55)):
                self.until(at)
                self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.4)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 9. Vector stores ----------

class VectorStores(RagScene):
    def construct(self):
        head = heading("Vector stores")
        store = Database("Vector store").move_to(DOWN * 0.3)
        specs = [
            ("FAISS", "Meta · library", ["Extremely fast", "Runs on GPUs"], ["DIY saving & filtering"]),
            ("Chroma", "embedded DB", ["Easiest to start", "Metadata filters built in"], ["Not for huge scale"]),
            ("Qdrant / Milvus", "production DB", ["Fast filtering", "Sharding & replication"], ["More to operate"]),
            ("pgvector", "Postgres extension", ["Lives with your data"], ["Slower at huge scale"]),
        ]
        cards = [ToolCard(n, pros=p, cons=c, kind=k, width=6.0, size=20) for n, k, p, c in specs]
        grid = VGroup(*cards).arrange_in_grid(2, 2, buff=(0.4, 0.3)).move_to(DOWN * 0.7)
        for c in cards:  # equal heights look tidier
            c.frame.stretch_to_fit_height(max(x.frame.height for x in cards))
        grid.arrange_in_grid(2, 2, buff=(0.4, 0.3)).move_to(DOWN * 0.7)

        with self.voiceover("v1"):
            self.show_map("Vector store", done=["Parse", "Chunk", "Embed"])
            self.play(FadeIn(head), FadeIn(store), run_time=0.6)

        for seg_id, card in zip(("v2", "v3", "v4", "v5"), cards):
            with self.voiceover(seg_id):
                if seg_id == "v2":
                    self.play(FadeOut(store), run_time=0.3)
                self.play(FadeIn(card.header), run_time=0.4)
                rows = list(card.pro_rows) + list(card.con_rows)
                for i, row in enumerate(rows):
                    self.until(0.25 + 0.6 * i / len(rows))
                    self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.35)

        self.clear(keep_map=False)


# ---------- 10. Indexes ----------

def make_points():
    rng = np.random.RandomState(4)
    centers = np.array([[-4.6, 0.9], [-2.4, 1.0], [-4.3, -1.6], [-1.6, -1.3], [-0.2, 0.6]])
    pts = np.concatenate([c + rng.normal(0, 0.42, (24, 2)) for c in centers])
    pts[:, 0] = np.clip(pts[:, 0], -6.3, 1.0)
    pts[:, 1] = np.clip(pts[:, 1], -2.9, 2.0)
    # A query near the border of clusters 0 and 1; its true nearest neighbor sits just across.
    d = (centers[1] - centers[0]) / np.linalg.norm(centers[1] - centers[0])
    mid = (centers[0] + centers[1]) / 2
    query = mid - 0.15 * d + np.array([0, -0.15])
    nn = mid + 0.12 * d + np.array([0, -0.1])
    pts = pts[np.linalg.norm(pts - query, axis=1) > 0.55]
    pts = np.vstack([pts, nn])
    assign = np.argmin(np.linalg.norm(pts[:, None] - centers[None], axis=2), axis=1)
    return pts, centers, query, len(pts) - 1, assign


CLUSTER_COLORS = ["#6FA8DC", "#8E7CC3", "#4DB6AC", "#B0BEC5", "#C76B98"]


class Indexes(RagScene):
    def construct(self):
        head = heading("Indexes")
        pts, centers, q, nn_i, assign = make_points()
        P = lambda xy: np.array([xy[0], xy[1], 0.0])
        dots = VGroup(*[Dot(P(x), radius=0.06, color=T.NORMAL) for x in pts])
        qdot = Star(n=5, outer_radius=0.17, inner_radius=0.08, stroke_width=0,
                    fill_color=T.PROGRESS, fill_opacity=1).move_to(P(q))
        panel_x = 4.2
        note = lambda t, c=T.FG: label(t, size=24, color=c).move_to([panel_x, 0.6, 0])
        sub = lambda t, c=T.MUTED: label(t, size=22, color=c).move_to([panel_x, -0.1, 0])

        with self.voiceover("i1"):
            self.show_map("Vector store", done=["Parse", "Chunk", "Embed"], intro=False)
            self.play(FadeIn(head), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.01), run_time=1.2)
            caption = note("10,000 vectors", T.MUTED)
            self.play(FadeIn(caption), run_time=0.4)
            self.until(0.75)  # "and one question"
            self.play(FadeIn(qdot, scale=2), run_time=0.5)

        lines = VGroup(*[Line(P(q), P(x), stroke_width=1, color=T.MUTED, stroke_opacity=0.5) for x in pts])
        with self.voiceover("i2"):
            n1, s1 = note("Flat"), sub("check every vector")
            self.play(FadeOut(caption), FadeIn(n1), FadeIn(s1), run_time=0.4)
            self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.02), run_time=2.0)
            self.until(0.6)  # "exact, but slow"
            tags = VGroup(label("exact", size=22, color=T.SUCCESS), label("slow", size=22, color=T.FAILURE))
            tags.arrange(RIGHT, buff=0.4).next_to(s1, DOWN, buff=0.3)
            self.play(FadeIn(tags), run_time=0.4)
            self.play(FadeOut(lines), run_time=0.4)

        # HNSW: a sparse upper layer of long-range links (hubs), then the dense local
        # layer. Greedy search: hop on the hubs first, then drop down and finish locally.
        dist = np.linalg.norm(pts[:, None] - pts[None], axis=2)
        local = np.argsort(dist, axis=1)[:, 1:5]
        core = [int(np.argmin(np.linalg.norm(pts - c, axis=1))) for c in centers]  # one hub per cluster
        hubs = core + [int(x) for x in np.random.RandomState(21).choice(len(pts), 3, replace=False) if x not in core]
        hub_nbrs = {h: [j for j in hubs if j != h] for h in hubs}  # top layer: few nodes, all linked
        edges = VGroup(*[Line(P(pts[i]), P(pts[j]), stroke_width=1, color=T.MUTED, stroke_opacity=0.35)
                         for i in range(len(pts)) for j in local[i] if i < j])
        hub_edges = VGroup(*[Line(P(pts[h]), P(pts[j]), stroke_width=2, color=T.NORMAL, stroke_opacity=0.6)
                             for h in hubs for j in hub_nbrs[h] if h < j])

        def greedy(start, neighbors):
            cur, walk = start, [start]
            while True:
                best = min(neighbors(cur), key=lambda j: dist_q[j])
                if dist_q[best] >= dist_q[cur]:
                    return walk
                cur = int(best)
                walk.append(cur)

        dist_q = np.linalg.norm(pts - q, axis=1)
        entry = max(hubs, key=lambda h: dist_q[h])
        path = greedy(entry, lambda c: hub_nbrs[c])
        path += greedy(path[-1], lambda c: local[c])[1:]
        hops = VGroup(*[Arrow(P(pts[a]), P(pts[b]), buff=0.08, color=T.PROGRESS, stroke_width=4,
                              max_tip_length_to_length_ratio=0.25) for a, b in zip(path, path[1:])])
        with self.voiceover("i3"):
            n2, s2 = note("HNSW"), sub("hop through a graph")
            self.play(FadeOut(n1), FadeOut(s1), FadeOut(tags), FadeIn(n2), FadeIn(s2), run_time=0.4)
            self.play(Create(edges), run_time=0.8)
            self.play(Create(hub_edges), run_time=0.6)
            self.until(0.3)  # "hops from neighbor to neighbor"
            self.play(dots[path[0]].animate.set_color(T.PROGRESS).scale(1.6), run_time=0.3)
            for h, j in zip(hops, path[1:]):
                self.play(GrowArrow(h), dots[j].animate.set_color(T.PROGRESS), run_time=0.45)
            self.play(dots[path[-1]].animate.set_color(T.SUCCESS).scale(1.6), run_time=0.3)
            self.until(0.75)  # "fast and accurate, but memory"
            tags = VGroup(label("fast", size=22, color=T.SUCCESS), label("memory hungry", size=22, color=T.FAILURE))
            tags.arrange(RIGHT, buff=0.4).next_to(s2, DOWN, buff=0.3)
            self.play(FadeIn(tags), run_time=0.4)

        probe = int(np.argmin(np.linalg.norm(centers - q, axis=1)))
        in_probe = [i for i in range(len(pts)) if assign[i] == probe]
        best_in_probe = min(in_probe, key=lambda i: np.linalg.norm(pts[i] - q))
        with self.voiceover("i4"):
            n3, s3 = note("IVF"), sub("search nearby clusters")
            self.play(FadeOut(edges), FadeOut(hub_edges), FadeOut(hops), FadeOut(n2), FadeOut(s2), FadeOut(tags),
                      *[d.animate.set_color(CLUSTER_COLORS[assign[i]]).scale_to_fit_width(0.12)
                        for i, d in enumerate(dots)], FadeIn(n3), FadeIn(s3), run_time=0.8)
            crosses = VGroup(*[label("+", size=36, color=CLUSTER_COLORS[i]).move_to(P(c)) for i, c in enumerate(centers)])
            self.play(FadeIn(crosses), run_time=0.4)
            self.until(0.3)  # "only searches the closest few"
            self.play(*[dots[i].animate.set_opacity(0.15) for i in range(len(pts)) if assign[i] != probe],
                      run_time=0.6)
            self.play(dots[best_in_probe].animate.set_color(T.PROGRESS).scale(1.6), run_time=0.4)
            self.until(0.72)  # "in a cluster you skipped, you miss it"
            self.play(dots[nn_i].animate.set_opacity(1).set_color(T.FAILURE).scale(1.8), run_time=0.5)
            missed = label("missed", size=22, color=T.FAILURE).next_to(dots[nn_i], UP, buff=0.12)
            tags = VGroup(label("fast, lighter", size=22, color=T.SUCCESS), label("can miss", size=22, color=T.FAILURE))
            tags.arrange(RIGHT, buff=0.4).next_to(s3, DOWN, buff=0.3)
            self.play(FadeIn(missed), FadeIn(tags), run_time=0.4)

        snippet = CodeSnippet("index = faiss.IndexHNSWFlat(dim, 32)", size=20).move_to([3.8, -2.6, 0])
        approx = label("Approximate: tiny loss, big speedup", size=22, color=T.PROGRESS).next_to(snippet, UP, buff=0.3)
        with self.voiceover("i5"):
            self.play(FadeIn(approx), run_time=0.5)
            self.play(FadeIn(snippet, shift=UP * 0.2), run_time=0.5)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 11. Hybrid search ----------

def result_list(items, title_text, x, colors=None, width=3.4):
    rows = VGroup(*[chunk_box(t, width=width, size=20) for t in items]).arrange(DOWN, buff=0.18)
    nums = VGroup(*[label(f"{i + 1}", size=20, color=T.MUTED).next_to(r, LEFT, buff=0.2) for i, r in enumerate(rows)])
    head = label(title_text, size=24, color=T.FG).next_to(rows, UP, buff=0.3)
    g = VGroup(head, rows, nums).move_to([x, -0.6, 0])
    if colors:
        for r, c in zip(rows, colors):
            if c:
                r[0].set_stroke(c).set_fill(c, opacity=0.2)
    g.head, g.rows = head, rows
    return g


class HybridSearch(RagScene):
    def construct(self):
        head = heading("Hybrid search")
        q1 = chip('Query: "error E-4012"', T.PROGRESS, size=24).move_to(UP * 1.9 + LEFT * 2.0)

        with self.voiceover("h1"):
            self.show_map("Search", done=["Parse", "Chunk", "Embed", "Vector store"])
            self.play(FadeIn(head), run_time=0.4)
            dense_title = label("Dense: meaning", size=26, color=T.NORMAL).move_to(LEFT * 3.4 + UP * 1.0)
            self.play(FadeIn(dense_title), run_time=0.4)

        R, G = T.FAILURE, T.SUCCESS
        dense1 = result_list(["Error handling guide", "Common errors FAQ", "Logging basics", "E-4012: disk quota"],
                             "Dense: meaning", -3.4, [R, R, R, None])
        with self.voiceover("h2"):
            self.play(FadeIn(q1), run_time=0.4)
            self.play(ReplacementTransform(dense_title, dense1.head), FadeIn(dense1.rows), FadeIn(dense1[2]),
                      run_time=0.8)
            self.until(0.7)  # "doesn't care about exact codes"
            self.play(Indicate(dense1.rows[3], color=T.FAILURE), run_time=0.7)

        bm1 = result_list(["E-4012: disk quota", "Disk quota limits", "Error code table", "Storage FAQ"],
                          "Keyword: BM25", 3.0, [G, None, None, None])
        q2 = chip('Query: "get my money back"', T.PROGRESS, size=24).move_to(q1)
        dense2 = result_list(["Refund policy", "Returns process", "Billing FAQ", "Payment methods"],
                             "Dense: meaning", -3.4, [G, None, None, None])
        bm2 = result_list(["Money transfer limits", "Back up your data", "Get started guide", "Account recovery"],
                          "Keyword: BM25", 3.0, [R, R, R, R])
        with self.voiceover("h3"):
            self.play(FadeIn(bm1), run_time=0.6)
            self.until(0.3)  # "nails the error code"
            self.play(Indicate(bm1.rows[0], color=T.SUCCESS), run_time=0.6)
            self.until(0.5)  # "ask how to get your money back"
            self.play(ReplacementTransform(q1, q2), FadeOut(dense1), FadeOut(bm1), run_time=0.5)
            self.play(FadeIn(bm2), run_time=0.5)
            self.until(0.85)  # "only says refund"
            self.play(FadeIn(dense2), run_time=0.5)

        dense3 = result_list(["Chunk B", "Chunk A", "Chunk D", "Chunk C"], "Dense", -4.6, width=2.0)
        bm3 = result_list(["Chunk A", "Chunk C", "Chunk B", "Chunk E"], "BM25", -1.4, width=2.0)
        fused = result_list(["A  .0325", "B  .0323", "C  .0318", "D  .0159"], "Fused (RRF)", 3.3, width=2.8)
        snippet = CodeSnippet("score[chunk] += 1 / (60 + rank)", size=20).to_edge(DOWN, buff=0.25)
        with self.voiceover("h4"):
            self.play(FadeOut(q2), FadeOut(dense2), FadeOut(bm2), run_time=0.4)
            self.play(FadeIn(dense3), FadeIn(bm3), run_time=0.6)
            self.until(0.3)  # "one over sixty plus its rank"
            self.play(FadeIn(snippet, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)
            merge = Arrow(bm3.rows.get_right(), fused.rows.get_left() + LEFT * 0.35, buff=0.3, color=T.MUTED,
                          stroke_width=T.STROKE)
            self.play(GrowArrow(merge), FadeIn(fused.head), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in fused.rows], lag_ratio=0.3),
                      FadeIn(fused[2]), run_time=1.2)
            self.until(0.85)  # "rank well in both lists rise to the top"
            self.play(*[recolor(r, T.SUCCESS) for r in fused.rows[:2]], run_time=0.5)

        win = label("Hybrid: an easy big win", size=28, color=T.SUCCESS).next_to(fused, UP, buff=0.4)
        with self.voiceover("h5"):
            self.play(FadeIn(win), run_time=0.5)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 12. Query rewriting ----------

class QueryRewrite(RagScene):
    def construct(self):
        head = heading("Query rewriting")
        done = ["Parse", "Chunk", "Embed", "Vector store", "Search"]
        messy = bubble("hey, that thing from the meeting about returns?", color=T.FAILURE, size=22)
        messy.move_to(UP * 0.9)

        with self.voiceover("q1"):
            self.show_map("Rewrite", done=done)
            self.play(FadeIn(head), FadeIn(messy, shift=UP * 0.2), run_time=0.7)

        bot = LLM("LLM").scale(0.8).move_to(LEFT * 4.6 + DOWN * 1.0)
        clean = chip("returns policy, 2024 meeting notes", T.SUCCESS).move_to(RIGHT * 0.6 + DOWN * 1.0)
        variants = VGroup(chip("refund policy"), chip("return window days"), chip("meeting notes: returns"))
        variants.arrange(DOWN, buff=0.25).move_to(RIGHT * 0.2 + DOWN * 1.2)
        db = Database("Index").scale(0.7).move_to(RIGHT * 4.6 + DOWN * 1.0)
        with self.voiceover("q2"):
            self.play(messy.animate.scale(0.8).move_to(LEFT * 3.0 + UP * 0.9), FadeIn(bot), run_time=0.6)
            self.play(send(Arrow(messy.get_bottom(), bot.get_top(), buff=0.1), T.PROGRESS, run_time=0.7))
            self.play(FadeIn(clean, shift=RIGHT * 0.2), run_time=0.5)
            self.until(0.45)  # "a few versions of the question"
            self.play(ReplacementTransform(clean, variants[0]), FadeIn(variants[1:]), FadeIn(db), run_time=0.7)
            arrows = VGroup(*[Arrow(v.get_right(), db.body.get_left(), buff=0.15, color=T.MUTED, stroke_width=3)
                              for v in variants])
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2), run_time=0.8)
            self.until(0.85)  # "That's multi-query"
            mq = label("Multi-query", size=26, color=T.SUCCESS).next_to(variants, UP, buff=0.3)
            self.play(FadeIn(mq), run_time=0.4)

        fake = Document("Hypothetical answer").move_to(RIGHT * 0.2 + DOWN * 1.0)
        fake.page.set_stroke(T.PROGRESS)
        fake_dash = DashedVMobject(fake.page.copy().set_stroke(T.PROGRESS, 3), num_dashes=24)
        hyde = label("HyDE", size=26, color=T.SUCCESS).next_to(fake, UP, buff=0.3)
        with self.voiceover("q3"):
            self.play(FadeOut(variants), FadeOut(arrows), FadeOut(mq), run_time=0.4)
            self.until(0.2)  # "writes a hypothetical answer"
            self.play(Indicate(bot, color=T.PROGRESS), run_time=0.5)
            self.play(FadeIn(fake), FadeIn(fake_dash), FadeIn(hyde), run_time=0.6)
            self.until(0.45)  # "we search with that"
            to_db = Arrow(fake.body.get_right(), db.body.get_left(), buff=0.2, color=T.MUTED, stroke_width=3)
            self.play(GrowArrow(to_db), run_time=0.4)
            self.play(send(to_db, T.SUCCESS, run_time=0.8))

        filters = VGroup(chip("year = 2024", T.PROGRESS), chip("team = billing", T.PROGRESS)).arrange(RIGHT, buff=0.3)
        filters.next_to(db, UP, buff=0.4)
        with self.voiceover("q4"):
            self.play(FadeOut(fake), FadeOut(fake_dash), FadeOut(hyde), FadeOut(to_db), run_time=0.4)
            self.until(0.5)  # "only 2024, only the billing team"
            self.play(FadeIn(filters[0], shift=DOWN * 0.2), run_time=0.4)
            self.play(FadeIn(filters[1], shift=DOWN * 0.2), run_time=0.4)
            self.play(Indicate(db, color=T.PROGRESS), run_time=0.6)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 13. Reranking ----------

class Reranking(RagScene):
    def construct(self):
        head = heading("Reranking")
        done = ["Parse", "Chunk", "Embed", "Vector store", "Rewrite", "Search"]
        rng = np.random.RandomState(2)
        grid = VGroup(*[Rectangle(width=0.42, height=0.24, stroke_width=1, stroke_color=T.MUTED,
                                  fill_color=T.NORMAL, fill_opacity=0.35) for _ in range(50)])
        grid.arrange_in_grid(10, 5, buff=0.08).move_to(LEFT * 3.6 + DOWN * 0.7)
        g_name = label("Top 50: fast search", size=22, color=T.MUTED).next_to(grid, UP, buff=0.25)
        best = sorted(rng.choice(50, 5, replace=False))

        with self.voiceover("r1"):
            self.show_map("Rerank", done=done)
            self.play(FadeIn(head), run_time=0.4)
            self.until(0.3)  # "embedded on its own"
            sep = VGroup(label("question", size=20), Vector(seed=1, size=0.22),
                         label("chunk", size=20), Vector(seed=9, size=0.22)).arrange_in_grid(2, 2, buff=(0.3, 0.2))
            sep.move_to(RIGHT * 2.8 + UP * 0.8)
            sep_name = label("embedded separately", size=22, color=T.MUTED).next_to(sep, DOWN, buff=0.25)
            self.play(FadeIn(sep), FadeIn(sep_name), run_time=0.7)
            self.until(0.7)  # "cast a wide net"
            self.play(LaggedStart(*[FadeIn(c) for c in grid], lag_ratio=0.02), FadeIn(g_name), run_time=1.2)

        cross = Step("Cross-encoder", width=2.8, height=1.0).move_to(RIGHT * 2.8 + DOWN * 1.2)
        pair = VGroup(chip("question", T.PROGRESS, size=20), chip("chunk", T.NORMAL, size=20)).arrange(RIGHT, buff=0.15)
        pair.next_to(cross, UP, buff=0.5)
        score = label("0.92", size=28, color=T.SUCCESS).next_to(cross, DOWN, buff=0.35)
        with self.voiceover("r2"):
            self.play(FadeOut(sep), FadeOut(sep_name), FadeIn(cross), run_time=0.5)
            self.until(0.35)  # "reads the question and each chunk together"
            self.play(FadeIn(pair, shift=DOWN * 0.2), run_time=0.5)
            self.play(pair.animate.scale(0.5).move_to(cross), run_time=0.6)
            self.play(FadeOut(pair), cross.set_state(T.PROGRESS), run_time=0.4)
            self.play(FadeIn(score, shift=DOWN * 0.2), cross.set_state(T.NORMAL), run_time=0.5)

        top5 = VGroup(*[grid[i].copy() for i in best])
        slots = VGroup(*[Rectangle(width=1.4, height=0.42) for _ in range(5)]).arrange(DOWN, buff=0.12)
        slots.move_to(LEFT * 0.2 + DOWN * 0.7)
        t_name = label("Top 5", size=22, color=T.SUCCESS).next_to(slots, UP, buff=0.25)
        with self.voiceover("r3"):
            self.play(FadeOut(score), run_time=0.3)
            self.play(*[grid[i].animate.set_fill(T.SUCCESS, opacity=0.8).set_stroke(T.SUCCESS) for i in best],
                      run_time=0.6)
            self.until(0.55)  # "we keep the best five"
            self.play(*[c.animate.set_fill(T.SUCCESS, opacity=0.8).set_stroke(T.SUCCESS)
                        .stretch_to_fit_width(1.4).stretch_to_fit_height(0.42).move_to(s)
                        for c, s in zip(top5, slots)], FadeIn(t_name), run_time=0.8)
            self.play(grid.animate.set_opacity(0.25), run_time=0.4)
            tag = label("slower, much sharper", size=22, color=T.PROGRESS).next_to(cross, UP, buff=0.4)
            self.play(FadeIn(tag), run_time=0.4)

        tools = VGroup(chip("bge-reranker-v2-m3 · local"), chip("Cohere Rerank · API")).arrange(DOWN, buff=0.25)
        tools.next_to(cross, DOWN, buff=0.4)
        with self.voiceover("r4"):
            self.until(0.15)
            self.play(FadeIn(tools[0], shift=UP * 0.2), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(tools[1], shift=UP * 0.2), run_time=0.4)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 14. Generation ----------

class Generation(RagScene):
    def construct(self):
        head = heading("Generation")
        done = ["Parse", "Chunk", "Embed", "Vector store", "Rewrite", "Search", "Rerank"]
        parts = [("Instructions", T.PROGRESS), ("[1] chunk", T.NORMAL), ("[2] chunk", T.NORMAL),
                 ("[3] chunk", T.NORMAL), ("[4] chunk", T.NORMAL), ("Question", T.PROGRESS)]
        blocks = VGroup(*[chunk_box(t, width=3.0, color=c, size=20) for t, c in parts]).arrange(DOWN, buff=0.12)
        frame = SurroundingRectangle(blocks, buff=0.2, color=T.MUTED, corner_radius=0.12)
        prompt = VGroup(frame, blocks).move_to(LEFT * 3.4 + DOWN * 0.5)
        p_name = label("Prompt", size=22, color=T.MUTED).next_to(frame, UP, buff=0.2)

        with self.voiceover("g1"):
            self.show_map("LLM", done=done)
            self.play(FadeIn(head), Create(frame), FadeIn(p_name), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.2) for b in blocks], lag_ratio=0.3), run_time=1.8)

        rules = VGroup(label("Answer only from sources", size=22), label("Cite chunk IDs", size=22),
                       label("Not there? Say I don't know", size=22)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        rules.move_to(RIGHT * 1.6 + UP * 1.0)
        bot = LLM("LLM").scale(0.8).move_to(RIGHT * 1.0 + DOWN * 1.4)
        answer = bubble("Refunds within 14 days [2][4]", color=T.SUCCESS, size=22).next_to(bot, RIGHT, buff=0.4)
        with self.voiceover("g2"):
            for r, at in zip(rules, (0.05, 0.4, 0.65)):
                self.until(at)
                self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.4)
            to_llm = Arrow(frame.get_right(), bot.get_left(), buff=0.15, color=T.MUTED, stroke_width=T.STROKE)
            self.play(GrowArrow(to_llm), FadeIn(bot), run_time=0.5)
            self.play(send(to_llm, T.NORMAL, run_time=0.6))
            self.play(FadeIn(answer, shift=RIGHT * 0.2), run_time=0.5)

        with self.voiceover("g3"):
            self.play(FadeOut(rules), FadeOut(answer), FadeOut(to_llm), FadeOut(bot), run_time=0.4)
            self.play(prompt.animate.shift(RIGHT * 1.6), p_name.animate.shift(RIGHT * 1.6), run_time=0.5)
            # attention: high at the start and end, low in the middle (drawn beside the prompt)
            top, bottom = frame.get_top()[1], frame.get_bottom()[1]
            x0 = frame.get_left()[0] - 0.3
            curve = ParametricFunction(lambda t: np.array([x0 - 1.6 * (0.25 + 3 * (t - 0.5) ** 2),
                                                           top + (bottom - top) * t, 0]),
                                       t_range=[0, 1], color=T.PROGRESS, stroke_width=4)
            base = Line([x0, top, 0], [x0, bottom, 0], color=T.MUTED, stroke_width=2)
            att = label("attention", size=20, color=T.PROGRESS).next_to(VGroup(curve, base), UP, buff=0.15)
            self.until(0.15)  # "most attention to the start and end"
            self.play(Create(base), Create(curve), FadeIn(att), run_time=1.0)
            mid = label("lost in the middle", size=22, color=T.FAILURE).next_to(frame, RIGHT, buff=0.4)
            self.until(0.45)
            self.play(FadeIn(mid), blocks[3].animate.set_opacity(0.4), run_time=0.5)
            self.until(0.75)  # "strongest chunks go first"
            best = label("best chunk first", size=22, color=T.SUCCESS).next_to(blocks[1], RIGHT, buff=0.6)
            self.play(recolor(blocks[1], T.SUCCESS), FadeIn(best), run_time=0.5)
            self.finish_stage()

        self.clear(keep_map=False)


# ---------- 15. Where it breaks ----------

class WhereItBreaks(RagScene):
    def construct(self):
        m = pipeline_map().scale(0.9).shift(UP * 0.2)
        for s in m.steps.values():
            s.mark(T.SUCCESS)
        head = heading("Where it breaks")

        m.remove(m.lane_top, m.lane_bottom)
        with self.voiceover("w1"):
            self.play(FadeIn(head), FadeIn(m), run_time=0.8)

        fails = [("Parse", "scrambled table", UP), ("Chunk", "cut mid-answer", UP),
                 ("Search", "chunk missed", DOWN), ("Rerank", "dropped it", DOWN),
                 ("LLM", "ignored context", DOWN), ("Vector store", "stale index", UP)]
        tags = VGroup()
        with self.voiceover("w2"):
            for (name, text, side), at in zip(fails, (0.02, 0.16, 0.32, 0.47, 0.62, 0.8)):
                self.until(at)
                step = m.steps[name]
                tag = label(text, size=20, color=T.FAILURE).next_to(step, side, buff=0.18 if side is UP else 0.2)
                tags.add(tag)
                self.play(step.set_state(T.FAILURE), FadeIn(tag), run_time=0.45)

        q = label("Which stage failed?", size=32, color=T.PROGRESS).to_edge(DOWN, buff=0.4)
        with self.voiceover("w3"):
            self.play(Write(q), run_time=0.8)
            self.until(0.65)  # "only if you measure"
            self.play(Indicate(q, color=T.PROGRESS), run_time=0.6)

        self.clear(keep_map=False)


# ---------- 16. Evaluation ----------

def bar(value, name, color=T.NORMAL, height=3.0, width=0.8):
    frame = Rectangle(width=width, height=height, stroke_color=T.MUTED, stroke_width=1.5)
    fill = Rectangle(width=width, height=height * value, stroke_width=0, fill_color=color, fill_opacity=0.85)
    fill.align_to(frame, DOWN)
    val = label(f"{value:.2f}", size=20).next_to(frame, UP, buff=0.1)
    nm = label(name, size=18, color=T.MUTED).next_to(frame, DOWN, buff=0.15)
    g = VGroup(frame, fill, val, nm)
    g.frame, g.fill, g.val = frame, fill, val
    return g


def set_bar(b, value, color):
    """Animation: move a bar to a new value."""
    h = b.frame.height
    new_fill = Rectangle(width=b.frame.width, height=h * value, stroke_width=0,
                         fill_color=color, fill_opacity=0.85).align_to(b.frame, DOWN).move_to(
        [b.frame.get_center()[0], b.frame.get_bottom()[1] + h * value / 2, 0])
    new_val = label(f"{value:.2f}", size=20, color=color).next_to(b.frame, UP, buff=0.1)
    return AnimationGroup(Transform(b.fill, new_fill), Transform(b.val, new_val))


class Evaluation(RagScene):
    def construct(self):
        head = heading("Evaluation")
        cols = ["Question", "Right chunk", "Correct answer"]
        cells = VGroup()
        for r in range(4):
            for c in range(3):
                if r == 0:
                    cells.add(label(cols[c], size=22, color=T.FG))
                else:
                    cells.add(RoundedRectangle(width=2.6, height=0.36, corner_radius=0.06, stroke_width=0,
                                               fill_color=[T.PROGRESS, T.NORMAL, T.SUCCESS][c], fill_opacity=0.35))
        table = cells.arrange_in_grid(4, 3, buff=(0.4, 0.3)).move_to(DOWN * 0.2)
        t_name = label("Golden test set", size=28, color=T.PROGRESS).next_to(table, UP, buff=0.5)

        with self.voiceover("ev1"):
            self.play(FadeIn(head), FadeIn(t_name), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(c) for c in cells], lag_ratio=0.08), run_time=1.8)

        rb = [bar(0.82, "Recall@5"), bar(0.64, "MRR")]
        gb = [bar(0.91, "Faithfulness"), bar(0.87, "Relevance"), bar(0.70, "Ctx precision")]
        r_group = VGroup(*rb).arrange(RIGHT, buff=0.9)
        g_group = VGroup(*gb).arrange(RIGHT, buff=1.1)
        groups = VGroup(r_group, g_group).arrange(RIGHT, buff=1.4).move_to(DOWN * 0.6)
        r_name = label("Retrieval", size=26, color=T.NORMAL).next_to(r_group, UP, buff=0.6)
        g_name = label("Answer", size=26, color=T.NORMAL).next_to(g_group, UP, buff=0.6)
        with self.voiceover("ev2"):
            self.play(FadeOut(t_name), FadeOut(table), run_time=0.5)
            self.play(FadeIn(r_name), run_time=0.3)
            self.until(0.15)  # "Recall at k"
            self.play(FadeIn(rb[0]), run_time=0.5)
            self.until(0.65)  # "MRR"
            self.play(FadeIn(rb[1]), run_time=0.5)

        with self.voiceover("ev3"):
            self.play(FadeIn(g_name), run_time=0.3)
            for b, at in zip(gb, (0.08, 0.4, 0.7)):
                self.until(at)
                self.play(FadeIn(b), run_time=0.5)

        judge = VGroup(chip("Ragas"), chip("LLM as judge")).arrange(RIGHT, buff=0.3).to_edge(DOWN, buff=0.35)
        judge.shift(RIGHT * 2.0)
        with self.voiceover("ev4"):
            self.play(FadeIn(judge, shift=UP * 0.2), run_time=0.5)

        exp = chip("chunk size 512 → 256", T.PROGRESS).next_to(r_name, UP, buff=0.3)
        exp2 = chip("chunk size 256 → 128", T.PROGRESS).move_to(exp)
        with self.voiceover("ev5"):
            self.play(FadeIn(exp), run_time=0.4)
            self.until(0.3)  # "watch recall go up"
            self.play(set_bar(rb[0], 0.88, T.SUCCESS), run_time=0.7)
            self.until(0.45)  # "or down"
            self.play(ReplacementTransform(exp, exp2), run_time=0.4)
            self.play(set_bar(rb[0], 0.71, T.FAILURE), run_time=0.7)
            rule = label("Test every change", size=28, color=T.PROGRESS).next_to(g_name, UP, buff=0.3)
            self.until(0.7)
            self.play(Write(rule), run_time=0.6)

        self.clear(keep_map=False)


# ---------- 17. Production ----------

def lock_icon(color=T.PROGRESS):
    body = RoundedRectangle(width=0.36, height=0.28, corner_radius=0.05, stroke_color=color, stroke_width=3,
                            fill_color=color, fill_opacity=0.3)
    shackle = Arc(radius=0.12, start_angle=0, angle=PI, color=color, stroke_width=3).next_to(body, UP, buff=0)
    return VGroup(body, shackle)


class Production(RagScene):
    def construct(self):
        m = pipeline_map().scale(0.8).shift(UP * 0.3)
        for s in m.steps.values():
            s.mark(T.SUCCESS)
        head = heading("Production-ready")

        with self.voiceover("pr1"):
            self.play(FadeIn(head), FadeIn(m), run_time=0.8)

        def badge(text, target, side, extra=None):
            b = chip(text, T.PROGRESS, size=20)
            content = VGroup(extra, b).arrange(RIGHT, buff=0.15) if extra else b
            content.next_to(target, side, buff=0.25)
            return content

        acl = badge("Access control", m.steps["Search"], DOWN, lock_icon())
        reindex = badge("Incremental re-index", m.steps["Docs"], UP)
        with self.voiceover("pr2"):
            self.play(FadeOut(m.lane_top), FadeOut(m.lane_bottom), run_time=0.3)
            self.until(0.05)
            self.play(FadeIn(acl, shift=UP * 0.2), Indicate(m.steps["Search"], color=T.PROGRESS), run_time=0.7)
            self.until(0.55)  # "incremental indexing"
            self.play(FadeIn(reindex, shift=DOWN * 0.2), Indicate(m.steps["Docs"], color=T.PROGRESS), run_time=0.7)
            self.play(Succession(*[send(a, T.PROGRESS, run_time=0.35) for a in m.top_arrows]))

        cache = Cache("Cache").scale(0.6).next_to(m.steps["Question"], DOWN, buff=0.3)
        guard = badge("Injection guard", m.steps["LLM"], DOWN)
        evil = label('"ignore your rules"', size=20, color=T.FAILURE).next_to(guard, DOWN, buff=0.2)
        with self.voiceover("pr3"):
            self.play(FadeIn(cache), run_time=0.5)
            self.play(cache.flash(hit=True), run_time=0.7)
            self.until(0.4)  # "treat retrieved text as untrusted"
            self.play(FadeIn(evil), run_time=0.4)
            self.until(0.75)  # "guard against prompt injection"
            self.play(FadeIn(guard, shift=UP * 0.2), evil.animate.set_opacity(0.35), run_time=0.6)

        feedback = CurvedArrow(m.steps["Answer"].get_bottom() + DOWN * 0.1, m.steps["Question"].get_bottom() + DOWN * 0.1,
                               angle=-TAU / 5, color=T.SUCCESS, stroke_width=3)
        fb_label = label("logs + feedback → next test set", size=22, color=T.SUCCESS)
        with self.voiceover("pr4"):
            self.play(FadeOut(evil), FadeOut(cache), FadeOut(acl), FadeOut(guard), FadeOut(reindex), run_time=0.4)
            self.play(Create(feedback), run_time=1.0)
            fb_label.next_to(feedback, DOWN, buff=0.1)
            self.play(FadeIn(fb_label), run_time=0.5)

        self.clear(keep_map=False)


# ---------- 18. When not ----------

class WhenNot(RagScene):
    def construct(self):
        head = heading("When NOT to use RAG")
        rows = [("Docs fit in the context window", "paste them in"),
                ("Need a new style or skill", "fine-tune"),
                ("Numbers in a database", "text-to-SQL")]
        lines = VGroup()
        for problem, fix in rows:
            lines.add(VGroup(label(problem, size=28), label("→", size=28, color=T.MUTED),
                             label(fix, size=28, color=T.SUCCESS)).arrange(RIGHT, buff=0.4))
        lines.arrange(DOWN, aligned_edge=LEFT, buff=0.7).move_to(DOWN * 0.2)

        with self.voiceover("n1"):
            self.play(FadeIn(head), run_time=0.6)

        with self.voiceover("n2"):
            for line, at in zip(lines, (0.02, 0.4, 0.68)):
                self.until(at)
                self.play(FadeIn(line, shift=RIGHT * 0.2), run_time=0.5)

        self.clear(keep_map=False)


# ---------- 19. Recap ----------

class Recap(RagScene):
    def construct(self):
        m = pipeline_map().shift(DOWN * 0.2)
        evalb = chip("Evaluate", T.PROGRESS, size=22).next_to(m, DOWN, buff=0.3).align_to(m, RIGHT)
        order = [("Parse", 0.08), ("Chunk", 0.17), ("Embed", 0.35), ("Vector store", 0.4), ("Docs", 0.4),
                 ("Search", 0.48), ("Rewrite", 0.48), ("Rerank", 0.66), ("LLM", 0.72), ("Question", 0.72)]

        with self.voiceover("x1"):
            self.play(FadeIn(m), run_time=0.8)
            for name, at in order:
                self.until(at)
                self.play(m.steps[name].set_state(T.SUCCESS), run_time=0.3)
            self.until(0.88)  # "measure everything"
            self.play(FadeIn(evalb, shift=UP * 0.2), run_time=0.5)

        closing = label("Retrieve first. Then generate.", size=36, color=T.FG).to_edge(UP, buff=0.5)
        with self.voiceover("x2"):
            self.play(Write(closing), run_time=0.8)
            self.play(Succession(*[send(a, T.SUCCESS, run_time=0.35) for a in m.bottom_arrows]))
            self.play(m.steps["Answer"].set_state(T.SUCCESS), run_time=0.4)
        self.wait(1.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
