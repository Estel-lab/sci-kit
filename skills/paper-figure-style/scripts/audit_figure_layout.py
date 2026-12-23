#!/usr/bin/env python3
"""Object-level Matplotlib & exported PNG mechanical layout gate (inspired by figure-gate).

Catches common print-figure defects programmatically BEFORE manual visual QA:
  1. FONT-FLOOR      : Any visible text smaller than venue floor (default 6.0 pt; APS 7.5 pt)
  2. CANVAS-CLIPPING : Text, axis label, or legend extending past the figure boundary
  3. TEXT-OVERLAP    : Colliding visible text artists inside an axes or figure
  4. LEGEND-OVERLAP  : Legend colliding with axis labels or panel tags
  5. NO-PRINT-TITLE  : Non-empty ax.set_title() inside print figure (belongs in caption)
  6. BAR-ZERO-ORIGIN : Bar plot whose magnitude axis does not include 0 (Tier 1 Integrity)
  7. PRINT-WIDTH     : Default Matplotlib 6.4x4.8 in canvas left unchanged

Usage:
  # Mode A — Wrap and audit any existing Matplotlib plotting script without modifying it:
  python3 audit_figure_layout.py --run-script make_fig1.py --venue aps

  # Mode B — Audit exported PNGs (DPI, physical print width in mm, edge-clipping):
  python3 audit_figure_layout.py --png final/Fig1.png --expected-dpi 600 --min-width-mm 80

  # Mode C — Import inside your plotting script before fig.savefig(...):
  from audit_figure_layout import audit_figure, print_report
  report = audit_figure(fig, venue="aps")
"""

from __future__ import annotations

import argparse
import json
import runpy
import sys
import warnings
from pathlib import Path
from typing import Any

VENUE_MIN_FONT = {
    "default": 6.0,
    "nature": 5.5,
    "ieee": 6.5,
    "iop": 6.5,
    "aps": 7.5,
    "prl": 7.5,
}


def _bbox_overlap_ratio(b1: tuple[float, float, float, float], b2: tuple[float, float, float, float]) -> float:
    x0 = max(b1[0], b2[0])
    y0 = max(b1[1], b2[1])
    x1 = min(b1[2], b2[2])
    y1 = min(b1[3], b2[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    inter = (x1 - x0) * (y1 - y0)
    a1 = max(1e-9, (b1[2] - b1[0]) * (b1[3] - b1[1]))
    a2 = max(1e-9, (b2[2] - b2[0]) * (b2[3] - b2[1]))
    return inter / min(a1, a2)


def _add_finding(findings: list[dict[str, Any]], rule: str, severity: str, location: str, message: str) -> None:
    findings.append({"rule": rule, "severity": severity, "location": location, "message": message})


def audit_figure(
    fig: Any,
    *,
    venue: str = "default",
    min_font_pt: float | None = None,
    allow_titles: bool = False,
    name: str = "figure",
) -> dict[str, Any]:
    """Run object-level layout, typography, clipping, overlap, and Tier-1 checks on a Matplotlib Figure."""
    floor_pt = min_font_pt if min_font_pt is not None else VENUE_MIN_FONT.get(venue.lower(), 6.0)
    findings: list[dict[str, Any]] = []

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    w_in, h_in = fig.get_size_inches()
    dpi = float(fig.dpi)
    w_px, h_px = w_in * dpi, h_in * dpi
    w_mm, h_mm = w_in * 25.4, h_in * 25.4

    # Check 7: Default Matplotlib 6.4 x 4.8 in canvas warning
    if abs(w_in - 6.4) < 0.05 and abs(h_in - 4.8) < 0.05:
        _add_finding(
            findings,
            "PRINT-WIDTH",
            "WARN",
            name,
            "Figure uses Matplotlib default 6.4x4.8 in (162.6x121.9 mm); set explicit journal column width.",
        )

    all_text_boxes: list[tuple[str, str, tuple[float, float, float, float], float]] = []

    def inspect_text(txt: Any, loc: str) -> None:
        if not txt.get_visible():
            return
        s = (txt.get_text() or "").strip()
        if not s:
            return
        fs = float(txt.get_fontsize())
        if fs + 1e-6 < floor_pt:
            _add_finding(
                findings,
                "FONT-FLOOR",
                "FAIL",
                loc,
                f"Text '{s[:32]}' is {fs:.1f} pt (< {floor_pt:.1f} pt floor for venue='{venue}').",
            )
        try:
            bb = txt.get_window_extent(renderer=renderer)
        except Exception:
            return
        if bb.width <= 0.5 or bb.height <= 0.5:
            return
        box = (float(bb.x0), float(bb.y0), float(bb.x1), float(bb.y1))
        margin_tol = 1.5  # px tolerance
        if box[0] < -margin_tol or box[1] < -margin_tol or box[2] > w_px + margin_tol or box[3] > h_px + margin_tol:
            _add_finding(
                findings,
                "CANVAS-CLIPPING",
                "FAIL",
                loc,
                f"Text '{s[:32]}' extends outside canvas bounds ({box[0]:.0f},{box[1]:.0f},{box[2]:.0f},{box[3]:.0f} vs {w_px:.0f}x{h_px:.0f} px).",
            )
        all_text_boxes.append((loc, s[:28], box, fs))

    for idx, t in enumerate(fig.texts):
        inspect_text(t, f"{name}:fig.text[{idx}]")

    for ai, ax in enumerate(fig.axes):
        if not ax.get_visible():
            continue
        ax_tag = f"{name}:ax[{ai}]"

        # Check 5: Print title anti-pattern
        if not allow_titles and (ax.get_title() or "").strip():
            _add_finding(
                findings,
                "NO-PRINT-TITLE",
                "WARN",
                ax_tag,
                f"Axes has inside title '{ax.get_title()[:40]}'; move titles into the manuscript caption.",
            )

        # Inspect labels, ticks (strictly within axis view limits to ignore Matplotlib off-axis ghost ticks), annotations
        inspect_text(ax.xaxis.label, f"{ax_tag}.xlabel")
        inspect_text(ax.yaxis.label, f"{ax_tag}.ylabel")
        inspect_text(ax.title, f"{ax_tag}.title")
        xlo, xhi = sorted(ax.get_xlim())
        ylo, yhi = sorted(ax.get_ylim())
        xpad = max(1e-9, abs(xhi - xlo) * 1e-6)
        ypad = max(1e-9, abs(yhi - ylo) * 1e-6)
        for ti, tk in enumerate(ax.get_xticklabels()):
            tx = tk.get_position()[0]
            if xlo - xpad <= tx <= xhi + xpad:
                inspect_text(tk, f"{ax_tag}.xtick[{ti}]")
        for ti, tk in enumerate(ax.get_yticklabels()):
            ty = tk.get_position()[1]
            if ylo - ypad <= ty <= yhi + ypad:
                inspect_text(tk, f"{ax_tag}.ytick[{ti}]")
        for ti, t in enumerate(ax.texts):
            inspect_text(t, f"{ax_tag}.text[{ti}]")

        # Legend checks
        leg = ax.get_legend()
        if leg is not None and leg.get_visible():
            for li, lt in enumerate(leg.get_texts()):
                inspect_text(lt, f"{ax_tag}.legend[{li}]")
            try:
                lbb = leg.get_window_extent(renderer=renderer)
                lbox = (float(lbb.x0), float(lbb.y0), float(lbb.x1), float(lbb.y1))
                if lbox[0] < -1.5 or lbox[1] < -1.5 or lbox[2] > w_px + 1.5 or lbox[3] > h_px + 1.5:
                    _add_finding(findings, "CANVAS-CLIPPING", "FAIL", f"{ax_tag}.legend", "Legend extends outside canvas bounds.")
                for loc, s, tbox, _ in all_text_boxes:
                    if ".legend[" in loc or not loc.startswith(ax_tag):
                        continue
                    if _bbox_overlap_ratio(lbox, tbox) > 0.15:
                        _add_finding(
                            findings,
                            "LEGEND-OVERLAP",
                            "WARN",
                            f"{ax_tag}.legend",
                            f"Legend overlaps {loc} ('{s}').",
                        )
                        break
            except Exception:
                pass

        # Check 6: Bar-chart zero origin (Tier 1 Integrity)
        for container in getattr(ax, "containers", []):
            patches = getattr(container, "patches", None)
            if not patches:
                continue
            from matplotlib.patches import Rectangle

            rects = [p for p in patches if isinstance(p, Rectangle)]
            if not rects:
                continue
            ys = [r.get_y() for r in rects]
            xs = [r.get_x() for r in rects]
            if all(abs(y) < 1e-9 for y in ys):
                lo, hi = ax.get_ylim()
                if min(lo, hi) > 0 or max(lo, hi) < 0:
                    _add_finding(
                        findings,
                        "BAR-ZERO-ORIGIN",
                        "FAIL",
                        ax_tag,
                        f"Vertical bar chart y-axis [{lo:.3g}, {hi:.3g}] excludes 0 (Tier 1 Integrity violation).",
                    )
            elif all(abs(x) < 1e-9 for x in xs):
                lo, hi = ax.get_xlim()
                if min(lo, hi) > 0 or max(lo, hi) < 0:
                    _add_finding(
                        findings,
                        "BAR-ZERO-ORIGIN",
                        "FAIL",
                        ax_tag,
                        f"Horizontal bar chart x-axis [{lo:.3g}, {hi:.3g}] excludes 0 (Tier 1 Integrity violation).",
                    )

    # Check 3: Pairwise text overlap
    n_txt = len(all_text_boxes)
    for i in range(n_txt):
        loc1, s1, b1, _ = all_text_boxes[i]
        for j in range(i + 1, n_txt):
            loc2, s2, b2, _ = all_text_boxes[j]
            # Ignore sibling legend entries (Matplotlib spaces them tightly)
            if ".legend[" in loc1 and ".legend[" in loc2:
                continue
            ratio = _bbox_overlap_ratio(b1, b2)
            if ratio > 0.18:
                _add_finding(
                    findings,
                    "TEXT-OVERLAP",
                    "FAIL",
                    f"{loc1} <-> {loc2}",
                    f"Overlapping text ({ratio*100:.0f}%): '{s1}' collides with '{s2}'.",
                )

    fails = sum(1 for f in findings if f["severity"] == "FAIL")
    warns = sum(1 for f in findings if f["severity"] == "WARN")
    return {
        "target": name,
        "mode": "matplotlib",
        "size_mm": [round(w_mm, 1), round(h_mm, 1)],
        "dpi": dpi,
        "venue": venue,
        "min_font_pt": floor_pt,
        "verdict": "FAIL" if fails else ("WARN" if warns else "PASS"),
        "counts": {"FAIL": fails, "WARN": warns},
        "findings": findings,
    }


def audit_png(
    png_path: Path,
    *,
    expected_dpi: int = 600,
    min_width_mm: float = 75.0,
    max_width_mm: float = 195.0,
) -> dict[str, Any]:
    """Raster-level check on an exported PNG (DPI metadata, print width in mm, edge-clipping)."""
    import numpy as np
    from PIL import Image

    findings: list[dict[str, Any]] = []
    im = Image.open(png_path)
    w_px, h_px = im.size
    dpi_info = im.info.get("dpi")
    dpi_x = float(dpi_info[0]) if isinstance(dpi_info, (tuple, list)) and dpi_info else None
    w_mm = round((w_px / dpi_x) * 25.4, 1) if dpi_x and dpi_x > 0 else None
    h_mm = round((h_px / dpi_x) * 25.4, 1) if dpi_x and dpi_x > 0 else None

    if dpi_x is None:
        _add_finding(findings, "PNG-DPI-MISSING", "WARN", png_path.name, "PNG has no embedded DPI metadata.")
    elif dpi_x + 1 < expected_dpi:
        _add_finding(
            findings,
            "PNG-DPI-LOW",
            "FAIL",
            png_path.name,
            f"PNG DPI is {dpi_x:.0f} (< {expected_dpi} expected print DPI).",
        )

    if w_mm is not None and not (min_width_mm <= w_mm <= max_width_mm):
        _add_finding(
            findings,
            "PNG-PRINT-WIDTH",
            "WARN",
            png_path.name,
            f"Physical width {w_mm:.1f} mm outside typical journal bounds [{min_width_mm:.0f}, {max_width_mm:.0f}] mm.",
        )

    # Edge-clipping check: dark non-white ink touching outermost 1-px frame
    rgb = np.asarray(im.convert("RGB"), dtype=np.uint8)
    edges = {
        "top": rgb[0, :, :],
        "bottom": rgb[-1, :, :],
        "left": rgb[:, 0, :],
        "right": rgb[:, -1, :],
    }
    clipped_edges = []
    for side, arr in edges.items():
        # Non-white pixel: any channel < 235
        ink = np.any(arr < 235, axis=-1)
        if int(ink.sum()) >= 3:
            clipped_edges.append(f"{side}({int(ink.sum())}px)")
    if clipped_edges:
        _add_finding(
            findings,
            "PNG-EDGE-CLIPPING",
            "FAIL",
            png_path.name,
            f"Non-white ink touches outer 1-px border on {', '.join(clipped_edges)} (possible clipped label/spine).",
        )

    fails = sum(1 for f in findings if f["severity"] == "FAIL")
    warns = sum(1 for f in findings if f["severity"] == "WARN")
    return {
        "target": str(png_path),
        "mode": "png",
        "pixels": [w_px, h_px],
        "dpi": dpi_x,
        "size_mm": [w_mm, h_mm] if w_mm is not None else None,
        "verdict": "FAIL" if fails else ("WARN" if warns else "PASS"),
        "counts": {"FAIL": fails, "WARN": warns},
        "findings": findings,
    }


def run_script_with_gate(
    script_path: Path,
    *,
    venue: str = "default",
    min_font_pt: float | None = None,
    allow_titles: bool = False,
    fail_on_font_warning: bool = True,
) -> list[dict[str, Any]]:
    """Execute a Matplotlib script under Agg and audit every Figure passed to savefig()."""
    import matplotlib

    matplotlib.use("Agg", force=True)
    from matplotlib.figure import Figure

    reports: list[dict[str, Any]] = []
    orig_savefig = Figure.savefig

    def hooked_savefig(self: Any, fname: Any, *args: Any, **kwargs: Any) -> Any:
        label = str(fname) if isinstance(fname, (str, Path)) else f"figure_{len(reports) + 1}"
        rep = audit_figure(
            self,
            venue=venue,
            min_font_pt=min_font_pt,
            allow_titles=allow_titles,
            name=Path(label).name if isinstance(fname, (str, Path)) else label,
        )
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            res = orig_savefig(self, fname, *args, **kwargs)
        if fail_on_font_warning:
            glyph_warns = [str(w.message) for w in caught if "missing from font" in str(w.message).lower()]
            for msg in glyph_warns:
                _add_finding(rep["findings"], "FONT-MISSING-GLYPH", "FAIL", rep["target"], msg)
            if glyph_warns:
                rep["counts"]["FAIL"] = sum(1 for f in rep["findings"] if f["severity"] == "FAIL")
                rep["verdict"] = "FAIL"
        reports.append(rep)
        return res

    Figure.savefig = hooked_savefig  # type: ignore[method-assign]
    sys_path_added = str(script_path.parent.resolve())
    sys.path.insert(0, sys_path_added)
    try:
        runpy.run_path(str(script_path), run_name="__main__")
    finally:
        Figure.savefig = orig_savefig  # type: ignore[method-assign]
        if sys_path_added in sys.path:
            sys.path.remove(sys_path_added)
    return reports


def format_reports(reports: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for rep in reports:
        sz = f"{rep['size_mm'][0]}x{rep['size_mm'][1]} mm" if rep.get("size_mm") else "unknown mm"
        lines.append(
            f"## Figure Gate [{rep['verdict']}]: `{rep['target']}` ({sz}, dpi={rep.get('dpi')}) "
            f"— FAIL={rep['counts']['FAIL']}, WARN={rep['counts']['WARN']}"
        )
        if not rep["findings"]:
            lines.append("- All mechanical layout checks passed.")
        else:
            for f in rep["findings"]:
                lines.append(f"- [{f['severity']}] `{f['rule']}` ({f['location']}): {f['message']}")
        lines.append("")
    return "\n".join(lines).strip()


def main() -> int:
    ap = argparse.ArgumentParser(description="Mechanical Matplotlib object & exported PNG layout gate.")
    ap.add_argument("--run-script", type=Path, help="Run a Matplotlib script and audit every Figure.savefig() call.")
    ap.add_argument("--png", type=Path, nargs="+", help="Audit one or more exported PNG files (DPI, mm width, edge-clipping).")
    ap.add_argument("--venue", default="default", choices=sorted(VENUE_MIN_FONT.keys()), help="Venue font floor preset.")
    ap.add_argument("--min-font-pt", type=float, default=None, help="Explicit font floor in pt (overrides --venue).")
    ap.add_argument("--allow-titles", action="store_true", help="Do not warn on ax.set_title().")
    ap.add_argument("--fail-on-font-warning", action="store_true", default=True, help="Treat Matplotlib `Glyph ... missing from font` warnings during --run-script as FAIL (default: on).")
    ap.add_argument("--allow-font-warning", action="store_true", help="Opt out of failing on Matplotlib missing-glyph warnings.")
    ap.add_argument("--expected-dpi", type=int, default=600, help="Expected minimum PNG DPI (default: 600).")
    ap.add_argument("--min-width-mm", type=float, default=75.0, help="Expected min PNG physical width in mm.")
    ap.add_argument("--max-width-mm", type=float, default=195.0, help="Expected max PNG physical width in mm.")
    ap.add_argument("--sheet", type=Path, default=None, metavar="OUT_DIR", help="Tier-2 final QA: also run bin/audit-visual --profile figure --sheet --out-dir OUT_DIR on --png files.")
    ap.add_argument("--ref", type=Path, nargs="*", default=[], help="Optional reference PNG(s) passed to audit-visual when --sheet is set.")
    ap.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output.")
    args = ap.parse_args()

    reports: list[dict[str, Any]] = []
    if args.run_script:
        if not args.run_script.is_file():
            print(f"Script not found: {args.run_script}", file=sys.stderr)
            return 2
        reports.extend(
            run_script_with_gate(
                args.run_script,
                venue=args.venue,
                min_font_pt=args.min_font_pt,
                allow_titles=args.allow_titles,
                fail_on_font_warning=bool(args.fail_on_font_warning and not args.allow_font_warning),
            )
        )
    if args.png:
        for p in args.png:
            if not p.is_file():
                print(f"PNG not found: {p}", file=sys.stderr)
                return 2
            reports.append(
                audit_png(
                    p,
                    expected_dpi=args.expected_dpi,
                    min_width_mm=args.min_width_mm,
                    max_width_mm=args.max_width_mm,
                )
            )
    if not reports:
        ap.print_help(sys.stderr)
        return 2

    if args.as_json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        print(format_reports(reports))

    visual_rc = 0
    if args.sheet and args.png:
        import subprocess

        av_bin = Path(__file__).resolve().parents[3] / "bin" / "audit-visual"
        if av_bin.is_file():
            cmd = [str(av_bin), *[str(p) for p in args.png], "--profile", "figure", "--sheet", "--out-dir", str(args.sheet)]
            if args.ref:
                cmd.extend(["--ref", *[str(r) for r in args.ref]])
            proc = subprocess.run(cmd)
            if proc.returncode == 1:
                visual_rc = 1

    return 1 if (any(r["verdict"] == "FAIL" for r in reports) or visual_rc != 0) else 0


if __name__ == "__main__":
    sys.exit(main())
