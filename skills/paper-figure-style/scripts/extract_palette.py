#!/usr/bin/env python3
"""
Exact RGB Palette Extractor, Complementary Generator & Mechanical CVD/Grayscale Auditor.

Zero external dependencies for 8-bit PNG images (pure Python stdlib: struct + zlib).
Automatically falls back to Pillow (PIL) for JPEG/WebP/16-bit PNG if Pillow is installed.

Usage:
  1) Extract dominant curve/ink hexes from a reference plot PNG + suggest complements:
       python3 extract_palette.py --image ref_plot.png --top 8
  2) Audit a candidate palette for CIELAB dE, Protanopia/Deuteranopia/Tritanopia CVD,
     grayscale luminance separation, and WCAG white-background contrast:
       python3 extract_palette.py --audit "#606060,#1B83FE,#FB4E48,#8B46C8"
  3) Suggest 180-deg complementary & split-complementary accents for given hexes:
       python3 extract_palette.py --complements "#606060,#1B83FE,#FB4E48"
"""

from __future__ import annotations

import argparse
import colorsys
import json
import math
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

RGB = Tuple[int, int, int]


# ---------------------------------------------------------------------------
# Color math: sRGB <-> Linear RGB <-> CIELAB & Viénot/Machado CVD simulation
# ---------------------------------------------------------------------------

def hex_to_rgb(h: str) -> RGB:
    s = h.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {h!r}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def rgb_to_hex(rgb: RGB) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def _srgb_to_lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _lin_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def rgb_to_lab(rgb: RGB) -> Tuple[float, float, float]:
    r, g, b = (_srgb_to_lin(v / 255.0) for v in rgb)
    # sRGB D65 -> XYZ
    x = r * 0.4124564 + g * 0.3575761 + b * 0.1804375
    y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
    z = r * 0.0193339 + g * 0.1191920 + b * 0.9503041

    def f(t: float) -> float:
        return t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t + 16.0 / 116.0)

    fx, fy, fz = f(x / 0.95047), f(y / 1.00000), f(z / 1.08883)
    L = 116.0 * fy - 16.0
    a = 500.0 * (fx - fy)
    b_val = 200.0 * (fy - fz)
    return (L, a, b_val)


def delta_e76(rgb1: RGB, rgb2: RGB) -> float:
    L1, a1, b1 = rgb_to_lab(rgb1)
    L2, a2, b2 = rgb_to_lab(rgb2)
    return math.sqrt((L1 - L2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2)


def relative_luminance(rgb: RGB) -> float:
    r, g, b = (_srgb_to_lin(v / 255.0) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag_contrast_vs_white(rgb: RGB) -> float:
    lum = relative_luminance(rgb)
    return (1.0 + 0.05) / (lum + 0.05)


# Viénot et al. (1999) / Machado et al. (2009) severe dichromacy linear-sRGB matrices
CVD_MATRICES: Dict[str, Tuple[Tuple[float, float, float], ...]] = {
    "protanopia": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deuteranopia": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "tritanopia": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
}


def simulate_cvd(rgb: RGB, mode: str) -> RGB:
    r, g, b = (_srgb_to_lin(v / 255.0) for v in rgb)
    m = CVD_MATRICES[mode]
    lr = m[0][0] * r + m[0][1] * g + m[0][2] * b
    lg = m[1][0] * r + m[1][1] * g + m[1][2] * b
    lb = m[2][0] * r + m[2][1] * g + m[2][2] * b
    return (
        int(round(_lin_to_srgb(lr) * 255)),
        int(round(_lin_to_srgb(lg) * 255)),
        int(round(_lin_to_srgb(lb) * 255)),
    )


def rgb_to_hsl_deg(rgb: RGB) -> Tuple[float, float, float]:
    h, l, s = colorsys.rgb_to_hls(rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
    return (round(h * 360.0, 1), round(s * 100.0, 1), round(l * 100.0, 1))


def hsl_deg_to_rgb(h_deg: float, s_pct: float, l_pct: float) -> RGB:
    r, g, b = colorsys.hls_to_rgb((h_deg % 360.0) / 360.0, l_pct / 100.0, s_pct / 100.0)
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))


# ---------------------------------------------------------------------------
# Pure-stdlib PNG decoder (8-bit RGB, RGBA, Grayscale, Gray+Alpha, Indexed)
# ---------------------------------------------------------------------------

def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _read_png_pixels_stdlib(path: Path) -> Tuple[int, int, List[RGB]]:
    raw = path.read_bytes()
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Not a PNG file")

    pos = 8
    width = height = bit_depth = color_type = interlace = 0
    palette: List[RGB] = []
    idat = bytearray()

    while pos < len(raw):
        length, ctype = struct.unpack(">I4s", raw[pos : pos + 8])
        data = raw[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _comp, _filt, interlace = struct.unpack(
                ">IIBBBBB", data
            )
        elif ctype == b"PLTE":
            palette = [(data[i], data[i + 1], data[i + 2]) for i in range(0, len(data), 3)]
        elif ctype == b"IDAT":
            idat.extend(data)
        elif ctype == b"IEND":
            break

    if bit_depth != 8 or interlace != 0:
        raise NotImplementedError(
            f"Unsupported PNG format (bit_depth={bit_depth}, interlace={interlace}); install Pillow."
        )

    channels_map = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    if color_type not in channels_map:
        raise NotImplementedError(f"Unsupported PNG color_type={color_type}")
    bpp = channels_map[color_type]
    stride = width * bpp

    decomp = zlib.decompress(bytes(idat))
    prev = bytearray(stride)
    pixels: List[RGB] = []
    idx = 0

    for _y in range(height):
        filt = decomp[idx]
        idx += 1
        row = bytearray(decomp[idx : idx + stride])
        idx += stride

        if filt == 1:  # Sub
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif filt == 2:  # Up
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif filt == 3:  # Average
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:  # Paeth
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + _paeth(a, b, c)) & 0xFF
        elif filt != 0:
            raise ValueError(f"Unknown PNG filter {filt}")

        if color_type == 2:
            for i in range(0, stride, 3):
                pixels.append((row[i], row[i + 1], row[i + 2]))
        elif color_type == 6:
            for i in range(0, stride, 4):
                a = row[i + 3]
                if a >= 200:
                    pixels.append((row[i], row[i + 1], row[i + 2]))
        elif color_type == 3:
            for i in range(stride):
                pixels.append(palette[row[i]])
        elif color_type == 0:
            for i in range(stride):
                v = row[i]
                pixels.append((v, v, v))
        elif color_type == 4:
            for i in range(0, stride, 2):
                if row[i + 1] >= 200:
                    v = row[i]
                    pixels.append((v, v, v))
        prev = row

    return width, height, pixels


def read_image_pixels(path: Path) -> Tuple[int, int, List[RGB]]:
    try:
        return _read_png_pixels_stdlib(path)
    except Exception as stdlib_err:
        try:
            from PIL import Image  # type: ignore

            img = Image.open(path).convert("RGBA")
            w, h = img.size
            pix = [(r, g, b) for r, g, b, a in img.getdata() if a >= 200]
            return w, h, pix
        except ImportError as exc:
            raise RuntimeError(
                f"Stdlib PNG reader failed ({stdlib_err}) and Pillow is not installed."
            ) from exc


# ---------------------------------------------------------------------------
# Extraction, clustering, complement suggestion & mechanical palette audit
# ---------------------------------------------------------------------------

def extract_dominant_colors(
    pixels: Iterable[RGB],
    top_n: int = 8,
    merge_delta_e: float = 12.0,
    min_count: int = 12,
) -> Dict[str, object]:
    """Separate white background, crisp axis ink, gray curves, and chromatic curves."""
    counts = Counter(pixels)
    total = sum(counts.values())

    chromatic: Counter[RGB] = Counter()
    neutrals: Counter[RGB] = Counter()
    white_bg = 0

    for rgb, cnt in counts.items():
        r, g, b = rgb
        if r >= 242 and g >= 242 and b >= 242:
            white_bg += cnt
            continue
        mx, mn = max(r, g, b), min(r, g, b)
        sat = 0.0 if mx == 0 else (mx - mn) / mx
        h_deg, s_pct, l_pct = rgb_to_hsl_deg(rgb)
        # Drop pale anti-aliased edge halos blended with white background
        if l_pct > 68.0 and wcag_contrast_vs_white(rgb) < 2.5:
            continue
        if sat >= 0.25 and (mx - mn) >= 28:
            chromatic[rgb] += cnt
        elif mx <= 200:
            neutrals[rgb] += cnt

    def _hue_dist(h1: float, h2: float) -> float:
        d = abs(h1 - h2) % 360.0
        return min(d, 360.0 - d)

    def cluster_chromatic(counter: Counter[RGB], limit: int) -> List[Dict[str, object]]:
        # Group by hue similarity (<= 16 deg) so anti-aliased tints merge into their core stroke
        clusters: List[Dict[str, object]] = []
        # Prefer high-saturation, strong-contrast core pixels first
        ranked = sorted(
            counter.items(),
            key=lambda kv: (kv[1] * (1.0 + rgb_to_hsl_deg(kv[0])[1] / 100.0)),
            reverse=True,
        )
        for rgb, cnt in ranked:
            if cnt < min_count and clusters:
                continue
            h, s, l = rgb_to_hsl_deg(rgb)
            placed = False
            for cl in clusters:
                ch, cs, cl_l = cl["hsl"]
                if _hue_dist(h, ch) <= 16.0 or delta_e76(rgb, cl["core_rgb"]) <= merge_delta_e:
                    cl["cluster_pixels"] += cnt
                    # Promote deeper/more-saturated true stroke pixel over pale halo
                    if (s >= cs - 5.0 and l < cl_l and cnt >= max(min_count, cl["core_pixels"] // 4)):
                        cl["core_rgb"] = rgb
                        cl["hex"] = rgb_to_hex(rgb)
                        cl["core_pixels"] = cnt
                        cl["hsl"] = (h, s, l)
                        cl["wcag_vs_white"] = round(wcag_contrast_vs_white(rgb), 2)
                    placed = True
                    break
            if not placed:
                clusters.append(
                    {
                        "hex": rgb_to_hex(rgb),
                        "core_rgb": rgb,
                        "core_pixels": cnt,
                        "cluster_pixels": cnt,
                        "hsl": (h, s, l),
                        "wcag_vs_white": round(wcag_contrast_vs_white(rgb), 2),
                    }
                )
        clusters.sort(key=lambda c: (-c["cluster_pixels"], -c["core_pixels"]))
        return clusters[:limit]

    def cluster_neutrals(counter: Counter[RGB], de_thresh: float, limit: int) -> List[Dict[str, object]]:
        clusters: List[Dict[str, object]] = []
        for rgb, cnt in counter.most_common():
            if cnt < min_count and clusters:
                break
            placed = False
            for cl in clusters:
                if delta_e76(rgb, cl["core_rgb"]) <= de_thresh:
                    cl["cluster_pixels"] += cnt
                    placed = True
                    break
            if not placed:
                h, s, l = rgb_to_hsl_deg(rgb)
                clusters.append(
                    {
                        "hex": rgb_to_hex(rgb),
                        "core_rgb": rgb,
                        "core_pixels": cnt,
                        "cluster_pixels": cnt,
                        "hsl": (h, s, l),
                        "wcag_vs_white": round(wcag_contrast_vs_white(rgb), 2),
                    }
                )
            if len(clusters) >= limit * 3:
                break
        clusters.sort(key=lambda c: (-c["cluster_pixels"], -c["core_pixels"]))
        return clusters[:limit]

    chrom_clusters = cluster_chromatic(chromatic, top_n)
    neut_clusters = cluster_neutrals(neutrals, 10.0, 5)

    for cl in chrom_clusters + neut_clusters:
        cl.pop("core_rgb", None)

    return {
        "total_pixels": total,
        "white_bg_pct": round(100.0 * white_bg / max(total, 1), 1),
        "chromatic_primaries": chrom_clusters,
        "neutral_inks_and_baselines": neut_clusters,
    }


def suggest_complements(hex_list: List[str]) -> List[Dict[str, object]]:
    """Generate 180-deg complementary & split-complementary accent candidates."""
    existing = [hex_to_rgb(h) for h in hex_list]
    suggestions: List[Dict[str, object]] = []
    seen_hex = set(rgb_to_hex(rgb) for rgb in existing)

    for h_str in hex_list:
        rgb = hex_to_rgb(h_str)
        h, s, l = rgb_to_hsl_deg(rgb)
        if s < 18.0:
            continue  # Skip achromatic charcoal/black
        # Keep publication-ready saturation & print luminance
        target_s = max(50.0, min(78.0, s * 0.85))
        target_l = max(36.0, min(50.0, l * 0.88))
        for label, shift in (
            ("180° direct complement", 180.0),
            ("+150° split-complement", 150.0),
            ("-150° split-complement", 210.0),
        ):
            # Darken lightness automatically until print contrast against white reaches >= 3.0
            cand_l = target_l
            cand_rgb = hsl_deg_to_rgb(h + shift, target_s, cand_l)
            while wcag_contrast_vs_white(cand_rgb) < 3.0 and cand_l > 22.0:
                cand_l -= 3.0
                cand_rgb = hsl_deg_to_rgb(h + shift, target_s, cand_l)
            cand_hex = rgb_to_hex(cand_rgb)
            if cand_hex in seen_hex:
                continue
            min_de = min(delta_e76(cand_rgb, ex) for ex in existing)
            min_cvd = min(
                delta_e76(simulate_cvd(cand_rgb, m), simulate_cvd(ex, m))
                for m in ("protanopia", "deuteranopia", "tritanopia")
                for ex in existing
            )
            seen_hex.add(cand_hex)
            suggestions.append(
                {
                    "hex": cand_hex,
                    "source": rgb_to_hex(rgb),
                    "relation": label,
                    "hsl": rgb_to_hsl_deg(cand_rgb),
                    "min_delta_e": round(min_de, 1),
                    "min_cvd_delta_e": round(min_cvd, 1),
                    "wcag_vs_white": round(wcag_contrast_vs_white(cand_rgb), 2),
                }
            )

    # Also evaluate classic curated 4th-accent anchors (Amethyst Violet, Emerald, Teal, Amber)
    curated = [
        ("#8B46C8", "Curated Amethyst Violet (Architecture A)"),
        ("#1CA35A", "Curated Emerald Green (Origin Candy)"),
        ("#009E8E", "Curated Teal Jade (CVD-safe cool)"),
        ("#E08A00", "Curated Amber Gold (CVD-safe warm)"),
    ]
    for c_hex, label in curated:
        if c_hex in seen_hex:
            continue
        c_rgb = hex_to_rgb(c_hex)
        min_de = min(delta_e76(c_rgb, ex) for ex in existing)
        min_cvd = min(
            delta_e76(simulate_cvd(c_rgb, m), simulate_cvd(ex, m))
            for m in ("protanopia", "deuteranopia", "tritanopia")
            for ex in existing
        )
        suggestions.append(
            {
                "hex": c_hex,
                "source": "curated",
                "relation": label,
                "hsl": rgb_to_hsl_deg(c_rgb),
                "min_delta_e": round(min_de, 1),
                "min_cvd_delta_e": round(min_cvd, 1),
                "wcag_vs_white": round(wcag_contrast_vs_white(c_rgb), 2),
            }
        )

    suggestions.sort(key=lambda x: (-x["min_cvd_delta_e"], -x["min_delta_e"]))
    return suggestions


def audit_palette(hex_list: List[str]) -> Dict[str, object]:
    """Mechanical palette audit (inspired by narenp12/figure-gate): dE, CVD, Grayscale, WCAG."""
    rgbs = [hex_to_rgb(h) for h in hex_list]
    norm_hex = [rgb_to_hex(c) for c in rgbs]

    per_color = []
    for h, rgb in zip(norm_hex, rgbs):
        L, a, b = rgb_to_lab(rgb)
        wcag = wcag_contrast_vs_white(rgb)
        status = "PASS" if wcag >= 3.0 else ("WARN" if wcag >= 2.2 else "FAIL")
        per_color.append(
            {
                "hex": h,
                "L_star": round(L, 1),
                "hsl": rgb_to_hsl_deg(rgb),
                "wcag_vs_white": round(wcag, 2),
                "white_contrast_status": status,
            }
        )

    pairs = []
    overall_fail = False
    overall_warn = False
    for i in range(len(rgbs)):
        for j in range(i + 1, len(rgbs)):
            de_norm = delta_e76(rgbs[i], rgbs[j])
            de_prot = delta_e76(simulate_cvd(rgbs[i], "protanopia"), simulate_cvd(rgbs[j], "protanopia"))
            de_deut = delta_e76(simulate_cvd(rgbs[i], "deuteranopia"), simulate_cvd(rgbs[j], "deuteranopia"))
            de_trit = delta_e76(simulate_cvd(rgbs[i], "tritanopia"), simulate_cvd(rgbs[j], "tritanopia"))
            dL = abs(rgb_to_lab(rgbs[i])[0] - rgb_to_lab(rgbs[j])[0])
            worst_cvd = min(de_prot, de_deut, de_trit)

            if de_norm < 18.0 or worst_cvd < 10.0:
                status = "FAIL"
                overall_fail = True
            elif worst_cvd < 18.0 or dL < 10.0:
                status = "WARN"
                overall_warn = True
            else:
                status = "PASS"

            notes = []
            if worst_cvd < 18.0:
                notes.append("pair markers/linestyle for CVD")
            if dL < 10.0:
                notes.append("similar grayscale L* -> reinforce with dash/marker")
            pairs.append(
                {
                    "pair": f"{norm_hex[i]} vs {norm_hex[j]}",
                    "delta_e": round(de_norm, 1),
                    "protan_de": round(de_prot, 1),
                    "deutan_de": round(de_deut, 1),
                    "tritan_de": round(de_trit, 1),
                    "grayscale_dL": round(dL, 1),
                    "status": status,
                    "advice": "; ".join(notes) if notes else "clean separation",
                }
            )

    verdict = "FAIL" if overall_fail else ("WARN" if overall_warn else "PASS")
    return {"verdict": verdict, "colors": per_color, "pairs": pairs}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract exact hex palettes from plot PNGs, generate complements, and run CVD/grayscale audits."
    )
    parser.add_argument("--image", type=Path, help="Path to a reference plot PNG (or JPG/WebP if Pillow installed).")
    parser.add_argument("--top", type=int, default=8, help="Max chromatic clusters to report (default: 8).")
    parser.add_argument("--complements", type=str, help="Comma-separated hexes to generate complementary accents for.")
    parser.add_argument("--audit", type=str, help="Comma-separated hexes to audit (dE, CVD, grayscale L*, WCAG).")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")
    args = parser.parse_args()

    if not args.image and not args.complements and not args.audit:
        parser.print_help()
        return 1

    out: Dict[str, object] = {}

    if args.image:
        w, h, pixels = read_image_pixels(args.image)
        extracted = extract_dominant_colors(pixels, top_n=args.top)
        extracted["image"] = str(args.image)
        extracted["dimensions"] = [w, h]
        out["extracted"] = extracted
        if not args.complements:
            auto_hexes = [c["hex"] for c in extracted["chromatic_primaries"][:4]]
            if extracted["neutral_inks_and_baselines"]:
                # Include dominant non-black charcoal baseline if present
                for nc in extracted["neutral_inks_and_baselines"]:
                    if 20.0 <= nc["hsl"][2] <= 60.0:
                        auto_hexes.insert(0, nc["hex"])
                        break
            if auto_hexes:
                out["suggested_complements"] = suggest_complements(auto_hexes)[:8]

    if args.complements:
        hexes = [s.strip() for s in args.complements.split(",") if s.strip()]
        out["suggested_complements"] = suggest_complements(hexes)

    if args.audit:
        hexes = [s.strip() for s in args.audit.split(",") if s.strip()]
        out["audit"] = audit_palette(hexes)

    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    # Pretty console report
    if "extracted" in out:
        ex = out["extracted"]
        print(f"=== Extracted Palette: {ex['image']} ({ex['dimensions'][0]}x{ex['dimensions'][1]}, white bg {ex['white_bg_pct']}%) ===")
        print("\n[Chromatic Curves / Series]")
        for i, c in enumerate(ex["chromatic_primaries"], 1):
            print(
                f"  {i}. {c['hex']}  HSL={c['hsl']}  WCAG_vs_white={c['wcag_vs_white']:<4}  "
                f"(core={c['core_pixels']}, cluster={c['cluster_pixels']} px)"
            )
        print("\n[Neutral Axis Inks & Charcoal Baselines]")
        for i, c in enumerate(ex["neutral_inks_and_baselines"], 1):
            role = "axis/text ink" if c["hsl"][2] < 18 else "baseline charcoal"
            print(
                f"  {i}. {c['hex']}  HSL={c['hsl']}  WCAG_vs_white={c['wcag_vs_white']:<4}  "
                f"role≈{role} (cluster={c['cluster_pixels']} px)"
            )

    if "suggested_complements" in out:
        print("\n=== Suggested 4th/5th Complementary Accents (ranked by worst-case CVD ΔE) ===")
        for c in out["suggested_complements"][:8]:
            print(
                f"  {c['hex']}  minΔE={c['min_delta_e']:<5}  minCVD_ΔE={c['min_cvd_delta_e']:<5}  "
                f"WCAG={c['wcag_vs_white']:<4}  [{c['relation']} of {c['source']}]"
            )

    if "audit" in out:
        au = out["audit"]
        print(f"\n=== Mechanical Palette Audit (Verdict: {au['verdict']}) ===")
        for c in au["colors"]:
            print(
                f"  {c['hex']}  L*={c['L_star']:<5}  WCAG_vs_white={c['wcag_vs_white']:<4} "
                f"[{c['white_contrast_status']}]"
            )
        print("\n  Pairwise Separation (Normal ΔE / Protan / Deutan / Tritan / Grayscale |ΔL*|):")
        for p in au["pairs"]:
            print(
                f"  [{p['status']:<4}] {p['pair']}  ΔE={p['delta_e']:<5} "
                f"(P={p['protan_de']:<4} D={p['deutan_de']:<4} T={p['tritan_de']:<4})  "
                f"|ΔL*|={p['grayscale_dL']:<4}  -> {p['advice']}"
            )

    return 0


if __name__ == "__main__":
    sys.exit(main())
