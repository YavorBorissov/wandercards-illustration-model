"""
Step 4 — Cover compositor.

Overlays the brand typography (title, year, detail line) onto the
generated illustration.  This is the ONLY place text appears on a cover.

Typography spec defaults are placeholders based on common travel-cover
conventions.  Adjust the constants in the TYPOGRAPHY SPEC block below to
match your actual brand — or provide reference covers and regenerate this
file with updated values.

Required system font or custom font file:
    Set TITLE_FONT_PATH (and optionally DETAIL_FONT_PATH) to the path of
    your .ttf / .otf file, or leave as None to fall back to PIL's built-in
    bitmap font (not recommended for production).
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# TYPOGRAPHY SPEC — customise these to match the brand
# ---------------------------------------------------------------------------

CANVAS_SIZE = (1024, 1024)       # must match _IMAGE_SIZE in client.py

# Font files — set to absolute paths or paths relative to this file.
# None → PIL built-in bitmap font (ugly but functional for testing).
TITLE_FONT_PATH: str | None = None   # e.g. "fonts/Montserrat-Bold.ttf"
DETAIL_FONT_PATH: str | None = None  # e.g. "fonts/Montserrat-Regular.ttf"

# Title block — bold place name
TITLE_COLOR = (255, 255, 255)         # white
TITLE_STROKE_COLOR = (0, 0, 0)        # thin black stroke for legibility
TITLE_STROKE_WIDTH = 2
TITLE_MAX_FONT_SIZE = 96              # scaled down for long names (see below)
TITLE_MIN_FONT_SIZE = 36
TITLE_Y_FRACTION = 0.78               # vertical position as fraction of canvas height
TITLE_X_FRACTION = 0.50               # horizontal centre

# Year line — smaller, above or below title
YEAR_COLOR = (220, 220, 220)
YEAR_FONT_SIZE = 32
YEAR_Y_FRACTION = 0.70                # above the title block

# Detail line — optional small subtitle beneath the title
DETAIL_COLOR = (200, 200, 200)
DETAIL_FONT_SIZE = 28
DETAIL_Y_FRACTION = 0.88

# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _load_font(path: str | None, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if path and Path(path).exists():
        return ImageFont.truetype(path, size)
    try:
        resolved = Path(__file__).parent / path if path else None
        if resolved and resolved.exists():
            return ImageFont.truetype(str(resolved), size)
    except Exception:
        pass
    return ImageFont.load_default()


def _fit_title_font(draw: ImageDraw.ImageDraw, text: str, max_width: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Scale font size down until the title fits within max_width."""
    for size in range(TITLE_MAX_FONT_SIZE, TITLE_MIN_FONT_SIZE - 1, -2):
        font = _load_font(TITLE_FONT_PATH, size)
        bbox = draw.textbbox((0, 0), text, font=font)
        if bbox[2] - bbox[0] <= max_width:
            return font
    return _load_font(TITLE_FONT_PATH, TITLE_MIN_FONT_SIZE)


def _draw_text_centred(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    canvas_w: int,
    y: int,
    color: tuple[int, int, int],
    stroke_color: tuple[int, int, int] | None = None,
    stroke_width: int = 0,
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    x = (canvas_w - text_w) // 2
    draw.text(
        (x, y),
        text,
        font=font,
        fill=color,
        stroke_fill=stroke_color,
        stroke_width=stroke_width,
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def compose_cover(
    illustration: Image.Image,
    title: str,
    year: str | None = None,
    detail: str | None = None,
) -> Image.Image:
    """
    Overlay brand typography onto a generated illustration.

    Args:
        illustration: PIL Image from generate_illustration().
        title:        Bold place name (e.g. "Paris").
        year:         Optional year string (e.g. "2024").
        detail:       Optional subtitle (e.g. "Honeymoon").

    Returns:
        Final cover as a PIL Image, ready to save or serve.
    """
    canvas = illustration.copy().resize(CANVAS_SIZE, Image.LANCZOS).convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    w, h = CANVAS_SIZE
    max_title_width = int(w * 0.85)

    title_font = _fit_title_font(draw, title.upper(), max_title_width)
    title_y = int(h * TITLE_Y_FRACTION)
    _draw_text_centred(
        draw, title.upper(), title_font, w, title_y,
        color=TITLE_COLOR,
        stroke_color=TITLE_STROKE_COLOR,
        stroke_width=TITLE_STROKE_WIDTH,
    )

    if year:
        year_font = _load_font(TITLE_FONT_PATH, YEAR_FONT_SIZE)
        year_y = int(h * YEAR_Y_FRACTION)
        _draw_text_centred(draw, year, year_font, w, year_y, color=YEAR_COLOR)

    if detail:
        detail_font = _load_font(DETAIL_FONT_PATH, DETAIL_FONT_SIZE)
        detail_y = int(h * DETAIL_Y_FRACTION)
        _draw_text_centred(draw, detail, detail_font, w, detail_y, color=DETAIL_COLOR)

    return canvas.convert("RGB")
