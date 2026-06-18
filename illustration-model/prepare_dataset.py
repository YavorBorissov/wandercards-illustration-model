#!/usr/bin/env python3
"""
Step 1 — Dataset preparation.

Usage:
    python prepare_dataset.py [--trigger WORD] [--size 1024] [--src dataset_raw] [--dst dataset_prepared]

Reads images from src/, resizes, crops to 64-px grid, writes to dst/ alongside
caption stub .txt files.  Caption stubs contain only the trigger word + a
placeholder — DO NOT auto-fill the actual caption text.  See CAPTIONING.md.
"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ExifTags

# Trigger word default — replace with your own short invented token.
DEFAULT_TRIGGER = "wndrcrdstyle"

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
MINIMUM_IMAGES = 15


def fix_orientation(img: Image.Image) -> Image.Image:
    """Apply EXIF rotation so images always open right-side-up."""
    try:
        exif = img._getexif()
        if exif is None:
            return img
        orient_key = next(k for k, v in ExifTags.TAGS.items() if v == "Orientation")
        orientation = exif.get(orient_key)
    except (AttributeError, StopIteration):
        return img

    rotations = {3: 180, 6: 270, 8: 90}
    if orientation in rotations:
        img = img.rotate(rotations[orientation], expand=True)
    return img


def resize_longest_side(img: Image.Image, target: int) -> Image.Image:
    w, h = img.size
    if max(w, h) <= target:
        return img
    if w >= h:
        new_w = target
        new_h = round(h * target / w)
    else:
        new_h = target
        new_w = round(w * target / h)
    return img.resize((new_w, new_h), Image.LANCZOS)


def crop_to_64_grid(img: Image.Image) -> Image.Image:
    """Crop (not pad) each side down to the nearest multiple of 64."""
    w, h = img.size
    new_w = (w // 64) * 64
    new_h = (h // 64) * 64
    if new_w == w and new_h == h:
        return img
    left = (w - new_w) // 2
    top = (h - new_h) // 2
    return img.crop((left, top, left + new_w, top + new_h))


def write_caption_stub(txt_path: Path, trigger: str) -> None:
    if txt_path.exists():
        return  # never overwrite a caption the human may have already written
    txt_path.write_text(
        f"{trigger}, DESCRIBE THE SUBJECT HERE, COMPOSITION HERE, BACKGROUND COLOUR HERE\n"
    )


def prepare(src: Path, dst: Path, trigger: str, size: int) -> None:
    dst.mkdir(parents=True, exist_ok=True)

    images = [p for p in src.iterdir() if p.suffix.lower() in SUPPORTED_EXTS]

    if len(images) < MINIMUM_IMAGES:
        print(
            f"WARNING: only {len(images)} image(s) found in {src}/. "
            f"A style LoRA needs at least {MINIMUM_IMAGES} images for reliable results.",
            file=sys.stderr,
        )

    if not images:
        print("No supported images found. Nothing to do.", file=sys.stderr)
        return

    for src_path in sorted(images):
        dst_path = dst / (src_path.stem + ".png")
        txt_path = dst / (src_path.stem + ".txt")

        img = Image.open(src_path)
        img = fix_orientation(img).convert("RGB")
        img = resize_longest_side(img, size)
        img = crop_to_64_grid(img)
        img.save(dst_path, format="PNG")

        write_caption_stub(txt_path, trigger)
        print(f"  {src_path.name} → {dst_path.name}  {img.size[0]}×{img.size[1]}")

    print(f"\nDone. {len(images)} image(s) written to {dst}/")
    print("Next: open each .txt file in dataset_prepared/ and fill in the captions.")
    print("Read CAPTIONING.md before you start.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare Wandercards illustration dataset.")
    parser.add_argument("--trigger", default=DEFAULT_TRIGGER,
                        help=f"Trigger word (default: {DEFAULT_TRIGGER})")
    parser.add_argument("--size", type=int, default=1024,
                        help="Target longest side in pixels (default: 1024)")
    parser.add_argument("--src", default="dataset_raw",
                        help="Source folder (default: dataset_raw)")
    parser.add_argument("--dst", default="dataset_prepared",
                        help="Output folder (default: dataset_prepared)")
    args = parser.parse_args()

    prepare(
        src=Path(args.src),
        dst=Path(args.dst),
        trigger=args.trigger,
        size=args.size,
    )


if __name__ == "__main__":
    main()
