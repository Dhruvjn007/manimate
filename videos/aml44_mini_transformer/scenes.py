"""AI/ML Playlist #44: Build a mini Transformer in PyTorch (vertical Reel)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import *  # noqa: F403

from common import theme as T
from common.components import label, heading
from common.reel import big_text, tag, mono_tag
from common.ml import MLReel, CodeBlock, series_badge

T.apply(vertical=True)

BLOCK = """class Block(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.attn = nn.MultiheadAttention(d, heads, batch_first=True)
        self.ff = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(),
                                nn.Linear(4 * d, d))

    def forward(self, x, mask):
        h = self.ln1(x)
        x = x + self.attn(h, h, h, attn_mask=mask)[0]
        return x + self.ff(self.ln2(x))"""

MODEL = """class MiniGPT(nn.Module):
    def __init__(self, vocab, d=256, heads=4, layers=4, ctx=256):
        super().__init__()
        self.tok = nn.Embedding(vocab, d)
        self.pos = nn.Embedding(ctx, d)
        self.blocks = nn.ModuleList([Block(d, heads) for _ in range(layers)])
        self.ln, self.head = nn.LayerNorm(d), nn.Linear(d, vocab)

    def forward(self, idx):
        T_ = idx.shape[1]
        x = self.tok(idx) + self.pos(torch.arange(T_))
        mask = torch.triu(torch.ones(T_, T_), 1).bool()
        for b in self.blocks:
            x = b(x, mask)
        return self.head(self.ln(x))"""

TRAIN = """x = data[i : i + 256]          # a chunk of text
y = data[i + 1 : i + 257]      # same chunk, shifted by one
logits = model(x[None])
loss = F.cross_entropy(logits.view(-1, vocab), y)"""

GEN = """for _ in range(200):
    logits = model(idx)[:, -1]            # last position
    probs = logits.softmax(-1)
    nxt = torch.multinomial(probs, 1)     # sample
    idx = torch.cat([idx, nxt], dim=1)    # append"""


def top_code(code, top=4.3):
    code.shift(UP * (top - code.get_top()[1]))
    return code


class Hook(MLReel):
    def construct(self):
        badge = series_badge(44).move_to(UP * 4.9)
        t = big_text("Build a tiny GPT", T.SUCCESS, 46).move_to(UP * 3.8)
        facts = VGroup(tag("decoder-only", T.NORMAL, 26), tag("~40 lines", T.PROGRESS, 26), tag("learns any text", T.SUCCESS, 26))
        facts.arrange(DOWN, buff=0.2).move_to(UP * 2.1)
        with self.voiceover("h1"):
            self.play(FadeIn(badge), Write(t), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.1) for f in facts], lag_ratio=0.3), run_time=1.0)
        self.clear()


class Block(MLReel):
    def construct(self):
        h = heading("One block")
        code = top_code(CodeBlock(BLOCK, size=17, title="minigpt.py"))
        with self.voiceover("b1"):
            self.play(Write(h), FadeIn(code), run_time=0.8)
            self.play(code.focus(3), run_time=0.3)
            self.until(0.35)
            self.play(code.focus(4), run_time=0.3)
            self.until(0.6)
            self.play(code.focus([5, 6], T.PROGRESS), run_time=0.3)
        with self.voiceover("b2"):
            self.play(code.focus([9, 10], T.SUCCESS), run_time=0.4)
            self.until(0.55)
            self.play(code.focus(11, T.SUCCESS), run_time=0.4)
            s = tag("two skip connections", T.SUCCESS, 24).next_to(code, DOWN, buff=0.25)
            self.play(FadeIn(s), run_time=0.3)
        self.clear()


class Model(MLReel):
    def construct(self):
        code = top_code(CodeBlock(MODEL, size=16, title="minigpt.py"), 4.7)
        with self.voiceover("m1"):
            self.play(FadeIn(code), run_time=0.6)
            self.play(code.focus([3, 4]), run_time=0.3)
            self.until(0.35)
            self.play(code.focus(10, T.NORMAL), run_time=0.3)
            self.until(0.6)
            self.play(code.focus(5, T.PROGRESS), run_time=0.3)
            self.until(0.8)
            self.play(code.focus(14, T.SUCCESS), run_time=0.3)
        with self.voiceover("m2"):
            self.play(code.focus(11, T.FAILURE), run_time=0.4)
            grid = VGroup(*[Square(0.28, stroke_color=T.MUTED, stroke_width=1, fill_color=T.FAILURE if c > r else T.SUCCESS,
                                   fill_opacity=0.6 if c > r else 0.25) for r in range(5) for c in range(5)])
            grid.arrange_in_grid(5, 5, buff=0.02).next_to(code, DOWN, buff=0.25)
            self.play(FadeIn(grid), run_time=0.5)
        self.clear()


class Train(MLReel):
    def construct(self):
        h = heading("Training data is free")
        txt = "to be or not to be"
        xs = VGroup(*[mono_tag(ch if ch != " " else "␣", T.NORMAL, 22) for ch in txt[:-1]]).arrange(RIGHT, buff=0.04)
        ys = VGroup(*[mono_tag(ch if ch != " " else "␣", T.SUCCESS, 22) for ch in txt[1:]]).arrange(RIGHT, buff=0.04)
        for g in (xs, ys):
            if g.width > 7.0:
                g.scale_to_fit_width(7.0)
        xs.move_to(UP * 3.9)
        ys.move_to(UP * 3.0)
        lx = label("input", size=20, color=T.NORMAL).next_to(xs, UP, buff=0.08).align_to(xs, LEFT)
        ly = label("target (shifted by 1)", size=20, color=T.SUCCESS).next_to(ys, DOWN, buff=0.08).align_to(ys, LEFT)
        code = CodeBlock(TRAIN, size=19).move_to(UP * 1.0)
        with self.voiceover("t1"):
            self.play(Write(h), FadeIn(xs), FadeIn(lx), run_time=0.6)
            self.until(0.3)
            self.play(TransformFromCopy(xs, ys), FadeIn(ly), run_time=0.8)
            self.until(0.55)
            self.play(FadeIn(code), run_time=0.5)
            self.play(code.focus(3, T.PROGRESS), run_time=0.3)
        self.clear()


class Generate(MLReel):
    def construct(self):
        h = heading("Generate")
        code = top_code(CodeBlock(GEN, size=19, title="generate.py"))
        with self.voiceover("g1"):
            self.play(Write(h), FadeIn(code), run_time=0.7)
            for i, f in zip((1, 3, 4), (0.3, 0.55, 0.8)):
                self.until(f)
                self.play(code.focus(i, T.SUCCESS), run_time=0.3)
        out = VGroup(label("ROMEO:", size=24, color=T.PROGRESS),
                     label("What light is this, my lord, that doth so stay", size=22),
                     label("upon the night of all my sorrow's ear?", size=22)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        frame = SurroundingRectangle(out, color=T.MUTED, buff=0.2, corner_radius=0.1)
        VGroup(frame, out).next_to(code, DOWN, buff=0.4)
        with self.voiceover("g2"):
            self.play(Create(frame), run_time=0.3)
            self.play(AddTextLetterByLetter(out[0]), run_time=0.4)
            self.play(AddTextLetterByLetter(out[1]), run_time=1.0)
            self.play(AddTextLetterByLetter(out[2]), run_time=1.0)
            self.until(0.75)
            g = tag("GPT = this, scaled up enormously", T.SUCCESS, 24).next_to(frame, DOWN, buff=0.3)
            self.play(FadeIn(g), run_time=0.3)
        self.clear()


class Outro(MLReel):
    def construct(self):
        self.outro("o1", [("Token + position embeddings", T.NORMAL), ("Stack attention + FF blocks", T.PROGRESS),
                          ("Causal mask", T.FAILURE), ("Next-token loss + sampling", T.SUCCESS)],
                   "o2", "What would go wrong if you forgot\nthe causal mask while training?",
                   "Part 6: Tokenization, BPE and WordPiece", 45)
