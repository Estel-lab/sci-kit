#!/usr/bin/env python3
"""Deterministic QA & backup-slide utility for academic PowerPoint (.pptx) decks.

Checks:
  1. GHOST-DECK       : Extracts ordered slide titles & flags bare topic-only titles
  2. ASCII-MATH-LEAK  : Flags unformatted ASCII math/subscripts (gamma_2, 10^16) & placeholders (TODO/TBD/XXXX)
  3. GEOM-BOUNDS      : Flags shapes extending beyond slide canvas edges
  4. GEOM-OVERLAP     : Flags overlapping non-empty textboxes on the same slide
  5. SPEAKER-NOTES    : Checks per-slide speaker notes coverage (for source traceability)
  6. BACKUP-VISIBILITY: Reports hidden slides (show="0"); optionally hides backup slides via --hide-backups-from N

Usage:
  python3 audit_pptx_deck.py deck.pptx
  python3 audit_pptx_deck.py deck.pptx --hide-backups-from 16 -o deck_hidden_backups.pptx
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

BARE_TOPIC_TITLES = {
    "introduction",
    "background",
    "motivation",
    "method",
    "methods",
    "methodology",
    "model",
    "results",
    "discussion",
    "results and discussion",
    "conclusion",
    "conclusions",
    "summary",
    "outline",
    "agenda",
    "thank you",
    "thanks",
    "q&a",
    "questions",
    "引言",
    "背景",
    "动机",
    "方法",
    "模型",
    "结果",
    "讨论",
    "结果与讨论",
    "结论",
    "总结",
    "目录",
    "致谢",
    "谢谢",
    "感谢聆听",
}

PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD|TK|XXXX+|lorem ipsum)\b", re.I)
# Match raw ASCII math subscripts/superscripts like gamma_2, C_4, Hg_0.7, 10^16, cm^-3
# Exclude snake_case filenames/identifiers (preceded by / or followed by .ext or long word_word)
ASCII_SUB_RE = re.compile(r"(?<![A-Za-z0-9_./])([A-Za-z]{1,6}_\{?[0-9][A-Za-z0-9.,-]*\}?)(?![A-Za-z0-9_./])")
ASCII_SUP_RE = re.compile(r"(?<![A-Za-z0-9_./])([A-Za-z0-9)]+\^\{?[+-]?[0-9A-Za-z-]+\}?)(?![A-Za-z0-9_./])")


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _extract_slide_title(slide: Any) -> str:
    if slide.shapes.title is not None and _clean(slide.shapes.title.text):
        return _clean(slide.shapes.title.text)
    # Fallback: topmost non-empty textbox in the upper 22% of the slide with larger text
    candidates: list[tuple[float, float, str]] = []
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        txt = _clean(sh.text_frame.text)
        if not txt or len(txt) > 180:
            continue
        top_in = float(sh.top) / 914400.0
        if top_in > 1.8:
            continue
        max_pt = 0.0
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if r.font.size is not None:
                    max_pt = max(max_pt, float(r.font.size.pt))
        candidates.append((top_in, -max_pt, txt))
    if candidates:
        candidates.sort()
        # Prefer larger font among top-region boxes
        best = min(candidates, key=lambda c: (c[1], c[0]))
        return best[2]
    return ""


def _overlap_ratio(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    x0 = max(a[0], b[0])
    y0 = max(a[1], b[1])
    x1 = min(a[2], b[2])
    y1 = min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    inter = (x1 - x0) * (y1 - y0)
    area_a = max(1e-9, (a[2] - a[0]) * (a[3] - a[1]))
    area_b = max(1e-9, (b[2] - b[0]) * (b[3] - b[1]))
    return inter / min(area_a, area_b)


def audit_deck(pptx_path: Path) -> dict[str, Any]:
    from pptx import Presentation

    prs = Presentation(str(pptx_path))
    sw = float(prs.slide_width) / 914400.0
    sh_h = float(prs.slide_height) / 914400.0

    findings: list[dict[str, Any]] = []
    ghost_titles: list[dict[str, Any]] = []
    hidden_slides: list[int] = []
    notes_present = 0

    for idx, slide in enumerate(prs.slides, start=1):
        is_hidden = slide._element.get("show") == "0"
        if is_hidden:
            hidden_slides.append(idx)

        title = _extract_slide_title(slide)
        ghost_titles.append({"slide": idx, "title": title, "hidden": is_hidden})

        # 1. Bare topic title check (skip Slide 1 cover & explicit Backup divider)
        norm_title = re.sub(r"[^a-z0-9\u4e00-\u9fff&\s]", "", title.lower()).strip()
        if idx > 1 and not title:
            findings.append({"slide": idx, "severity": "WARN", "rule": "GHOST-DECK-MISSING", "message": "Slide has no detectable title."})
        elif idx > 1 and norm_title in BARE_TOPIC_TITLES:
            findings.append({
                "slide": idx,
                "severity": "WARN",
                "rule": "GHOST-DECK-TOPIC-ONLY",
                "message": f"Topic-only title '{title}' — rewrite as an Action Title stating the causal takeaway.",
            })

        # 2 & 3. Text content + geometry
        text_boxes: list[tuple[str, tuple[float, float, float, float]]] = []
        tol = 0.06  # inches
        for si, shp in enumerate(slide.shapes):
            l = float(shp.left) / 914400.0
            t = float(shp.top) / 914400.0
            r = l + float(shp.width) / 914400.0
            b = t + float(shp.height) / 914400.0

            if l < -tol or t < -tol or r > sw + tol or b > sh_h + tol:
                findings.append({
                    "slide": idx,
                    "severity": "FAIL",
                    "rule": "GEOM-BOUNDS",
                    "message": f"Shape '{shp.name}' exceeds canvas ({l:.2f},{t:.2f},{r:.2f},{b:.2f} vs {sw:.2f}x{sh_h:.2f} in).",
                })

            if shp.has_text_frame:
                txt = _clean(shp.text_frame.text)
                if txt:
                    # Only track actual textboxes (skip large card containers with border+fill that wrap child textboxes)
                    if shp.shape_type == 17 or (r - l < sw * 0.85 and b - t < sh_h * 0.65):
                        text_boxes.append((txt[:36], (l, t, r, b)))
                    # Strip URLs before checking ASCII math leaks
                    txt_no_url = re.sub(r"https?://\S+", " ", txt)
                    m_ph = PLACEHOLDER_RE.search(txt_no_url)
                    if m_ph:
                        findings.append({
                            "slide": idx,
                            "severity": "FAIL",
                            "rule": "UNRESOLVED-PLACEHOLDER",
                            "message": f"Placeholder '{m_ph.group(0)}' found on slide in '{txt[:50]}'.",
                        })
                    for m in ASCII_SUB_RE.finditer(txt_no_url):
                        findings.append({
                            "slide": idx,
                            "severity": "WARN",
                            "rule": "ASCII-MATH-LEAK",
                            "message": f"Raw ASCII subscript '{m.group(1)}' — convert to native subscript or OMML.",
                        })
                    for m in ASCII_SUP_RE.finditer(txt_no_url):
                        findings.append({
                            "slide": idx,
                            "severity": "WARN",
                            "rule": "ASCII-MATH-LEAK",
                            "message": f"Raw ASCII superscript '{m.group(1)}' — convert to native superscript or OMML.",
                        })

        # 4. Pairwise textbox overlap
        for i in range(len(text_boxes)):
            t1, b1 = text_boxes[i]
            for j in range(i + 1, len(text_boxes)):
                t2, b2 = text_boxes[j]
                ov = _overlap_ratio(b1, b2)
                if ov > 0.18:
                    findings.append({
                        "slide": idx,
                        "severity": "FAIL",
                        "rule": "GEOM-OVERLAP",
                        "message": f"Textboxes overlap ({ov*100:.0f}%): '{t1}' <-> '{t2}'.",
                    })

        # 5. Speaker notes check
        has_note = False
        try:
            if slide.has_notes_slide and _clean(slide.notes_slide.notes_text_frame.text):
                has_note = True
                notes_present += 1
        except Exception:
            pass
        if idx > 1 and not has_note:
            findings.append({
                "slide": idx,
                "severity": "WARN",
                "rule": "SPEAKER-NOTES-EMPTY",
                "message": "Slide has no Speaker Notes (add spoken cue + source provenance).",
            })

    fails = sum(1 for f in findings if f["severity"] == "FAIL")
    warns = sum(1 for f in findings if f["severity"] == "WARN")
    return {
        "file": str(pptx_path),
        "slides": len(prs.slides),
        "canvas_in": [round(sw, 3), round(sh_h, 3)],
        "notes_coverage": f"{notes_present}/{len(prs.slides)}",
        "hidden_slides": hidden_slides,
        "verdict": "FAIL" if fails else ("WARN" if warns else "PASS"),
        "counts": {"FAIL": fails, "WARN": warns},
        "ghost_deck": ghost_titles,
        "findings": findings,
    }


def hide_backup_slides(pptx_path: Path, from_slide: int, out_path: Path) -> int:
    from pptx import Presentation

    prs = Presentation(str(pptx_path))
    count = 0
    for idx, slide in enumerate(prs.slides, start=1):
        if idx >= from_slide:
            slide._element.set("show", "0")
            count += 1
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return count


def format_report(rep: dict[str, Any]) -> str:
    lines = [
        f"# PPTX Audit [{rep['verdict']}]: `{Path(rep['file']).name}`",
        f"- Slides: **{rep['slides']}** ({rep['canvas_in'][0]}x{rep['canvas_in'][1]} in) | Notes: **{rep['notes_coverage']}** | Hidden backups: `{rep['hidden_slides']}` | FAIL=**{rep['counts']['FAIL']}**, WARN=**{rep['counts']['WARN']}**",
        "",
        "## Ghost-Deck Title Spine",
    ]
    for g in rep["ghost_deck"]:
        tag = " [HIDDEN]" if g["hidden"] else ""
        lines.append(f"{g['slide']}. {g['title'] or '(no title)'}{tag}")
    lines.append("")
    lines.append("## Findings")
    if not rep["findings"]:
        lines.append("- All checks passed.")
    else:
        for f in rep["findings"]:
            lines.append(f"- Slide {f['slide']} [{f['severity']}] `{f['rule']}`: {f['message']}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit academic .pptx decks (Ghost-Deck, ASCII math, geometry, notes, backups).")
    ap.add_argument("pptx", type=Path, help="Input .pptx deck.")
    ap.add_argument("--hide-backups-from", type=int, default=None, help="Set show='0' on slides >= N (1-indexed).")
    ap.add_argument("-o", "--output", type=Path, default=None, help="Output .pptx path when using --hide-backups-from.")
    ap.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output.")
    args = ap.parse_args()

    if not args.pptx.is_file():
        print(f"PPTX not found: {args.pptx}", file=sys.stderr)
        return 2

    target = args.pptx
    if args.hide_backups_from is not None:
        out_p = args.output or args.pptx.with_name(args.pptx.stem + "_hidden_backups.pptx")
        n_hid = hide_backup_slides(args.pptx, args.hide_backups_from, out_p)
        print(f"Marked {n_hid} slide(s) >= {args.hide_backups_from} as hidden (show='0') -> {out_p}", file=sys.stderr)
        target = out_p

    rep = audit_deck(target)
    if args.as_json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(format_report(rep))
    return 1 if rep["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
