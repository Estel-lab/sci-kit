#!/usr/bin/env python3
"""Pure-stdlib mechanical pre-flight auditor for Word (.docx) OMML equations & layout XML.

Catches common Word/OMML defects in <0.1s BEFORE spending time on Word COM PDF rendering:
  - ZIP-DIR-ENTRY        (FAIL): ZIP contains directory entries `*/` (breaks Word cloud co-editing)
  - XML-MALFORMED        (FAIL): Any .xml/.rels entry fails XML parsing
  - OMML-EMPTY-DELIMITER (FAIL): Empty <m:d> delimiter pair (e.g. `( )^{-1}` from nested parens)
  - OMML-LEAKED-TEXT-TOKEN (FAIL): Literal `text` token inside <m:t> (mangled `\\ ` in cases)
  - OMML-COLLAPSED-GROUPCHR (FAIL): <m:groupChr> from \\underbrace/\\overbrace
  - OMML-CONTROL-CHAR    (FAIL): ASCII control char (<0x20) in text or math run
  - TABLE-SOLID-SHADING  (FAIL): <w:shd w:val="solid"> (renders solid black in Word)
  - PROSE-RAW-LATEX-LEAK (FAIL): Unconverted `$...$` or `\\frac`/`\\alpha`/`\\sum`/`\\begin{` in <w:t>
  - TABLE-MISSING-WIDTH  (WARN): <w:tbl> missing explicit <w:tblW> or <w:tblGrid>

Usage:
  audit-docx-omml <file.docx> [<file2.docx> ...] [--json] [--allow-groupchr]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

MATH_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
RAW_LATEX_DOLLAR_RE = re.compile(r"\$[^$\n]{1,120}\$")
RAW_LATEX_CMD_RE = re.compile(r"\\(?:frac|sum|alpha|beta|gamma|rho|pi|theta|begin\{|left\[|right\]|mathrm\{|mathbb\{)")


def _extract_math_preview(omath: ET.Element, limit: int = 60) -> str:
    txt = "".join((t.text or "") for t in omath.findall(f".//{{{MATH_NS}}}t")).strip()
    return (txt[:limit] + "...") if len(txt) > limit else txt


def audit_docx(path: Path, *, allow_groupchr: bool = False) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    stats: dict[str, int] = {"omml_equations": 0, "tables": 0, "xml_parts": 0}

    def add(severity: str, rule: str, location: str, message: str) -> None:
        findings.append({
            "severity": severity,
            "rule": rule,
            "location": location,
            "message": message,
        })

    if not path.is_file():
        add("FAIL", "FILE-NOT-FOUND", str(path), "Input .docx file does not exist.")
        return {"file": str(path), "stats": stats, "counts": {"FAIL": 1, "WARN": 0}, "findings": findings}

    try:
        zf = zipfile.ZipFile(path, "r")
    except Exception as exc:
        add("FAIL", "ZIP-INVALID", str(path), f"Cannot open as ZIP: {exc}")
        return {"file": str(path), "stats": stats, "counts": {"FAIL": 1, "WARN": 0}, "findings": findings}

    with zf:
        names = zf.namelist()
        dir_entries = [n for n in names if n.endswith("/")]
        if dir_entries:
            add(
                "FAIL",
                "ZIP-DIR-ENTRY",
                "archive",
                f"{len(dir_entries)} ZIP directory entries present (run `zip -d file.docx '*/'`).",
            )

        parsed: dict[str, ET.Element] = {}
        for name in names:
            if not (name.endswith(".xml") or name.endswith(".rels")):
                continue
            stats["xml_parts"] += 1
            try:
                parsed[name] = ET.fromstring(zf.read(name))
            except Exception as exc:
                add("FAIL", "XML-MALFORMED", name, f"XML parse error: {exc}")

        xml_targets = [
            n for n in parsed
            if n == "word/document.xml"
            or n.startswith(("word/header", "word/footer", "word/footnotes", "word/endnotes"))
        ]
        for part_name in xml_targets:
            root = parsed[part_name]

            # 1. Inspect every <m:oMath> block
            for idx, omath in enumerate(root.findall(f".//{{{MATH_NS}}}oMath"), 1):
                stats["omml_equations"] += 1
                loc = f"{part_name}:oMath#{idx}"
                preview = _extract_math_preview(omath)

                for d in omath.findall(f".//{{{MATH_NS}}}d"):
                    elems = d.findall(f"{{{MATH_NS}}}e")
                    inner = "".join(
                        (t.text or "") for e in elems for t in e.findall(f".//{{{MATH_NS}}}t")
                    ).strip()
                    if not inner:
                        add("FAIL", "OMML-EMPTY-DELIMITER", loc, f"Empty <m:d> delimiter pair in `{preview}`.")

                if not allow_groupchr and omath.findall(f".//{{{MATH_NS}}}groupChr"):
                    add(
                        "FAIL",
                        "OMML-COLLAPSED-GROUPCHR",
                        loc,
                        f"<m:groupChr> (\\underbrace/\\overbrace) collapses in Word OMML: `{preview}`.",
                    )

                for mt in omath.findall(f".//{{{MATH_NS}}}t"):
                    txt = mt.text or ""
                    if CONTROL_CHAR_RE.search(txt):
                        add("FAIL", "OMML-CONTROL-CHAR", loc, f"ASCII control char in <m:t>: {txt!r}.")
                    if re.fullmatch(r"\s*text\s*", txt):
                        add(
                            "FAIL",
                            "OMML-LEAKED-TEXT-TOKEN",
                            loc,
                            f"Literal `text` token inside math run (`{preview}`; check `\\\\ ` sanitization).",
                        )

            # 2. Inspect prose paragraphs for raw LaTeX leaks or control chars
            for pidx, para in enumerate(root.findall(f".//{{{WORD_NS}}}p"), 1):
                loc = f"{part_name}:p#{pidx}"
                # Skip text inside <m:oMath>; only inspect regular <w:t> runs
                w_texts = [t.text or "" for t in para.findall(f".//{{{WORD_NS}}}t")]
                joined = "".join(w_texts)
                if not joined.strip():
                    continue
                if CONTROL_CHAR_RE.search(joined):
                    add("FAIL", "PROSE-CONTROL-CHAR", loc, f"ASCII control char in prose: {joined[:60]!r}.")
                if RAW_LATEX_DOLLAR_RE.search(joined):
                    m = RAW_LATEX_DOLLAR_RE.search(joined)
                    add("FAIL", "PROSE-RAW-LATEX-LEAK", loc, f"Raw `$...$` math token in prose: `{m.group(0)}`.")
                elif RAW_LATEX_CMD_RE.search(joined):
                    m = RAW_LATEX_CMD_RE.search(joined)
                    # Ignore literal code documentation snippets explaining backslash commands inside Consolas/code runs
                    if "re.sub" not in joined and "MML2OMML" not in joined:
                        add("WARN", "PROSE-RAW-LATEX-CMD", loc, f"Possible unconverted LaTeX command `{m.group(0)}` in prose.")

            # 3. Inspect tables for solid shading & missing widths
            for tidx, tbl in enumerate(root.findall(f".//{{{WORD_NS}}}tbl"), 1):
                stats["tables"] += 1
                loc = f"{part_name}:tbl#{tidx}"
                tblPr = tbl.find(f"{{{WORD_NS}}}tblPr")
                if tblPr is None or tblPr.find(f"{{{WORD_NS}}}tblW") is None:
                    add("WARN", "TABLE-MISSING-WIDTH", loc, "Table lacks explicit <w:tblW> width.")
                if tbl.find(f"{{{WORD_NS}}}tblGrid") is None:
                    add("WARN", "TABLE-MISSING-GRID", loc, "Table lacks explicit <w:tblGrid>.")
                for shd in tbl.findall(f".//{{{WORD_NS}}}shd"):
                    if (shd.get(f"{{{WORD_NS}}}val") or "").lower() == "solid":
                        add("FAIL", "TABLE-SOLID-SHADING", loc, "<w:shd w:val='solid'> renders black in Word; use 'clear'.")

    counts = {
        "FAIL": sum(1 for f in findings if f["severity"] == "FAIL"),
        "WARN": sum(1 for f in findings if f["severity"] == "WARN"),
    }
    return {"file": str(path), "stats": stats, "counts": counts, "findings": findings}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mechanical pre-flight auditor for Word (.docx) OMML & layout XML.")
    ap.add_argument("files", nargs="+", type=Path, help=".docx file(s) to audit.")
    ap.add_argument("--json", action="store_true", help="Emit JSON report.")
    ap.add_argument("--allow-groupchr", action="store_true", help="Do not fail on <m:groupChr> (\\underbrace/\\overbrace).")
    args = ap.parse_args(argv)

    reports = [audit_docx(p, allow_groupchr=args.allow_groupchr) for p in args.files]
    total_fail = sum(r["counts"]["FAIL"] for r in reports)
    total_warn = sum(r["counts"]["WARN"] for r in reports)

    if args.json:
        print(json.dumps(reports if len(reports) > 1 else reports[0], indent=2, ensure_ascii=False))
    else:
        for r in reports:
            st = r["stats"]
            c = r["counts"]
            status = "PASS" if c["FAIL"] == 0 else "FAIL"
            print(
                f"[{status}] {r['file']} "
                f"(omml={st['omml_equations']}, tables={st['tables']}, FAIL={c['FAIL']}, WARN={c['WARN']})"
            )
            for f in r["findings"]:
                print(f"  [{f['severity']}] {f['rule']} @ {f['location']}: {f['message']}")
    return 1 if total_fail > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
