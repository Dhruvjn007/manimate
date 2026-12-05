"""System Design Playlist #29: Design YouTube/Hotstar streaming (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Database, Queue, CDN, Step, send, label, heading, text_panel
from common.reel import Reel, Meter, crowd, varrow, big_text, tag

T.apply(vertical=True)

QUALS = [("1080p", T.SUCCESS), ("720p", T.NORMAL), ("480p", T.PROGRESS), ("240p", T.FAILURE)]


def seg(color, w=0.42):
    return Rectangle(width=w, height=0.32, stroke_color=color, stroke_width=1.5, fill_color=color, fill_opacity=0.45)


class Hook(Reel):
    def construct(self):
        up = tag("500 hours uploaded / minute", T.PROGRESS, 28).move_to(UP * 4.0)
        mob = crowd(96, 16, T.NORMAL, r=0.06, buff=0.1).move_to(UP * 2.5)
        play = Triangle(fill_color=T.FAILURE, fill_opacity=1, stroke_width=0).rotate(-PI / 2).scale(0.5).move_to(UP * 0.8)
        with self.voiceover("h1"):
            self.play(FadeIn(up), run_time=0.5)
            self.until(0.35)  # "crores press play"
            self.play(FadeIn(mob, lag_ratio=0.01), FadeIn(play, scale=0.5), run_time=1.0)
            self.until(0.75)
            q = big_text("Let's design it", T.SUCCESS, 36).move_to(DOWN * 0.8)
            self.play(Write(q), run_time=0.6)
        self.clear()


class Upload(Reel):
    def construct(self):
        creator = Client("Creator").scale(0.75).move_to(UP * 4.3 + LEFT * 2.3)
        creator.label_side(DOWN, buff=0.08)
        store = Database(None).scale(0.6).move_to(UP * 4.3 + RIGHT * 0.3)
        store.name_label = label("Object storage", size=22).next_to(store.body, RIGHT, buff=0.15)
        store.add(store.name_label)
        a = Arrow(creator.body.get_right(), store.body.get_left(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE)
        with self.voiceover("u1"):
            self.play(FadeIn(creator), FadeIn(store), GrowArrow(a), run_time=0.6)
            self.until(0.3)  # "in chunks"
            for i in range(4):
                lost = 0.6 if i == 2 else None
                self.play(send(a, T.PROGRESS, run_time=0.5, lost_at=lost), run_time=0.5)
            self.play(send(a, T.PROGRESS, run_time=0.5), run_time=0.5)
            retry = label("only that chunk retries", size=20, color=T.PROGRESS).next_to(a, DOWN, buff=0.1)
            self.play(FadeIn(retry), run_time=0.3)

        q = Queue(5, None).scale(0.9).move_to(UP * 2.9 + LEFT * 1.6)
        q_l = label("queue", size=20, color=T.MUTED).next_to(q, UP, buff=0.05)
        workers = VGroup(*[Step("Transcoder", width=1.9, height=0.55, size=20, color=T.PROGRESS) for _ in range(3)])
        workers.arrange(DOWN, buff=0.12).move_to(UP * 2.6 + RIGHT * 1.9)
        rows = VGroup()
        for name, col in QUALS:
            r = VGroup(label(name, size=22, color=col), *[seg(col) for _ in range(6)])
            r[1:].arrange(RIGHT, buff=0.05)
            r.arrange(RIGHT, buff=0.25)
            rows.add(r)
        rows.arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to(UP * 0.4)
        with self.voiceover("t1"):
            self.play(FadeOut(retry), FadeIn(workers[0]), run_time=0.5)
            self.until(0.35)  # "many versions"
            for r in rows:
                self.play(FadeIn(r[0]), FadeIn(r[1:], lag_ratio=0.1), run_time=0.5)
        with self.voiceover("t2"):
            self.play(Indicate(rows[0][1:], color=T.SUCCESS), run_time=0.6)
            self.until(0.4)  # "a queue spreads it"
            self.play(FadeIn(q), FadeIn(q_l), FadeIn(workers[1:]), run_time=0.6)
            self.play(Succession(*[q.push(T.PROGRESS) for _ in range(4)]), run_time=0.8)
            self.play(*[w.set_state(T.PROGRESS) for w in workers], q.pop(), q.pop(), run_time=0.6)

        edges = VGroup(*[CDN(None).scale(0.55) for _ in range(4)]).arrange(RIGHT, buff=0.6).move_to(DOWN * 1.3)
        e_l = label("CDN edges", size=22, color=T.MUTED).next_to(edges, LEFT, buff=0.15)
        if e_l.get_left()[0] < -3.6:
            e_l.next_to(edges, UP, buff=0.05)
        with self.voiceover("c1"):
            self.play(FadeIn(edges), FadeIn(e_l), run_time=0.5)
            pieces = [r[1:][j].copy() for r in rows for j in (0, 3)]
            self.play(*[p.animate.scale(0.6).move_to(edges[k % 4]) for k, p in enumerate(pieces)], run_time=1.0)
            self.play(*[FadeOut(p) for p in pieces], *[Indicate(e) for e in edges], run_time=0.5)
        self.clear()


class Play(Reel):
    def construct(self):
        manifest = text_panel([("manifest.m3u8", T.PROGRESS), ("1080p: seg1, seg2, seg3...", T.SUCCESS),
                               ("480p:  seg1, seg2, seg3...", T.PROGRESS)], mono=True, size=20, width=6.0)
        manifest.move_to(UP * 3.7)
        with self.voiceover("p1"):
            self.play(FadeIn(manifest), run_time=0.7)
            self.until(0.55)
            self.play(Indicate(manifest[1][1]), Indicate(manifest[1][2]), run_time=0.8)

        edge = CDN(None).scale(0.8).move_to(UP * 1.5 + LEFT * 2.4)
        edge.name_label = label("nearest edge", size=22).next_to(edge.body, DOWN, buff=0.1)
        edge.add(edge.name_label)
        player = RoundedRectangle(width=3.2, height=1.8, corner_radius=0.15, stroke_color=T.NORMAL,
                                  stroke_width=T.STROKE, fill_color=T.PANEL, fill_opacity=1).move_to(UP * 1.5 + RIGHT * 1.2)
        buf = VGroup(*[seg(T.SUCCESS, 0.35) for _ in range(6)]).arrange(RIGHT, buff=0.04).next_to(player, DOWN, buff=0.15)
        buf_l = label("buffer", size=20, color=T.MUTED).next_to(buf, LEFT, buff=0.1)
        for b in buf:
            b.set_opacity(0.1)
        a = Arrow(edge.body.get_right(), player.get_left(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE)
        with self.voiceover("p2"):
            self.play(FadeIn(edge), FadeIn(player), GrowArrow(a), FadeIn(buf), FadeIn(buf_l), run_time=0.7)
            for i in range(4):
                self.play(send(a, T.SUCCESS, run_time=0.45), buf[i].animate.set_fill(opacity=0.5).set_stroke(opacity=1),
                          run_time=0.45)

        net = Meter("Network", width=2.6, frac=0.9).move_to(DOWN * 0.6 + RIGHT * 0.5)
        q = tag("1080p", T.SUCCESS, 26).move_to(player)
        with self.voiceover("a1"):
            self.play(FadeIn(net), FadeIn(q), run_time=0.4)
            self.until(0.15)
            self.play(net.set(0.25), run_time=0.7)
            q2 = tag("480p · still playing", T.PROGRESS, 24).move_to(player)
            self.play(send(a, T.PROGRESS, run_time=0.5), buf[4].animate.set_fill(T.PROGRESS, opacity=0.5)
                      .set_stroke(T.PROGRESS, opacity=1), ReplacementTransform(q, q2), run_time=0.7)
            self.until(0.7)
            abr = tag("Adaptive bitrate", T.PROGRESS, 28).move_to(DOWN * 1.5)
            self.play(FadeIn(abr), run_time=0.4)
        self.clear()


class Live(Reel):
    def construct(self):
        h = heading("Live: same idea, real time")
        cam = tag("Stadium camera", T.FAILURE, 26).move_to(UP * 3.9)
        segs = VGroup(*[seg(T.FAILURE, 0.5) for _ in range(6)]).arrange(RIGHT, buff=0.08).move_to(UP * 2.8)
        edges = VGroup(*[CDN(None).scale(0.55) for _ in range(4)]).arrange(RIGHT, buff=0.6).move_to(UP * 1.4)
        with self.voiceover("l1"):
            self.play(Write(h), FadeIn(cam), FadeIn(edges), run_time=0.7)
            for s_ in segs:
                self.play(FadeIn(s_, shift=RIGHT * 0.2), run_time=0.25)
            secs = label("seconds behind live", size=22, color=T.FAILURE).next_to(edges, DOWN, buff=0.15)
            self.play(FadeIn(secs), run_time=0.4)
        svcs = VGroup(*[Step(n, width=1.6, height=0.6, size=22) for n in ("Views", "Likes", "Comments", "Recs")])
        svcs.arrange_in_grid(rows=2, cols=2, buff=(0.3, 0.25)).move_to(DOWN * 0.7)
        with self.voiceover("m1"):
            self.play(FadeOut(secs), LaggedStart(*[FadeIn(s_, shift=UP * 0.2) for s_ in svcs], lag_ratio=0.2),
                      run_time=1.0)
            dbs = VGroup(*[Database(None).scale(0.3).next_to(s_, RIGHT, buff=0.08) for s_ in svcs])
            self.play(FadeIn(dbs), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Chunked upload", T.NORMAL), ("Parallel transcoding", T.PROGRESS),
                          ("Segments on CDNs + manifest", T.SUCCESS), ("Adaptive bitrate", T.MUTED)],
                   "Design UPI", 30)
