"""AI/ML Playlist #33: Object detection basics with YOLO (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, series_badge

T.apply(vertical=True)

SCENE_C = UP * 2.4
W, H = 6.6, 4.4


def street():
    frame = Rectangle(width=W, height=H, stroke_color=T.MUTED, stroke_width=2, fill_color="#141A28", fill_opacity=1)
    frame.move_to(SCENE_C)
    road = Rectangle(width=W, height=1.6, stroke_width=0, fill_color="#232B3D", fill_opacity=1).move_to(SCENE_C + DOWN * 0.9)
    lane = DashedLine(SCENE_C + LEFT * 3.2 + DOWN * 0.9, SCENE_C + RIGHT * 3.2 + DOWN * 0.9, color=T.MUTED, stroke_width=2)

    def vehicle(w, h, c, at):
        body = RoundedRectangle(width=w, height=h, corner_radius=0.08, stroke_color=c, stroke_width=2, fill_color=c,
                                fill_opacity=0.5).move_to(at)
        wheels = VGroup(*[Circle(radius=0.08, color=T.FG, fill_opacity=1).move_to(body.get_bottom() + RIGHT * dx)
                          for dx in (-w / 3, w / 3)])
        return VGroup(body, wheels)
    car = vehicle(1.5, 0.6, T.NORMAL, SCENE_C + LEFT * 1.8 + DOWN * 0.6)
    auto = vehicle(0.9, 0.7, T.PROGRESS, SCENE_C + RIGHT * 0.4 + DOWN * 1.2)
    bike = vehicle(0.6, 0.35, T.SUCCESS, SCENE_C + RIGHT * 2.3 + DOWN * 0.55)
    return VGroup(frame, road, lane), VGroup(car, auto, bike)


def box_for(obj, name, conf, color):
    r = SurroundingRectangle(obj, color=color, buff=0.08, stroke_width=3)
    t = label(f"{name} {conf}", size=18, color=T.BG)
    bg = Rectangle(width=t.width + 0.12, height=t.height + 0.08, stroke_width=0, fill_color=color, fill_opacity=1)
    tg = VGroup(bg, t.move_to(bg)).next_to(r, UP, buff=0, aligned_edge=LEFT)
    return VGroup(r, tg)


class Hook(MLReel):
    def construct(self):
        badge = series_badge(33).move_to(UP * 4.9)
        bg, vs = street()
        boxes = VGroup(box_for(vs[0], "car", "0.96", T.NORMAL), box_for(vs[1], "auto", "0.91", T.PROGRESS),
                       box_for(vs[2], "bike", "0.88", T.SUCCESS))
        with self.voiceover("h1"):
            self.play(FadeIn(badge), FadeIn(bg), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(v, shift=RIGHT * 0.3) for v in vs], lag_ratio=0.2), run_time=0.9)
            self.until(0.55)
            self.play(LaggedStart(*[Create(b) for b in boxes], lag_ratio=0.3), run_time=1.2)
        with self.voiceover("h2"):
            t = big_text("Object detection", T.SUCCESS, 42).move_to(DOWN * 0.3)
            self.play(Write(t), run_time=0.6)
        self.clear()


class Detect(MLReel):
    def construct(self):
        h = heading("Detection output")
        cls = VGroup(label("classification:", size=26, color=T.MUTED), tag("\"car\"", T.NORMAL, 26)).arrange(RIGHT, buff=0.25)
        cls.move_to(UP * 4.0)
        det = VGroup(label("detection:", size=26, color=T.MUTED),
                     mono_tag("car  x=210 y=300 w=150 h=60  0.96", T.NORMAL, 20),
                     mono_tag("auto x=380 y=360 w=90  h=70  0.91", T.PROGRESS, 20),
                     mono_tag("bike x=560 y=290 w=60  h=35  0.88", T.SUCCESS, 20)).arrange(DOWN, buff=0.15)
        det.move_to(UP * 2.2)
        with self.voiceover("d1"):
            self.play(Write(h), FadeIn(cls), run_time=0.6)
            self.until(0.25)
            self.play(FadeIn(det[0]), LaggedStart(*[FadeIn(d, shift=UP * 0.1) for d in det[1:]], lag_ratio=0.3),
                      run_time=1.2)
        win = Square(0.9, stroke_color=T.FAILURE, stroke_width=3).move_to(UP * 0.2 + LEFT * 3.0)
        with self.voiceover("d2"):
            self.play(FadeOut(det), FadeOut(cls), run_time=0.3)
            area = Rectangle(width=6.8, height=1.6, stroke_color=T.MUTED, stroke_width=1.5).move_to(UP * 0.2)
            self.play(Create(area), Create(win), run_time=0.4)
            for _ in range(2):
                self.play(win.animate.shift(RIGHT * 5.8), run_time=0.6, rate_func=linear)
                self.play(win.animate.shift(LEFT * 5.8).scale(1.3), run_time=0.2)
            slow = tag("thousands of runs: too slow", T.FAILURE, 26).move_to(DOWN * 1.2)
            self.play(FadeIn(slow), run_time=0.4)
        self.clear()


class YOLO(MLReel):
    def construct(self):
        bg, vs = street()
        title = big_text("You Only Look Once", T.SUCCESS, 30).move_to(UP * 4.95)
        grid = VGroup()
        n = 5
        for i in range(1, n):
            grid.add(Line(bg[0].get_corner(UL) + RIGHT * W * i / n, bg[0].get_corner(DL) + RIGHT * W * i / n,
                          color=T.FG, stroke_width=1, stroke_opacity=0.4))
            grid.add(Line(bg[0].get_corner(UL) + DOWN * H * i / n, bg[0].get_corner(UR) + DOWN * H * i / n,
                          color=T.FG, stroke_width=1, stroke_opacity=0.4))
        self.add(bg, vs)
        with self.voiceover("y1"):
            self.play(FadeIn(title), run_time=0.5)
            self.until(0.5)
            self.play(Create(grid), run_time=0.8)
        with self.voiceover("y2"):
            cellw, cellh = W / n, H / n
            c = vs[0][0].get_center()
            col = int((c[0] - bg[0].get_left()[0]) // cellw)
            row = int((bg[0].get_top()[1] - c[1]) // cellh)
            cell = Rectangle(width=cellw, height=cellh, stroke_color=T.PROGRESS, stroke_width=4, fill_color=T.PROGRESS,
                             fill_opacity=0.15)
            cell.move_to(bg[0].get_corner(UL) + RIGHT * (col + 0.5) * cellw + DOWN * (row + 0.5) * cellh)
            dot = Dot(c, radius=0.07, color=T.PROGRESS)
            self.play(FadeIn(cell), FadeIn(dot), run_time=0.5)
            preds = VGroup(*[SurroundingRectangle(vs[0], color=T.NORMAL, buff=b, stroke_width=2) for b in (0.05, 0.15, 0.3)])
            self.play(Create(preds), run_time=0.6)
            p = VGroup(tag("boxes", T.NORMAL, 22), tag("confidence", T.PROGRESS, 22), tag("class probs", T.SUCCESS, 22))
            p.arrange(RIGHT, buff=0.2).move_to(DOWN * 0.3)
            self.play(FadeIn(p), run_time=0.4)
            self.until(0.65)
            one = tag("one forward pass → real time", T.SUCCESS, 26).move_to(DOWN * 1.2)
            self.play(FadeIn(one), run_time=0.4)
        self.clear()


class NMS(MLReel):
    def construct(self):
        h = heading("Cleaning up duplicates")
        a = Rectangle(width=2.2, height=1.6, stroke_color=T.NORMAL, stroke_width=4, fill_color=T.NORMAL, fill_opacity=0.15)
        b = Rectangle(width=2.2, height=1.6, stroke_color=T.PROGRESS, stroke_width=4, fill_color=T.PROGRESS, fill_opacity=0.15)
        a.move_to(UP * 3.0 + LEFT * 0.5)
        b.move_to(UP * 2.6 + RIGHT * 0.5)
        inter = Intersection(a, b, color=T.SUCCESS, fill_opacity=0.5, stroke_width=0)
        f = Text("IoU = overlap / union", font=T.FONT, font_size=32, color=T.SUCCESS).move_to(UP * 1.0)
        with self.voiceover("n1"):
            self.play(Write(h), Create(a), Create(b), run_time=0.7)
            self.until(0.35)
            self.play(FadeIn(inter), run_time=0.5)
            self.play(Write(f), run_time=0.8)
        self.clear(run_time=0.4)
        bg, vs = street()
        car = vs[0]
        boxes = VGroup(*[SurroundingRectangle(car, color=T.NORMAL, buff=b, stroke_width=3).shift(RIGHT * dx + UP * dy)
                         for b, dx, dy in ((0.08, 0, 0), (0.18, 0.1, 0.05), (0.12, -0.12, 0.04), (0.25, 0.05, -0.05))])
        confs = VGroup(*[label(c, size=18, color=T.NORMAL).next_to(bx, UP, buff=0.03).shift(RIGHT * 0.45 * i)
                         for i, (c, bx) in enumerate(zip(("0.96", "0.81", "0.77", "0.62"), boxes))])
        with self.voiceover("n2"):
            self.play(FadeIn(bg), FadeIn(vs), Create(boxes), FadeIn(confs), run_time=0.8)
            self.play(boxes[0].animate.set_stroke(T.SUCCESS, width=5), confs[0].animate.set_color(T.SUCCESS), run_time=0.4)
            self.until(0.4)
            self.play(*[FadeOut(boxes[i]) for i in (1, 2, 3)], *[FadeOut(confs[i]) for i in (1, 2, 3)], run_time=0.6)
            t = tag("one box per object", T.SUCCESS, 26).move_to(DOWN * 0.3)
            self.play(FadeIn(t), run_time=0.4)
        self.clear()


class Versions(MLReel):
    def construct(self):
        h = heading("YOLO today")
        tl = VGroup(*[tag(t, T.NORMAL, 24) for t in ("v1 · 2016", "v3", "v5", "v8", "v11")]).arrange(RIGHT, buff=0.15)
        tl.move_to(UP * 3.8)
        code = VGroup(mono_tag("from ultralytics import YOLO", T.SUCCESS, 22), mono_tag('model = YOLO("yolo11n.pt")', T.SUCCESS, 22),
                      mono_tag('model("junction.jpg")', T.SUCCESS, 22)).arrange(DOWN, buff=0.15).move_to(UP * 2.0)
        with self.voiceover("v1"):
            self.play(Write(h), LaggedStart(*[FadeIn(t, shift=RIGHT * 0.2) for t in tl], lag_ratio=0.2), run_time=1.0)
            self.until(0.5)
            self.play(LaggedStart(*[FadeIn(c) for c in code], lag_ratio=0.3), run_time=0.9)
            dev = tag("laptop · phone", T.PROGRESS, 24).move_to(UP * 0.6)
            self.play(FadeIn(dev), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Detection = boxes + labels", T.NORMAL), ("YOLO: one pass over a grid", T.SUCCESS),
                          ("IoU measures overlap", T.PROGRESS), ("NMS removes duplicates", T.FAILURE)],
                   "o2", "Two cars overlap heavily in a photo.\nWhat could NMS get wrong?",
                   "Image segmentation with U-Net", 34)
