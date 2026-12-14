"""Shared rendering theme, drawing helpers, and ffmpeg palette-optimized GIF exporter."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[1]
CACHE_DIR = REPO_ROOT / "cache"
OUT_DIR = REPO_ROOT / "assets" / "visualizations"
OUT_DIR.mkdir(parents=True, exist_ok=True)

WIDTH = 800
HEIGHT = 480

# Advent of Code dark-mode palette
BG = (15, 15, 35)           # #0f0f23
CARD_BG = (22, 26, 48)      # #161a30
CARD_ALT = (28, 34, 62)     # #1c223e
BORDER = (48, 58, 96)       # #303a60
TEXT = (226, 232, 240)      # #e2e8f0
MUTED = (138, 151, 184)     # #8a97b8
DIM = (72, 84, 120)         # #485478

GOLD = (255, 224, 102)      # #ffe066 (AoC star gold)
GREEN = (52, 211, 153)      # #34d399
AOC_GREEN = (0, 204, 102)   # #00cc66
CYAN = (56, 189, 248)       # #38bdf8
PINK = (244, 114, 182)      # #f472b6
PURPLE = (167, 139, 250)    # #a78bfa
ORANGE = (251, 146, 60)     # #fb923c
RED = (248, 113, 113)       # #f87171
WHITE = (255, 255, 255)

RAINBOW = {
    "r": (248, 113, 113),
    "o": (251, 146, 60),
    "y": (250, 204, 21),
    "g": (52, 211, 153),
    "b": (56, 189, 248),
    "v": (167, 139, 250),
}

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(size: int, kind: str = "mono") -> ImageFont.FreeTypeFont:
    key = (kind, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    candidates = (
        ["/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/SFNSMono.ttf"]
        if kind == "mono"
        else ["/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc"]
    )
    for path in candidates:
        if Path(path).exists():
            f = ImageFont.truetype(path, size=size)
            _FONT_CACHE[key] = f
            return f
    f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def new_frame() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)
    return img, draw


def draw_header(
    draw: ImageDraw.ImageDraw,
    day: int,
    title: str,
    subtitle: str,
    badge: str = "",
) -> None:
    draw.rectangle([0, 0, WIDTH, 56], fill=(19, 22, 44))
    draw.line([0, 56, WIDTH, 56], fill=BORDER, width=1)
    draw.text((20, 10), f"DAY {day:02d}", fill=GOLD, font=font(18, "mono"))
    draw.text((100, 10), f"— {title}", fill=TEXT, font=font(18, "sans"))
    draw.text((20, 34), subtitle, fill=MUTED, font=font(12, "mono"))
    if badge:
        f = font(12, "mono")
        bbox = draw.textbbox((0, 0), badge, font=f)
        tw = bbox[2] - bbox[0]
        bx1 = WIDTH - tw - 32
        draw.rounded_rectangle([bx1, 14, WIDTH - 16, 40], radius=6, fill=CARD_ALT, outline=BORDER)
        draw.text((bx1 + 8, 20), badge, fill=CYAN, font=f)


def draw_footer(
    draw: ImageDraw.ImageDraw,
    p1: str,
    p2: str,
    note: str = "",
) -> None:
    y0 = HEIGHT - 42
    draw.rectangle([0, y0, WIDTH, HEIGHT], fill=(19, 22, 44))
    draw.line([0, y0, WIDTH, y0], fill=BORDER, width=1)
    draw.text((20, y0 + 13), f"★ Part 1: {p1}", fill=GOLD, font=font(13, "mono"))
    draw.text((310, y0 + 13), f"★★ Part 2: {p2}", fill=GREEN, font=font(13, "mono"))
    if note:
        f = font(11, "mono")
        bbox = draw.textbbox((0, 0), note, font=f)
        tw = bbox[2] - bbox[0]
        draw.text((WIDTH - tw - 18, y0 + 14), note, fill=MUTED, font=f)


def draw_card(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str | None = None,
    outline: tuple[int, int, int] = BORDER,
) -> None:
    draw.rounded_rectangle(box, radius=8, fill=CARD_BG, outline=outline, width=1)
    if title:
        draw.text((box[0] + 12, box[1] + 8), title, fill=MUTED, font=font(12, "mono"))


def save_gif(
    frames: list[Image.Image],
    filename: str,
    fps: int = 12,
    end_hold_frames: int = 18,
) -> Path:
    """Save frames as a sharp, palette-optimized looping GIF using ffmpeg."""
    if not frames:
        raise ValueError("No frames to save")
    all_frames = list(frames) + [frames[-1]] * end_hold_frames
    out_path = OUT_DIR / filename

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            for idx, frame in enumerate(all_frames):
                frame.save(tmp / f"f_{idx:04d}.png")
            palette = tmp / "palette.png"
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-framerate",
                    str(fps),
                    "-i",
                    str(tmp / "f_%04d.png"),
                    "-vf",
                    "palettegen=max_colors=192:stats_mode=diff",
                    str(palette),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-framerate",
                    str(fps),
                    "-i",
                    str(tmp / "f_%04d.png"),
                    "-i",
                    str(palette),
                    "-lavfi",
                    "paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle",
                    "-loop",
                    "0",
                    str(out_path),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
    else:
        duration_ms = max(20, int(1000 / fps))
        all_frames[0].save(
            out_path,
            save_all=True,
            append_images=all_frames[1:],
            duration=duration_ms,
            loop=0,
            optimize=True,
        )

    size_kb = out_path.stat().st_size / 1024
    print(f"Saved {out_path.name}: {len(all_frames)} frames @ {fps} fps ({size_kb:.1f} KB)")
    return out_path
