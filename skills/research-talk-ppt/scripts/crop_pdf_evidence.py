#!/usr/bin/env python3
"""Crop authentic evidence from a PDF page at high DPI and draw red highlight boxes.

Designed for academic presentation slides that prove prior art or novelty with
verified original-literature excerpts instead of paraphrased or redrawn visuals.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any


def parse_box(spec: str) -> tuple[float, float, float, float]:
    parts = [float(x.strip()) for x in spec.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError(f"Expected 4 comma-separated floats, got: {spec}")
    x0, y0, x1, y1 = parts
    if not (0.0 <= x0 < x1 <= 1.0 and 0.0 <= y0 < y1 <= 1.0):
        raise argparse.ArgumentTypeError(f"Coordinates must satisfy 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1: {spec}")
    return x0, y0, x1, y1


def load_font(size: int) -> Any:
    from PIL import ImageFont

    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render a PDF page at high DPI, crop a region, and draw crisp red highlight boxes."
    )
    parser.add_argument("--pdf", required=True, help="Path to source PDF file.")
    parser.add_argument("--page", type=int, required=True, help="1-indexed page number.")
    parser.add_argument(
        "--crop",
        type=parse_box,
        default=(0.0, 0.0, 1.0, 1.0),
        help="Normalized page crop box x0,y0,x1,y1 in [0,1] (default: full page).",
    )
    parser.add_argument(
        "--red-box",
        action="append",
        type=parse_box,
        default=[],
        help=(
            "Normalized highlight box x0,y0,x1,y1 in [0,1]. Repeatable. "
            "Interpreted in full-page coordinates by default (or cropped coordinates with --box-relative-to-crop)."
        ),
    )
    parser.add_argument(
        "--box-relative-to-crop",
        action="store_true",
        help="Interpret --red-box coordinates relative to the cropped image instead of the full page.",
    )
    parser.add_argument("--dpi", type=int, default=300, help="Render DPI (default: 300).")
    parser.add_argument("--line-width", type=int, default=6, help="Red box stroke width in pixels (default: 6).")
    parser.add_argument("--color", default="#D92D20", help="Highlight stroke color hex (default: #D92D20).")
    parser.add_argument("--label", default="", help="Optional small citation tag stamped at bottom-right.")
    parser.add_argument("--border", action="store_true", help="Draw a subtle 2px gray frame around the cropped image.")
    parser.add_argument("-o", "--output", required=True, help="Output PNG path.")
    args = parser.parse_args()

    import pymupdf
    from PIL import Image, ImageDraw

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    doc = pymupdf.open(pdf_path)
    if args.page < 1 or args.page > len(doc):
        raise ValueError(f"Page {args.page} out of range (1..{len(doc)})")

    page = doc[args.page - 1]
    zoom = args.dpi / 72.0
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    w, h = img.size
    cx0, cy0, cx1, cy1 = args.crop
    px0, py0, px1, py1 = int(round(cx0 * w)), int(round(cy0 * h)), int(round(cx1 * w)), int(round(cy1 * h))
    cropped = img.crop((px0, py0, px1, py1))
    cw, ch = cropped.size
    draw = ImageDraw.Draw(cropped)

    for bx0, by0, bx1, by1 in args.red_box:
        if args.box_relative_to_crop:
            rx0, ry0, rx1, ry1 = bx0 * cw, by0 * ch, bx1 * cw, by1 * ch
        else:
            rx0, ry0, rx1, ry1 = bx0 * w - px0, by0 * h - py0, bx1 * w - px0, by1 * h - py0
        draw.rectangle(
            [int(round(rx0)), int(round(ry0)), int(round(rx1)), int(round(ry1))],
            outline=args.color,
            width=args.line_width,
        )

    if args.border:
        draw.rectangle([0, 0, cw - 1, ch - 1], outline="#CBD5E1", width=2)

    if args.label:
        font_size = max(18, int(round(min(cw, ch) * 0.028)))
        font = load_font(font_size)
        bbox = draw.textbbox((0, 0), args.label, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        pad_x, pad_y = 14, 8
        bx1 = cw - 12
        by1 = ch - 12
        bx0 = max(12, bx1 - tw - 2 * pad_x)
        by0 = max(12, by1 - th - 2 * pad_y)
        draw.rectangle([bx0, by0, bx1, by1], fill="#FFFFFF", outline="#CBD5E1", width=2)
        draw.text((bx0 + pad_x, by0 + pad_y - bbox[1]), args.label, fill="#1F2937", font=font)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(out_path, format="PNG")
    print(f"Saved {out_path} ({cw}x{ch} px, dpi={args.dpi}, boxes={len(args.red_box)})")


if __name__ == "__main__":
    main()
