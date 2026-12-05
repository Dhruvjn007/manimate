"""Shared look and feel for every video. Change colors/fonts here, never per video."""
from manim import config

# Background
BG = "#0F1420"

# Semantic colors
NORMAL = "#4A90E2"    # blue   – normal state
SUCCESS = "#3DDC84"   # green  – success / cache hit
FAILURE = "#FF5A5F"   # red    – failure / overload
PROGRESS = "#FFC857"  # yellow – in progress

# Neutrals
FG = "#E8ECF4"        # main text / outlines
MUTED = "#7A8599"     # secondary text, idle arrows
PANEL = "#1B2233"     # fill for boxes

FONT = "Open Sans"
LABEL_SIZE = 26       # short labels under components
TITLE_SIZE = 48

STROKE = 3

# Pause after each narration segment (seconds) so lines don't run together.
SEGMENT_GAP = 0.35


# ---------- Vertical 9:16 (Instagram Reels) ----------
# The frame is 8 units wide x 14.22 tall (1 unit = 135 px at 1080x1920).
# Instagram covers the top ~250 px (bar) and the bottom ~450 px (caption, buttons),
# and build.py burns captions in around y = 1330 px. So diagrams live on the
# "stage": x in [-3.6, 3.6], y in [STAGE_BOTTOM, STAGE_TOP].
REEL_W = 8.0
REEL_H = 8.0 * 16 / 9
STAGE_TOP = 5.1
STAGE_BOTTOM = -1.9
STAGE_Y = (STAGE_TOP + STAGE_BOTTOM) / 2   # vertical centre of the stage
STAGE_W = 7.2
REEL_FPS = 30                               # final renders: 1080x1920 @ 30 fps


def is_vertical():
    return config.frame_height > config.frame_width


def apply(vertical=False):
    """Call once at import time from scenes.py. vertical=True gives a 9:16 Reel
    (and the video's script.json should say "format": "reel" for burned-in captions)."""
    config.background_color = BG
    if vertical:
        w, h = config.pixel_width, config.pixel_height
        if w > h:
            config.pixel_width, config.pixel_height = h, w
        if config.pixel_height >= 1920:
            config.frame_rate = REEL_FPS
        config.frame_width = REEL_W
        config.frame_height = REEL_H
