"""Backend Dev Playlist #09: gRPC and Protocol Buffers (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Step, CodeBlock, send, label, heading, text_panel
from common.reel import Reel, Meter, big_text, tag, mono_tag

T.apply(vertical=True)


def link(a, b, color=T.MUTED):
    return Arrow(a.get_right(), b.get_left(), buff=0.12, color=color, stroke_width=T.STROKE,
                 max_tip_length_to_length_ratio=0.12)


class Hook(Reel):
    def construct(self):
        o = Step("Order svc", width=2.4, height=0.85, size=26).move_to(UP * 3.6 + LEFT * 2.2)
        p = Step("Payment svc", width=2.4, height=0.85, size=26).move_to(UP * 3.6 + RIGHT * 2.2)
        a = link(o, p)
        js = label("JSON over HTTP", size=24, color=T.MUTED).move_to(UP * 2.85)
        cpu = Meter("CPU", width=3.6).move_to(UP * 1.9 + RIGHT * 0.4)
        with self.voiceover("h1"):
            self.play(FadeIn(o), FadeIn(p), GrowArrow(a), run_time=0.6)
            self.until(0.3)
            self.play(LaggedStart(*[send(a, T.PROGRESS, 0.6) for _ in range(8)], lag_ratio=0.25), FadeIn(js),
                      run_time=2.2)
        typo = text_panel([('{"order_id": "o42",', T.FG), (' "amonut": 49900}', T.FAILURE)], T.FAILURE, mono=True,
                          size=26).move_to(UP * 0.3)
        prod = tag("caught in production", T.FAILURE, 28).move_to(DOWN * 1.2)
        with self.voiceover("h2"):
            self.play(FadeIn(cpu), run_time=0.3)
            self.play(cpu.set(0.85), LaggedStart(*[send(a, T.PROGRESS, 0.6) for _ in range(5)], lag_ratio=0.3),
                      run_time=1.8)
            self.until(0.55)
            self.play(FadeIn(typo), run_time=0.5)
            self.play(Indicate(typo[1][1], color=T.FAILURE), FadeIn(prod), run_time=0.8)
        self.clear()


class Proto(Reel):
    def construct(self):
        h = heading("The contract: .proto")
        code = CodeBlock('syntax = "proto3";\n'
                         'message PayRequest {\n'
                         '  string order_id = 1;\n'
                         '  int64 amount_paise = 2;\n'
                         '  string method = 3;\n'
                         '}\n'
                         'message PayReply { bool ok = 1; }\n'
                         'service Payments {\n'
                         '  rpc Charge(PayRequest)\n'
                         '      returns (PayReply);\n'
                         '}', language="protobuf", filename="payments.proto", size=26, max_width=7.4)
        code.move_to(UP * 1.8)
        L = code.lines
        with self.voiceover("p1"):
            self.play(Write(h), FadeIn(code.block[0]), FadeIn(code.tab), FadeIn(L[0]), run_time=0.6)
            self.until(0.3)
            self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.1) for l in L[1:6]], lag_ratio=0.3), run_time=2.0)
        nums = tag("only numbers go on the wire", T.PROGRESS, 26).move_to(DOWN * 1.3)
        with self.voiceover("p2"):
            m = code.mark(2, 4)
            self.play(Create(m), run_time=0.5)
            self.until(0.4)
            self.play(FadeIn(nums, shift=UP * 0.2), run_time=0.5)
        with self.voiceover("p3"):
            self.play(FadeOut(m), FadeOut(nums), run_time=0.3)
            self.play(LaggedStart(*[FadeIn(l, shift=RIGHT * 0.1) for l in L[6:]], lag_ratio=0.25), run_time=1.5)
            m2 = code.mark(8, 9, color=T.SUCCESS)
            self.play(Create(m2), run_time=0.5)
        self.clear()


class Codegen(Reel):
    def construct(self):
        h = heading("Generated code")
        f = mono_tag("payments.proto", T.NORMAL, 26).move_to(UP * 3.9)
        pc = Step("protoc", width=2.0, height=0.8, size=26, color=T.PROGRESS).move_to(UP * 2.7)
        a = Arrow(f.get_bottom(), pc.get_top(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.3)
        outs = VGroup(*[tag(t, T.SUCCESS, 24) for t in ("Go stub", "Python stub", "Java stub")]).arrange(RIGHT, buff=0.3)
        outs.move_to(UP * 1.3)
        arrows = VGroup(*[Arrow(pc.get_bottom(), o.get_top(), buff=0.1, color=T.MUTED, stroke_width=T.STROKE,
                                max_tip_length_to_length_ratio=0.25) for o in outs])
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(f), run_time=0.5)
            self.until(0.15)
            self.play(GrowArrow(a), FadeIn(pc), run_time=0.6)
            self.until(0.45)
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(ar), FadeIn(o)) for ar, o in zip(arrows, outs)],
                                  lag_ratio=0.3), run_time=1.4)
        call = CodeBlock('reply = payments.Charge(\n    PayRequest(order_id="o42",\n'
                         '               amount_paise=49900))', language="python", filename="order_service.py",
                         size=24).move_to(DOWN * 0.3)
        err = tag("typo = compile error", T.SUCCESS, 26).move_to(DOWN * 1.65)
        with self.voiceover("g2"):
            self.play(FadeIn(call, shift=UP * 0.2), run_time=0.6)
            self.until(0.55)
            self.play(FadeIn(err, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Binary(Reel):
    def construct(self):
        h = heading("Text vs binary")
        js = CodeBlock('{"order_id": "o42",\n "amount_paise": 49900,\n "method": "upi"}', language="json",
                       filename="JSON", size=26).move_to(UP * 3.0)
        jb = Rectangle(width=6.0, height=0.45, stroke_width=0, fill_color=T.PROGRESS, fill_opacity=0.8)
        jl = label("JSON ~60 bytes", size=24, color=T.PROGRESS)
        jrow = VGroup(jb, jl).arrange(DOWN, buff=0.1, aligned_edge=LEFT).move_to(DOWN * 0.4)
        jrow.align_to([-3.4, 0, 0], LEFT)
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(js), run_time=0.7)
            self.until(0.5)
            self.play(GrowFromEdge(jb, LEFT), FadeIn(jl), run_time=0.7)
        hexs = VGroup(*[Text(t, font="DejaVu Sans Mono", font_size=30, color=T.SUCCESS)
                        for t in ("0a 03 6f 34 32 10 ec", "85 03 1a 03 75 70 69")]).arrange(DOWN, buff=0.12)
        hexp = VGroup(RoundedRectangle(width=hexs.width + 0.5, height=hexs.height + 0.4, corner_radius=0.1,
                                       stroke_color=T.SUCCESS, stroke_width=2, fill_color=T.PANEL, fill_opacity=1),
                      hexs)
        hexs.move_to(hexp[0])
        hexp.move_to(UP * 0.9)
        pb = Rectangle(width=1.4, height=0.45, stroke_width=0, fill_color=T.SUCCESS, fill_opacity=0.8)
        pl = label("protobuf ~15 bytes", size=24, color=T.SUCCESS)
        prow = VGroup(pb, pl).arrange(DOWN, buff=0.1, aligned_edge=LEFT).move_to(DOWN * 1.4)
        prow.align_to([-3.4, 0, 0], LEFT)
        with self.voiceover("b2"):
            self.play(FadeIn(hexp), run_time=0.6)
            self.until(0.35)
            self.play(GrowFromEdge(pb, LEFT), FadeIn(pl), run_time=0.6)
        self.clear()


class Streams(Reel):
    def construct(self):
        h = heading("Streaming over HTTP/2")
        rows = []
        for name, y in (("unary: 1 request, 1 reply", 3.3), ("server stream: live order tracking", 1.6),
                        ("bidirectional", -0.1)):
            c = Step("client", width=1.6, height=0.7, size=22).move_to([-2.6, y, 0])
            s = Step("server", width=1.6, height=0.7, size=22).move_to([2.6, y, 0])
            ar = Line(c.get_right(), s.get_left(), color=T.MUTED, stroke_width=2)
            nm = label(name, size=22, color=T.MUTED).next_to(ar, UP, buff=0.35)
            rows.append(VGroup(c, s, ar, nm))
        with self.voiceover("s1"):
            self.play(Write(h), FadeIn(rows[0]), run_time=0.6)
            ar = rows[0][2]
            self.play(send(ar, T.NORMAL, 0.7), run_time=0.7)
            self.play(send(ar, T.SUCCESS, 0.7, reverse=True), run_time=0.7)
            self.until(0.45)
            self.play(FadeIn(rows[1]), run_time=0.5)
            ar = rows[1][2]
            self.play(send(ar, T.NORMAL, 0.6), run_time=0.6)
            self.play(LaggedStart(*[send(ar, T.SUCCESS, 0.6, reverse=True) for _ in range(6)], lag_ratio=0.3),
                      run_time=2.0)
        with self.voiceover("s2"):
            self.play(FadeIn(rows[2]), run_time=0.5)
            ar = rows[2][2]
            self.play(LaggedStart(*[send(ar, T.NORMAL, 0.6) for _ in range(4)], lag_ratio=0.35),
                      LaggedStart(*[send(ar, T.SUCCESS, 0.6, reverse=True) for _ in range(4)], lag_ratio=0.35),
                      run_time=1.8)
        self.clear()


class WhenNot(Reel):
    def construct(self):
        h = heading("The downsides")
        b = Client("Browser").move_to(UP * 3.3 + LEFT * 2.4)
        g = Step("gRPC svc", width=2.0, height=0.8, size=24).move_to(UP * 3.45 + RIGHT * 2.4)
        a = Arrow(b.body.get_right(), g.get_left(), buff=0.12, color=T.MUTED, stroke_width=T.STROKE,
                  max_tip_length_to_length_ratio=0.12)
        proxy = label("needs a proxy", size=24, color=T.FAILURE).next_to(a, DOWN, buff=0.3)
        curl = mono_tag("$ curl ... -> 0a 03 6f 34 ??", T.FAILURE, 22).move_to(UP * 1.5)
        with self.voiceover("w1"):
            self.play(Write(h), FadeIn(b), FadeIn(g), GrowArrow(a), run_time=0.6)
            self.play(send(a, T.NORMAL, 1.0, lost_at=0.6), run_time=1.0)
            self.play(FadeIn(proxy), run_time=0.4)
            self.until(0.6)
            self.play(FadeIn(curl, shift=UP * 0.2), run_time=0.5)
        pub = tag("public API: REST", T.NORMAL, 28).move_to(UP * 0.0)
        inn = tag("between your services: gRPC", T.SUCCESS, 28).move_to(DOWN * 0.9)
        with self.voiceover("w2"):
            self.play(FadeIn(pub, shift=UP * 0.2), run_time=0.5)
            self.until(0.35)
            self.play(FadeIn(inn, shift=UP * 0.2), run_time=0.5)
        self.clear()


class Outro(Reel):
    def construct(self):
        self.outro("o1", [("Contract first (.proto)", T.NORMAL), ("Binary over HTTP/2", T.SUCCESS),
                          ("Best between your services", T.PROGRESS)], "WebSockets vs polling vs SSE", 10)
