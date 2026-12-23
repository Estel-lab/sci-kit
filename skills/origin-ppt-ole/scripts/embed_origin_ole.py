#!/usr/bin/env python3
r"""
Generic Batch OriginPro -> PowerPoint Live Double-Clickable OLE Embedder (Windows COM).

Embeds OriginPro graph pages directly as live `Origin95.Graph` OLE objects into
existing PowerPoint (.pptx) slides so double-clicking any embedded plot opens
OriginPro natively for editing.

Battle-tested engineering safeguards baked in:
  1. Stages WSL UNC paths (\\wsl.localhost\...) to local Windows Temp before COM access.
  2. Launches & opens OriginPro BEFORE PowerPoint COM (avoids clipboard lock contention).
  3. Uses true OLE copy (`gr.method_int("copy", "OLE")`), NEVER EMF-only CopyPage or copy -p.
  4. Clears & polls Windows clipboard until `Embed Source` / `Origin Copy Page` arrives.
  5. Automatic duplicate-window fallback (`win -a <g>; win -d <dup>;`) when a graph returns 0.
  6. Preserves native aspect ratio inside target bounding box (left/top/width/height in inches).
  7. Per-slide `pres.Save()`, settle pause, and safe `pres.Close()` retry.
  8. Automatic ZIP audit (`ppt/embeddings/oleObject*.bin` count + `Origin95.Graph` ProgID).
  9. Optional PowerPoint slide PNG export (`--export-qa-dir`) for 3-way visual QA.

Run on Windows Python (e.g. from WSL):
  /mnt/c/Users/<user>/miniconda3/python.exe \
    '\\wsl.localhost\<Distro>\home\<user>\.agents\skills\origin-ppt-ole\scripts\embed_origin_ole.py' \
    --config ole_jobs.json < /dev/null

Validate a JSON config on Linux/WSL without Windows COM:
  python3 embed_origin_ole.py --config ole_jobs.json --validate-only

JSON config schema:
{
  "backup_dir": "C:\\path\\to\\backups",          // optional
  "export_qa_dir": "C:\\Temp\\ppt_ole_qa",        // optional
  "decks": [
    {
      "pptx": "\\\\wsl.localhost\\Ubuntu-26.04\\...\\deck.pptx",
      "out_pptx": "\\\\wsl.localhost\\Ubuntu-26.04\\...\\deck.pptx", // optional (default: in-place)
      "items": [
        {
          "slide": 5,                              // 1-indexed PowerPoint slide number
          "opju": "\\\\wsl.localhost\\Ubuntu-26.04\\...\\OptionB_Figures.opju",
          "graph": "Fig1",                         // Origin graph page short name
          "box_in": [0.35, 1.05, 8.20, 5.80],      // [left, top, width, height] in inches
          "preserve_aspect": true,                 // optional (default true)
          "replace_overlap": true,                 // optional (default true): remove overlapping Picture/OLE
          "zorder": "keep"                         // optional: "keep" | "send_to_back" | "bring_to_front"
        }
      ]
    }
  ]
}
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import time
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PT_PER_IN = 72.0
PP_PASTE_OLE_OBJECT = 10
MSO_EMBEDDED_OLE = 7
MSO_PICTURE = 13


def validate_config(cfg: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    decks = cfg.get("decks")
    if not isinstance(decks, list) or not decks:
        return ["Config must contain a non-empty 'decks' list."]

    for di, deck in enumerate(decks):
        if not deck.get("pptx"):
            errors.append(f"decks[{di}]: missing 'pptx'.")
        items = deck.get("items")
        if not isinstance(items, list) or not items:
            errors.append(f"decks[{di}]: missing or empty 'items'.")
            continue
        for ii, it in enumerate(items):
            for req in ("slide", "opju", "graph", "box_in"):
                if req not in it:
                    errors.append(f"decks[{di}].items[{ii}]: missing '{req}'.")
            if "slide" in it and (not isinstance(it["slide"], int) or it["slide"] < 1):
                errors.append(f"decks[{di}].items[{ii}]: 'slide' must be a 1-based int.")
            box = it.get("box_in")
            if not (isinstance(box, list) and len(box) == 4 and all(isinstance(v, (int, float)) for v in box)):
                errors.append(f"decks[{di}].items[{ii}]: 'box_in' must be [left, top, width, height] in inches.")
            elif box[2] <= 0 or box[3] <= 0:
                errors.append(f"decks[{di}].items[{ii}]: width and height in 'box_in' must be > 0.")
    return errors


def inspect_pptx_ole_zip(pptx_path: Path) -> Dict[str, Any]:
    """Verify embedded OLE binaries and ProgIDs directly inside the .pptx ZIP archive."""
    with zipfile.ZipFile(pptx_path, "r") as zf:
        names = zf.namelist()
        ole_bins = sorted(n for n in names if n.startswith("ppt/embeddings/oleObject") and n.endswith(".bin"))
        prog_ids: List[Tuple[str, str]] = []
        for n in sorted(names):
            if re.match(r"^ppt/slides/slide\d+\.xml$", n):
                xml = zf.read(n).decode("utf-8", errors="ignore")
                for m in re.finditer(r'progId="([^"]+)"', xml):
                    prog_ids.append((n, m.group(1)))
    return {
        "pptx": str(pptx_path),
        "size_kb": round(pptx_path.stat().st_size / 1024.0, 1),
        "ole_bin_count": len(ole_bins),
        "prog_ids": prog_ids,
    }


def _boxes_overlap(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float], thresh: float = 0.25) -> bool:
    ax1, ay1, ax2, ay2 = a[0], a[1], a[0] + a[2], a[1] + a[3]
    bx1, by1, bx2, by2 = b[0], b[1], b[0] + b[2], b[1] + b[3]
    ix = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    iy = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = ix * iy
    area_b = max(1e-6, b[2] * b[3])
    area_a = max(1e-6, a[2] * a[3])
    return (inter / min(area_a, area_b)) >= thresh


def _clear_clipboard(win32clipboard: Any) -> None:
    for _ in range(10):
        try:
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.CloseClipboard()
            return
        except Exception:
            time.sleep(0.1)


def _clipboard_format_names(win32clipboard: Any) -> List[str]:
    names: List[str] = []
    for _ in range(8):
        try:
            win32clipboard.OpenClipboard()
            fmt = 0
            while True:
                fmt = win32clipboard.EnumClipboardFormats(fmt)
                if fmt == 0:
                    break
                try:
                    names.append(win32clipboard.GetClipboardFormatName(fmt))
                except Exception:
                    names.append(f"CF_{fmt}")
            win32clipboard.CloseClipboard()
            return names
        except Exception:
            time.sleep(0.08)
    return names


def _copy_origin_graph_ole(op: Any, win32clipboard: Any, graph_name: str, timeout_s: float = 12.0) -> Tuple[bool, str]:
    """Copy an Origin graph page as true OLE with automatic `win -d` duplicate fallback."""
    gr = op.find_graph(graph_name)
    if gr is None:
        raise RuntimeError(f"Origin graph page '{graph_name}' not found in active project.")

    gr.activate()
    time.sleep(0.15)
    _clear_clipboard(win32clipboard)

    used_fallback = False
    dup_name: Optional[str] = None
    ret = gr.method_int("copy", "OLE")

    if ret == 0:
        used_fallback = True
        dup_name = f"OLETmp{int(time.time() * 100) % 10000}"
        op.lt_exec(f"win -a {graph_name}; win -d {dup_name};")
        time.sleep(0.35)
        dup_gr = op.find_graph(dup_name)
        if dup_gr is None:
            raise RuntimeError(f"Duplicate-window fallback failed to create '{dup_name}' for '{graph_name}'.")
        dup_gr.activate()
        time.sleep(0.15)
        _clear_clipboard(win32clipboard)
        ret = dup_gr.method_int("copy", "OLE")

    deadline = time.time() + timeout_s
    has_ole = False
    while time.time() < deadline:
        fmts = _clipboard_format_names(win32clipboard)
        if any(k in f for f in fmts for k in ("Embed Source", "Origin Copy Page", "Object Descriptor")):
            has_ole = True
            break
        time.sleep(0.12)

    if dup_name:
        try:
            op.lt_exec(f"win -c {dup_name};")
        except Exception:
            pass

    note = "win -d fallback" if used_fallback else "direct copy(OLE)"
    return (bool(ret) and has_ole), note


def _fit_shape_to_box(shape: Any, box_in: List[float], preserve_aspect: bool) -> None:
    left_pt = box_in[0] * PT_PER_IN
    top_pt = box_in[1] * PT_PER_IN
    box_w = box_in[2] * PT_PER_IN
    box_h = box_in[3] * PT_PER_IN

    if preserve_aspect and shape.Width > 0 and shape.Height > 0:
        aspect = shape.Width / shape.Height
        if box_w / box_h > aspect:
            target_h = box_h
            target_w = target_h * aspect
        else:
            target_w = box_w
            target_h = target_w / aspect
        try:
            shape.LockAspectRatio = -1  # msoTrue
        except Exception:
            pass
        shape.Width = target_w
        shape.Height = target_h
        shape.Left = left_pt + (box_w - target_w) / 2.0
        shape.Top = top_pt + (box_h - target_h) / 2.0
    else:
        try:
            shape.LockAspectRatio = 0  # msoFalse
        except Exception:
            pass
        shape.Left = left_pt
        shape.Top = top_pt
        shape.Width = box_w
        shape.Height = box_h


def run_embedding(cfg: Dict[str, Any]) -> int:
    try:
        import originpro as op  # type: ignore
        import win32clipboard  # type: ignore
        import win32com.client as win32  # type: ignore
    except ImportError as exc:
        print(
            f"ERROR: Windows OriginPro + pywin32 environment required ({exc}).\n"
            "Run via Windows Python (e.g. miniconda3/python.exe) or pass --validate-only on Linux.",
            file=sys.stderr,
        )
        return 2

    stage_dir = Path(tempfile.mkdtemp(prefix="origin_ole_stage_"))
    print(f"[Stage] Local Windows staging dir: {stage_dir}")

    backup_dir = Path(cfg["backup_dir"]) if cfg.get("backup_dir") else None
    qa_dir = Path(cfg["export_qa_dir"]) if cfg.get("export_qa_dir") else None
    if backup_dir:
        backup_dir.mkdir(parents=True, exist_ok=True)
    if qa_dir:
        qa_dir.mkdir(parents=True, exist_ok=True)

    # Pre-stage all unique .opju files locally
    opju_stage_map: Dict[str, Path] = {}
    for deck in cfg["decks"]:
        for it in deck["items"]:
            src = str(it["opju"])
            if src not in opju_stage_map:
                dst = stage_dir / f"proj_{len(opju_stage_map)}_{Path(src).name}"
                shutil.copy2(src, dst)
                opju_stage_map[src] = dst

    # 1. Open OriginPro FIRST (before PowerPoint COM!) to avoid clipboard lock contention
    first_opju = next(iter(opju_stage_map.values()))
    print(f"[Origin] Opening first project: {first_opju.name}")
    op.open(str(first_opju), readonly=True)
    current_opju = str(first_opju)
    time.sleep(0.5)

    # 2. Launch PowerPoint COM
    print("[PowerPoint] Starting COM automation...")
    ppt_app = win32.Dispatch("PowerPoint.Application")
    ppt_app.Visible = True

    audit_results: List[Dict[str, Any]] = []
    try:
        for d_idx, deck in enumerate(cfg["decks"]):
            src_pptx = Path(deck["pptx"])
            out_pptx = Path(deck.get("out_pptx", deck["pptx"]))
            if backup_dir and src_pptx.exists():
                bkp = backup_dir / f"{src_pptx.stem}.pre_ole{src_pptx.suffix}"
                if not bkp.exists():
                    shutil.copy2(src_pptx, bkp)

            local_pptx = stage_dir / f"deck_{d_idx}_{src_pptx.name}"
            shutil.copy2(src_pptx, local_pptx)

            print(f"\n[Deck {d_idx + 1}/{len(cfg['decks'])}] Opening {local_pptx.name}")
            pres = ppt_app.Presentations.Open(str(local_pptx), WithWindow=True)
            touched_slides = set()

            # Group items by OPJU to minimize op.open() switches
            by_opju: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
            for it in deck["items"]:
                by_opju[str(it["opju"])].append(it)

            for orig_opju, items in by_opju.items():
                staged_opju = str(opju_stage_map[orig_opju])
                if staged_opju != current_opju:
                    print(f"  [Origin] Switching project -> {Path(staged_opju).name}")
                    op.open(staged_opju, readonly=True)
                    current_opju = staged_opju
                    time.sleep(0.4)

                for it in items:
                    s_num = int(it["slide"])
                    g_name = str(it["graph"])
                    box_in = [float(v) for v in it["box_in"]]
                    preserve_aspect = bool(it.get("preserve_aspect", True))
                    replace_overlap = bool(it.get("replace_overlap", True))
                    zorder = str(it.get("zorder", "keep"))

                    slide = pres.Slides(s_num)
                    touched_slides.add(s_num)

                    if replace_overlap:
                        target_pt = tuple(v * PT_PER_IN for v in box_in)
                        to_delete = []
                        for sh_i in range(1, slide.Shapes.Count + 1):
                            sh = slide.Shapes(sh_i)
                            if sh.Type in (MSO_PICTURE, MSO_EMBEDDED_OLE):
                                sbox = (sh.Left, sh.Top, sh.Width, sh.Height)
                                if _boxes_overlap(target_pt, sbox):
                                    to_delete.append(sh)
                        for sh in to_delete:
                            sh.Delete()

                    ok, note = _copy_origin_graph_ole(op, win32clipboard, g_name)
                    if not ok:
                        raise RuntimeError(
                            f"Failed to place OLE payload on clipboard for graph '{g_name}' ({note})."
                        )

                    pasted = slide.Shapes.PasteSpecial(DataType=PP_PASTE_OLE_OBJECT)
                    shape = pasted.Item(1)
                    if shape.Type != MSO_EMBEDDED_OLE:
                        raise RuntimeError(
                            f"Slide {s_num} / {g_name}: expected OLE Type=7, got Type={shape.Type}!"
                        )
                    prog_id = getattr(shape.OLEFormat, "ProgID", "unknown")

                    _fit_shape_to_box(shape, box_in, preserve_aspect)
                    if zorder == "send_to_back":
                        shape.ZOrder(1)  # msoSendToBack
                    elif zorder == "bring_to_front":
                        shape.ZOrder(0)  # msoBringToFront

                    pres.Save()
                    print(
                        f"  [OK] Slide {s_num:>2} <- {g_name:<12} ({note})  "
                        f"Type={shape.Type} ProgID={prog_id} "
                        f"pos=({shape.Left/72:.2f}, {shape.Top/72:.2f}, {shape.Width/72:.2f}x{shape.Height/72:.2f} in)"
                    )

            if qa_dir:
                deck_qa = qa_dir / src_pptx.stem
                deck_qa.mkdir(parents=True, exist_ok=True)
                for s_num in sorted(touched_slides):
                    png_out = deck_qa / f"slide_{s_num:02d}.png"
                    pres.Slides(s_num).Export(str(png_out), "PNG", 1920, 1080)
                print(f"  [QA] Exported {len(touched_slides)} slide PNGs -> {deck_qa}")

            pres.Save()
            time.sleep(0.6)
            try:
                pres.Close()
            except Exception:
                time.sleep(0.8)
                pres.Close()

            out_pptx.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(local_pptx, out_pptx)
            audit = inspect_pptx_ole_zip(out_pptx)
            audit_results.append(audit)
            print(
                f"[Audit] {out_pptx.name}: {audit['size_kb']} KB, "
                f"oleObject*.bin={audit['ole_bin_count']}, "
                f"ProgIDs={len(audit['prog_ids'])}"
            )
    finally:
        try:
            ppt_app.Quit()
        except Exception:
            pass
        try:
            op.exit()
        except Exception:
            pass
        shutil.rmtree(stage_dir, ignore_errors=True)

    print("\n=== Embedding Complete ===")
    print(json.dumps(audit_results, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Embed OriginPro graphs as live double-clickable Origin95.Graph OLE objects into PowerPoint."
    )
    parser.add_argument("--config", type=Path, help="Batch JSON config file.")
    parser.add_argument("--opju", type=str, help="Single-item mode: Origin .opju path.")
    parser.add_argument("--pptx", type=str, help="Single-item mode: PowerPoint .pptx path.")
    parser.add_argument("--slide", type=int, help="Single-item mode: 1-based slide index.")
    parser.add_argument("--graph", type=str, help="Single-item mode: Origin graph short name.")
    parser.add_argument("--box-in", type=float, nargs=4, metavar=("L", "T", "W", "H"), help="Target box in inches.")
    parser.add_argument("--export-qa-dir", type=str, help="Optional dir to export PowerPoint slide PNGs.")
    parser.add_argument("--audit-qa-dir", type=Path, help="WSL/Linux-safe post-export OLE visual QA via bin/audit-visual --profile ole --sheet.")
    parser.add_argument("--ref", type=Path, nargs="*", default=[], help="Optional reference figure PNG(s) paired with --audit-qa-dir for 3-way diff.")
    parser.add_argument("--sheet-out", type=Path, default=None, help="Output directory for OLE contact sheets when using --audit-qa-dir (default: <audit-qa-dir>/qa_sheets).")
    parser.add_argument("--validate-only", action="store_true", help="Validate config schema without running COM.")
    parser.add_argument("--audit-pptx", type=Path, help="Inspect an existing .pptx ZIP for OLE objects & ProgIDs.")
    args = parser.parse_args()

    if args.audit_qa_dir:
        import subprocess

        pngs = sorted(args.audit_qa_dir.rglob("*.png"))
        pngs = [p for p in pngs if "qa_sheets" not in p.parts and "suspects" not in p.parts and not p.name.startswith("contact_sheet_")]
        if not pngs:
            print(f"No exported slide PNGs found under {args.audit_qa_dir}", file=sys.stderr)
            return 2
        av_bin = Path(__file__).resolve().parents[3] / "bin" / "audit-visual"
        if not av_bin.is_file():
            print(f"audit-visual not found at {av_bin}", file=sys.stderr)
            return 2
        out_dir = args.sheet_out or (args.audit_qa_dir / "qa_sheets")
        cmd = [str(av_bin), *[str(p) for p in pngs], "--profile", "ole", "--sheet", "--out-dir", str(out_dir)]
        if args.ref:
            cmd.extend(["--ref", *[str(r) for r in args.ref]])
        return subprocess.run(cmd).returncode

    if args.audit_pptx:
        print(json.dumps(inspect_pptx_ole_zip(args.audit_pptx), indent=2, ensure_ascii=False))
        return 0

    if args.config:
        cfg = json.loads(args.config.read_text(encoding="utf-8"))
        if args.export_qa_dir:
            cfg["export_qa_dir"] = args.export_qa_dir
    elif args.opju and args.pptx and args.slide and args.graph and args.box_in:
        cfg = {
            "export_qa_dir": args.export_qa_dir,
            "decks": [
                {
                    "pptx": args.pptx,
                    "items": [
                        {
                            "slide": args.slide,
                            "opju": args.opju,
                            "graph": args.graph,
                            "box_in": list(args.box_in),
                        }
                    ],
                }
            ],
        }
    else:
        parser.print_help()
        return 1

    errors = validate_config(cfg)
    if errors:
        print("Config validation FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    if args.validate_only:
        total_items = sum(len(d["items"]) for d in cfg["decks"])
        print(f"Config validation PASSED ({len(cfg['decks'])} deck(s), {total_items} OLE item(s)).")
        return 0

    return run_embedding(cfg)


if __name__ == "__main__":
    sys.exit(main())
