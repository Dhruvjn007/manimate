"""TCP vs UDP in 2.5 minutes.

Audio:    python -m common.tts videos/tcp_vs_udp
Preview:  python -m common.build videos/tcp_vs_udp
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # project root

from manim import *  # noqa: F403

from common import theme as T
from common.components import Client, Server, Queue, Request, connect, send, label, title
from common.narration import NarratedScene

T.apply()

SERVER_POS = LEFT * 4.5
PHONE_POS = RIGHT * 4.5


# ---------- small helpers used only in this video ----------

def envelope():
    """Tracked letter icon."""
    box = Rectangle(width=1.6, height=1.05, stroke_color=T.FG, stroke_width=T.STROKE,
                    fill_color=T.PANEL, fill_opacity=1)
    mid = box.get_center() + DOWN * 0.05
    flap = VGroup(Line(box.get_corner(UL), mid), Line(mid, box.get_corner(UR)))
    flap.set_stroke(T.FG, T.STROKE)
    return VGroup(box, flap)


def postcard():
    """Postcard icon."""
    card = Rectangle(width=1.6, height=1.05, stroke_color=T.FG, stroke_width=T.STROKE,
                     fill_color=T.PANEL, fill_opacity=1)
    stamp = Rectangle(width=0.3, height=0.36, stroke_color=T.PROGRESS, stroke_width=2)
    stamp.move_to(card.get_corner(UR) + DL * 0.3)
    lines = VGroup(*[Line(LEFT * 0.4, RIGHT * 0.25) for _ in range(3)]).arrange(DOWN, buff=0.18)
    lines.set_stroke(T.MUTED, 2).move_to(card).shift(LEFT * 0.25 + DOWN * 0.1)
    return VGroup(card, stamp, lines)


def server_and_phone():
    server = Server("Server").move_to(SERVER_POS)
    phone = Client("Phone").move_to(PHONE_POS)
    return server, phone


def corner_tag(text):
    """Small 'TCP' / 'UDP' tag in the top-left corner."""
    return label(text, size=30, color=T.NORMAL).to_corner(UL, buff=0.5)


def screen_color(client, color, opacity=0.6):
    """Animation: tint a Client's screen (animates the whole client, keeps layering)."""
    client.generate_target()
    client.target.body[1].set_fill(color, opacity=opacity)
    return MoveToTarget(client)


# ---------- 1. Problem ----------

class Problem(NarratedScene):
    def construct(self):
        server, phone = server_and_phone()
        photo = Rectangle(width=1.4, height=1.0, stroke_color=T.FG, stroke_width=T.STROKE,
                          fill_color=T.NORMAL, fill_opacity=0.3).next_to(server, UP, buff=0.5)
        photo_label = label("Photo").next_to(photo, UP, buff=0.15)

        packets = VGroup(*[Request(T.NORMAL, n) for n in range(1, 6)])
        packets.arrange(RIGHT, buff=0.2).move_to(photo)

        with self.voiceover("p1"):
            self.play(FadeIn(server), FadeIn(phone), run_time=0.8)
            self.play(FadeIn(photo), FadeIn(photo_label), run_time=0.6)
            self.until(0.55)  # "chopped into small chunks"
            self.play(ReplacementTransform(photo, packets), FadeOut(photo_label), run_time=1.0)

        # arrival spots above the phone, filled in the order packets show up
        spots = VGroup(*[Dot() for _ in range(4)]).arrange(RIGHT, buff=0.75)
        spots.next_to(phone, UP, buff=0.6)
        headline = label("Packets get lost", size=34, color=T.FAILURE).to_edge(UP, buff=0.6)

        # packet number -> (arrival spot, delay, travel time, route curve)
        routes = {3: (0, 0.0, 1.6, -0.5), 1: (1, 0.2, 2.0, 0.6),
                  5: (2, 0.4, 2.0, -0.8), 2: (3, 0.1, 2.6, 0.9)}

        with self.voiceover("p2"):
            self.until(0.15)  # "the internet is messy"
            anims = []
            for n, (spot, delay, t, arc) in routes.items():
                p = packets[n - 1]
                anims.append(Succession(Wait(delay),
                                        p.animate(run_time=t, path_arc=arc).move_to(spots[spot])))
            lost = packets[3]  # packet 4
            mid = (server.get_center() + phone.get_center()) / 2 + UP * 0.8
            anims.append(Succession(
                Wait(0.3),
                lost.animate(run_time=1.0).move_to(mid),
                lost.animate(run_time=0.3).set_color(T.FAILURE),
                FadeOut(lost, shift=DOWN * 0.4, run_time=0.4),
            ))
            self.play(*anims)
            self.until(0.45)  # "some packets get lost"
            self.play(Write(headline), run_time=0.7)

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ---------- 2. Analogy ----------

class Analogy(NarratedScene):
    def construct(self):
        letter = envelope().move_to(LEFT * 3.2)
        letter_name = label("Tracked letter").next_to(letter, DOWN, buff=0.3)
        letter_note = label("signed, resent if lost", size=22, color=T.MUTED).next_to(letter_name, DOWN, buff=0.15)

        card = postcard().move_to(RIGHT * 3.2)
        card_name = label("Postcard").next_to(card, DOWN, buff=0.3)
        card_note = label("drop it and hope", size=22, color=T.MUTED).next_to(card_name, DOWN, buff=0.15)

        with self.voiceover("a1"):
            self.until(0.15)  # "send it like a tracked letter"
            self.play(FadeIn(letter, shift=UP * 0.3), FadeIn(letter_name), run_time=0.8)
            self.until(0.3)
            self.play(FadeIn(letter_note), letter[0].animate.set_stroke(T.SUCCESS), run_time=0.6)
            self.until(0.65)  # "or send it like a postcard"
            self.play(FadeIn(card, shift=UP * 0.3), FadeIn(card_name), run_time=0.8)
            self.until(0.85)
            self.play(FadeIn(card_note), run_time=0.6)

        tcp = title("TCP").set_color(T.NORMAL).next_to(letter, UP, buff=0.6)
        udp = title("UDP").set_color(T.NORMAL).next_to(card, UP, buff=0.6)
        with self.voiceover("a2"):
            self.play(Write(tcp), run_time=0.7)
            self.until(0.5)  # "the postcard is UDP"
            self.play(Write(udp), run_time=0.7)

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ---------- 3. Handshake ----------

class Handshake(NarratedScene):
    def construct(self):
        server, phone = server_and_phone()
        link = connect(phone, server, tip=False)
        tag = corner_tag("TCP")

        steps = [("SYN", False), ("SYN-ACK", True), ("ACK", False)]  # reverse=True: server -> phone
        step_label = VGroup()

        with self.voiceover("h1"):
            self.play(FadeIn(tag), FadeIn(server), FadeIn(phone), Create(link), run_time=1.0)
            for i, (name, reverse) in enumerate(steps):
                self.until(0.3 + 0.24 * i)  # "can we talk?" / "yes, can you hear me?" / "yes"
                new_label = label(name, size=28, color=T.PROGRESS).next_to(link, UP, buff=0.35)
                self.play(FadeOut(step_label), FadeIn(new_label),
                          send(link, T.PROGRESS, run_time=1.4, reverse=reverse))
                step_label = new_label

        status = label("Connection open", color=T.SUCCESS).next_to(link, DOWN, buff=0.4)
        with self.voiceover("h2"):
            self.play(link.animate.set_color(T.SUCCESS), FadeOut(step_label), FadeIn(status), run_time=0.8)
            self.until(0.55)  # "only then does real data flow"
            self.play(LaggedStart(*[send(link, T.NORMAL, run_time=1.2, reverse=True) for _ in range(4)],
                                  lag_ratio=0.3))

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ---------- 4. Reliable delivery ----------

class Reliable(NarratedScene):
    def construct(self):
        server, phone = server_and_phone()
        data = connect(server, phone).shift(UP * 0.3)           # packets: server -> phone
        acks = connect(phone, server, color=T.SUCCESS).shift(DOWN * 0.3)  # "got it": phone -> server
        acks.set_stroke(opacity=0.5)
        buffer = Queue(5, "Received").next_to(phone, DOWN, buff=0.9)
        tag = corner_tag("TCP")
        received = {}

        def deliver(n, run_time=1.2):
            """Packet n travels, lands in its slot, and a small ACK goes back."""
            dot = Request(T.NORMAL, n).scale(0.75).move_to(buffer.cells[n - 1])
            received[n] = dot
            return Succession(
                send(data, T.NORMAL, run_time=run_time, number=n),
                AnimationGroup(FadeIn(dot, scale=1.4, run_time=0.3),
                               send(acks, T.SUCCESS, run_time=0.9, scale=0.6)),
            )

        with self.voiceover("r1"):
            self.play(FadeIn(tag), FadeIn(server), FadeIn(phone), GrowArrow(data), GrowArrow(acks),
                      FadeIn(buffer), run_time=1.0)
            self.play(LaggedStart(deliver(1), deliver(2), lag_ratio=0.55))

        waiting = label("waiting...", size=22, color=T.PROGRESS).next_to(server, UP, buff=0.3)
        with self.voiceover("r2"):
            self.play(send(data, T.NORMAL, run_time=1.6, number=3, lost_at=0.5))
            self.play(LaggedStart(deliver(4, 1.0), deliver(5, 1.0), lag_ratio=0.5))
            self.until(0.55)  # "never hears got it for three"
            self.play(server.set_status(T.PROGRESS), FadeIn(waiting), run_time=0.5)
            self.until(0.8)   # "it sends three again"
            self.play(FadeOut(waiting), server.set_status(T.SUCCESS), run_time=0.3)
            self.play(deliver(3))

        with self.voiceover("r3"):
            self.until(0.2)  # "one, two, three, four, five"
            for n in range(1, 6):
                self.play(Indicate(received[n], color=T.SUCCESS, scale_factor=1.3), run_time=0.45)
            self.play(*[buffer.cells[i].animate.set_stroke(T.SUCCESS) for i in range(5)], run_time=0.5)

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ---------- 5. UDP: fire and forget ----------

class FireAndForget(NarratedScene):
    def construct(self):
        server, phone = server_and_phone()
        data = connect(server, phone)
        tag = corner_tag("UDP")
        rule = label("No handshake. No retries.", size=30).to_edge(UP, buff=0.6)

        def stream(count, lost=()):
            return LaggedStart(*[
                send(data, T.NORMAL, run_time=1.3, lost_at=0.55 if i in lost else None)
                for i in range(count)
            ], lag_ratio=0.25)

        with self.voiceover("u1"):
            self.play(FadeIn(tag), FadeIn(server), FadeIn(phone), GrowArrow(data), run_time=0.8)
            self.play(Write(rule), run_time=0.8)
            self.until(0.6)  # "fires packets as fast as it can"
            self.play(stream(8))

        with self.voiceover("u2"):
            self.play(stream(12, lost=(3,)))

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ---------- 6. Video call: the trade-off ----------

class VideoCall(NarratedScene):
    def construct(self):
        divider = DashedLine(UP * 3.6, DOWN * 3.6, color=T.MUTED, stroke_width=2)
        sides = {}
        for name, x in (("TCP", -3.5), ("UDP", 3.5)):
            head = title(name).scale(0.8).set_color(T.NORMAL).move_to([x, 3.0, 0])
            call = Client(None).scale(1.5).move_to([x, 1.1, 0])
            call.add(label("Video call").next_to(call, DOWN, buff=0.2))
            slots = Queue(6, "Packets").move_to([x, -1.9, 0])
            sides[name] = (head, call, slots)

        def fill(slots, indices, color):
            return LaggedStart(*[slots.cells[i].animate.set_fill(color, opacity=0.85) for i in indices],
                               lag_ratio=0.4)

        def lose(slots):
            """Slot 3 flashes red: that packet never arrived."""
            return Succession(slots.cells[2].animate(run_time=0.3).set_stroke(T.FAILURE, 4),
                              Wait(0.4))

        with self.voiceover("v1"):
            self.play(Create(divider), *[FadeIn(VGroup(*s)) for s in sides.values()], run_time=1.0)
            self.play(*[fill(s[2], [0, 1], T.SUCCESS) for s in sides.values()], run_time=1.2)
            self.until(0.7)  # "one packet goes missing"
            self.play(*[lose(s[2]) for s in sides.values()])

        _, tcp_call, tcp_slots = sides["TCP"]
        frozen = label("Frozen", color=T.FAILURE).next_to(tcp_call, UP, buff=0.15)
        with self.voiceover("v2"):
            self.play(fill(tcp_slots, [3, 4, 5], T.PROGRESS), run_time=1.5)   # stuck behind slot 3
            self.until(0.65)  # "your call freezes"
            self.play(screen_color(tcp_call, T.FAILURE), FadeIn(frozen), run_time=0.5)

        _, udp_call, udp_slots = sides["UDP"]
        glitch = label("Tiny glitch", color=T.PROGRESS).next_to(udp_call, UP, buff=0.15)
        with self.voiceover("v3"):
            self.play(fill(udp_slots, [3, 4, 5], T.SUCCESS),
                      Succession(screen_color(udp_call, T.FAILURE), screen_color(udp_call, T.NORMAL, 0.25)),
                      run_time=1.5)
            self.play(FadeIn(glitch), run_time=0.4)
            self.until(0.75)  # "late data is useless anyway" -- TCP's resend finally lands
            self.play(tcp_slots.cells[2].animate.set_fill(T.SUCCESS, opacity=0.85)
                      .set_stroke(T.NORMAL, 2), run_time=0.4)
            self.play(fill(tcp_slots, [3, 4, 5], T.SUCCESS), FadeOut(frozen),
                      screen_color(tcp_call, T.NORMAL, 0.25), run_time=0.8)

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ---------- 7. When to use which ----------

class WhenToUse(NarratedScene):
    def construct(self):
        divider = Line(UP * 3.2, DOWN * 1.2, color=T.MUTED, stroke_width=2)
        heads = {name: title(name).scale(0.8).set_color(T.NORMAL).move_to([x, 2.8, 0])
                 for name, x in (("TCP", -3.5), ("UDP", 3.5))}

        def items(names, x):
            rows = VGroup(*[
                VGroup(Dot(radius=0.07, color=T.SUCCESS), label(n)).arrange(RIGHT, buff=0.25)
                for n in names
            ]).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
            return rows.move_to([x, 0.7, 0])

        tcp_items = items(["Web pages", "File downloads", "Payments"], -3.5)
        udp_items = items(["Calls", "Online games", "Live video"], 3.5)

        with self.voiceover("w1"):
            self.play(FadeIn(heads["TCP"]), FadeIn(heads["UDP"]), Create(divider), run_time=0.8)
            for i, row in enumerate(tcp_items):
                self.until(0.55 + 0.14 * i)
                self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.4)

        with self.voiceover("w2"):
            for i, row in enumerate(udp_items):
                self.until(0.55 + 0.14 * i)
                self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=0.4)

        udp_not = label("Not for: must-arrive data", color=T.FAILURE).move_to([3.5, -2.2, 0])
        tcp_not = label("Not for: late = useless", color=T.FAILURE).move_to([-3.5, -2.2, 0])
        with self.voiceover("w3"):
            self.until(0.15)  # "don't use UDP for data you can't afford to lose"
            self.play(FadeIn(udp_not, shift=UP * 0.2), run_time=0.5)
            self.until(0.55)  # "don't use TCP when a late answer..."
            self.play(FadeIn(tcp_not, shift=UP * 0.2), run_time=0.5)

        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)


# ---------- 8. Recap ----------

class Recap(NarratedScene):
    def construct(self):
        tcp = VGroup(envelope().scale(0.6), label("TCP: reliable, ordered, slower", size=32))
        udp = VGroup(postcard().scale(0.6), label("UDP: fast, fire-and-forget", size=32))
        for row in (tcp, udp):
            row.arrange(RIGHT, buff=0.5)
        VGroup(tcp, udp).arrange(DOWN, aligned_edge=LEFT, buff=0.8).move_to(ORIGIN)

        with self.voiceover("c1"):
            self.play(FadeIn(tcp, shift=UP * 0.2), run_time=0.8)
            self.until(0.55)  # "UDP is the postcard"
            self.play(FadeIn(udp, shift=UP * 0.2), run_time=0.8)
        self.wait(1.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
