#!/usr/bin/env python3
"""Deterministic R&R (Revise & Resubmit) tracker initializer and rebuttal auditor.

Pure Python stdlib. Supports two workflows:
  1. --init-csv <reviews.md> --out <rr_tracker.csv>
     Parses Reviewer headers and numbered comments into an atomic CSV tracker.
  2. --audit --tracker <rr_tracker.csv> --response <response.md> [--manuscript <rev.tex|md>]
     Verifies 100% sub-comment coverage, zero open items, zero placeholders,
     valid manuscript locators, and constructive non-hostile tone.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

CSV_FIELDS = [
    "id",
    "reviewer",
    "severity",
    "summary",
    "decision",
    "manuscript_locator",
    "status",
    "evidence_note",
]

OPEN_STATUSES = {"", "open", "todo", "pending", "in_progress", "wip", "draft"}
PLACEHOLDER_RE = re.compile(r"\b(?:TBD|TODO|FIXME|XXX)\b|\[(?:INSERT[^\]]*|TODO[^\]]*|REF|CITE)\]", re.I)
HOSTILE_TONE_PATTERNS = [
    (re.compile(r"\b(?:reviewer|referee)\s+(?:clearly\s+)?(?:misunderstood|failed\s+to\s+(?:read|understand)|missed\s+the\s+point)\b", re.I),
     "Avoid blaming the reviewer; reframe around clarifying the manuscript text."),
    (re.compile(r"\b(?:obviously|as\s+anyone\s+knows|trivially\s+follows|it\s+is\s+trivial)\b", re.I),
     "Avoid dismissive adverbs ('obviously'/'trivial'); state the explicit step or citation."),
    (re.compile(r"(?:审稿人没有看懂|审稿人误解了|显而易见|这很显然)"),
     "Avoid defensive/dismissive phrasing; acknowledge the ambiguity and cite the clarified passage."),
]
REVIEWER_HDR_RE = re.compile(r"^(?:#{1,4}\s*)?(?:Reviewer|Referee|审稿人)\s*#?\s*(\d+|[A-Z])\b", re.I)
COMMENT_ITEM_RE = re.compile(
    r"^(?:[-*]\s*)?(?:(?:Major|Minor|Comment|Point|Question|Q|C)\s*#?\s*(\d+[a-z]?)|(\d+)[.)])\s*[:\-–—]?\s*(.+)$",
    re.I,
)
LOCATOR_TOKEN_RE = re.compile(
    r"(?:\\label\{([^}]+)\}|\\ref\{([^}]+)\}|\\eqref\{([^}]+)\}|\b(?:Fig(?:ure)?\.?\s*(\d+)|Table\s*(\d+)|Section\s*(\d+(?:\.\d+)*)))",
    re.I,
)
TONE_RULES_PATH = Path(__file__).resolve().parents[3] / "references" / "academic_tone_rules.json"


def _load_shared_tone_rules() -> list[dict[str, Any]]:
    if not TONE_RULES_PATH.is_file():
        return []
    data = json.loads(TONE_RULES_PATH.read_text(encoding="utf-8"))
    out: list[dict[str, Any]] = []
    for fam in data.get("families", []):
        flags = re.I if fam.get("case_insensitive") else 0
        out.append({
            "id": fam["id"],
            "label": fam.get("label", fam["id"]),
            "regex": re.compile(fam["pattern"], flags),
            "suggestion": fam.get("suggestion", ""),
        })
    return out


def parse_review_comments_to_rows(text: str) -> list[dict[str, str]]:
    """Extract Reviewer X / numbered comment items into structured CSV tracker rows."""
    rows: list[dict[str, str]] = []
    cur_rev = "R1"
    cur_sev = "major"
    counter: dict[str, int] = {}

    for raw in text.splitlines():
        st = raw.strip()
        if not st:
            continue
        m_rev = REVIEWER_HDR_RE.match(st)
        if m_rev:
            cur_rev = f"R{m_rev.group(1).upper()}"
            cur_sev = "major"
            continue
        low = st.lower()
        m_item = COMMENT_ITEM_RE.match(st)
        if not m_item and re.match(r"^(?:#{1,4}\s*)?(?:\*\*)?minor\b", low):
            cur_sev = "minor"
            continue
        if not m_item and re.match(r"^(?:#{1,4}\s*)?(?:\*\*)?major\b", low):
            cur_sev = "major"
            continue

        if m_item:
            num = m_item.group(1) or m_item.group(2)
            body = m_item.group(3).strip()
            if not num:
                counter[cur_rev] = counter.get(cur_rev, 0) + 1
                num = str(counter[cur_rev])
            sev = "minor" if "minor" in st[:20].lower() else cur_sev
            rows.append({
                "id": f"{cur_rev}-C{num}",
                "reviewer": cur_rev,
                "severity": sev,
                "summary": body[:200],
                "decision": "",
                "manuscript_locator": "",
                "status": "open",
                "evidence_note": "",
            })
    return rows


def write_tracker_csv(rows: list[dict[str, str]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in CSV_FIELDS})


def _extract_manuscript_anchors(ms_text: str) -> dict[str, set[str]]:
    labels = set(re.findall(r"\\label\{([^}]+)\}", ms_text))
    figs = set(re.findall(r"\bFig(?:ure)?\.?\s*(\d+)\b", ms_text, re.I))
    # Count \begin{figure} environments as 1..N fallback
    n_fig_env = len(re.findall(r"\\begin\{figure\*?\}", ms_text))
    figs.update(str(i) for i in range(1, n_fig_env + 1))
    tables = set(re.findall(r"\bTable\s*(\d+)\b", ms_text, re.I))
    n_tab_env = len(re.findall(r"\\begin\{table\*?\}", ms_text))
    tables.update(str(i) for i in range(1, n_tab_env + 1))
    sections = set(re.findall(r"\bSection\s*(\d+(?:\.\d+)*)\b", ms_text, re.I))
    n_sec = len(re.findall(r"\\section\*?\{|^#{1,2}\s+", ms_text, re.M))
    sections.update(str(i) for i in range(1, n_sec + 1))
    return {"labels": labels, "figs": figs, "tables": tables, "sections": sections}


def audit_rebuttal(
    tracker_path: Path,
    response_path: Path,
    manuscript_path: Path | None = None,
) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    with tracker_path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    resp_text = response_path.read_text(encoding="utf-8", errors="replace")

    seen_ids: set[str] = set()
    for idx, row in enumerate(rows, start=2):
        cid = (row.get("id") or "").strip()
        if not cid:
            findings.append({
                "severity": "FAIL",
                "rule": "TRACKER-EMPTY-ID",
                "location": f"{tracker_path.name}:{idx}",
                "match": "",
                "message": "Tracker row is missing an 'id' value.",
            })
            continue
        if cid in seen_ids:
            findings.append({
                "severity": "FAIL",
                "rule": "TRACKER-DUPLICATE-ID",
                "location": f"{tracker_path.name}:{idx}",
                "match": cid,
                "message": f"Duplicate comment id '{cid}' in tracker.",
            })
        seen_ids.add(cid)

        status = (row.get("status") or "").strip().lower()
        if status in OPEN_STATUSES:
            findings.append({
                "severity": "FAIL",
                "rule": "REBUTTAL-OPEN-ITEM",
                "location": f"{tracker_path.name}:{idx}",
                "match": cid,
                "message": f"Tracker item '{cid}' still has unfinished status '{row.get('status') or '(empty)'}'.",
            })

        if not re.search(rf"(?<![A-Za-z0-9_-]){re.escape(cid)}(?![A-Za-z0-9_-])", resp_text):
            findings.append({
                "severity": "FAIL",
                "rule": "REBUTTAL-UNADDRESSED-ID",
                "location": response_path.name,
                "match": cid,
                "message": f"Comment id '{cid}' from tracker is not explicitly referenced in {response_path.name}.",
            })

    # Placeholders & tone checks on response letter
    tone_rules = _load_shared_tone_rules()
    for ln, line in enumerate(resp_text.splitlines(), start=1):
        m_ph = PLACEHOLDER_RE.search(line)
        if m_ph:
            findings.append({
                "severity": "FAIL",
                "rule": "REBUTTAL-PLACEHOLDER",
                "location": f"{response_path.name}:{ln}",
                "match": m_ph.group(0),
                "message": f"Unresolved placeholder '{m_ph.group(0)}' in rebuttal letter.",
            })
        for pat, hint in HOSTILE_TONE_PATTERNS:
            m_tone = pat.search(line)
            if m_tone:
                findings.append({
                    "severity": "WARN",
                    "rule": "REBUTTAL-DEFENSIVE-TONE",
                    "location": f"{response_path.name}:{ln}",
                    "match": m_tone.group(0),
                    "message": f"Defensive/dismissive phrasing '{m_tone.group(0)}'. {hint}",
                })
        for fam in tone_rules:
            for tm in fam["regex"].finditer(line):
                findings.append({
                    "severity": "WARN",
                    "rule": "REBUTTAL-NON-ACADEMIC-TONE",
                    "location": f"{response_path.name}:{ln}",
                    "match": tm.group(0),
                    "message": f"[{fam['label']}] Non-academic term '{tm.group(0)}'. {fam['suggestion']}",
                })

    # Optional manuscript locator verification
    if manuscript_path is not None and manuscript_path.is_file():
        ms_text = manuscript_path.read_text(encoding="utf-8", errors="replace")
        anchors = _extract_manuscript_anchors(ms_text)

        def check_locator_str(text_blob: str, src_loc: str) -> None:
            for m in LOCATOR_TOKEN_RE.finditer(text_blob):
                lbl = m.group(1) or m.group(2) or m.group(3)
                fig_n, tab_n, sec_n = m.group(4), m.group(5), m.group(6)
                if lbl and lbl not in anchors["labels"] and lbl not in ms_text:
                    findings.append({
                        "severity": "FAIL",
                        "rule": "REBUTTAL-MISSING-LOCATOR",
                        "location": src_loc,
                        "match": lbl,
                        "message": f"Claimed LaTeX label '{lbl}' was not found in {manuscript_path.name}.",
                    })
                elif fig_n and fig_n not in anchors["figs"]:
                    findings.append({
                        "severity": "WARN",
                        "rule": "REBUTTAL-MISSING-LOCATOR",
                        "location": src_loc,
                        "match": f"Fig. {fig_n}",
                        "message": f"Claimed 'Fig. {fig_n}' was not found in {manuscript_path.name}.",
                    })
                elif tab_n and tab_n not in anchors["tables"]:
                    findings.append({
                        "severity": "WARN",
                        "rule": "REBUTTAL-MISSING-LOCATOR",
                        "location": src_loc,
                        "match": f"Table {tab_n}",
                        "message": f"Claimed 'Table {tab_n}' was not found in {manuscript_path.name}.",
                    })
                elif sec_n and sec_n.split(".")[0] not in anchors["sections"] and sec_n not in ms_text:
                    findings.append({
                        "severity": "WARN",
                        "rule": "REBUTTAL-MISSING-LOCATOR",
                        "location": src_loc,
                        "match": f"Section {sec_n}",
                        "message": f"Claimed 'Section {sec_n}' was not found in {manuscript_path.name}.",
                    })

        for idx, row in enumerate(rows, start=2):
            loc_str = (row.get("manuscript_locator") or "").strip()
            if loc_str:
                check_locator_str(loc_str, f"{tracker_path.name}:{idx}")
        for ln, line in enumerate(resp_text.splitlines(), start=1):
            check_locator_str(line, f"{response_path.name}:{ln}")

    n_fail = sum(1 for f in findings if f["severity"] == "FAIL")
    n_warn = sum(1 for f in findings if f["severity"] == "WARN")
    return {
        "tracker_items": len(rows),
        "verdict": "FAIL" if n_fail else ("WARN" if n_warn else "PASS"),
        "counts": {"FAIL": n_fail, "WARN": n_warn},
        "findings": findings,
    }


def format_markdown(rep: dict[str, Any]) -> str:
    lines = [
        f"# R&R Rebuttal Audit [{rep['verdict']}]",
        f"- Tracker items: **{rep['tracker_items']}** | FAIL=**{rep['counts']['FAIL']}**, WARN=**{rep['counts']['WARN']}**",
        "",
    ]
    if not rep["findings"]:
        lines.append("All R&R coverage, locator, placeholder, and tone checks passed.")
    else:
        lines.append("| Severity | Rule | Location | Match | Guidance |")
        lines.append("|---|---|---|---|---|")
        for f in rep["findings"]:
            msg = f["message"].replace("|", "\\|")
            mt = str(f["match"]).replace("|", "\\|")
            lines.append(f"| **{f['severity']}** | `{f['rule']}` | `{f['location']}` | `{mt}` | {msg} |")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="R&R tracker CSV initializer and deterministic rebuttal auditor.")
    ap.add_argument("--init-csv", type=Path, help="Parse raw reviewer comments (.md/.txt) into an R&R tracker CSV.")
    ap.add_argument("--out", type=Path, help="Output path for --init-csv (default: rr_tracker.csv).")
    ap.add_argument("--audit", action="store_true", help="Audit a rebuttal response against tracker CSV and optional manuscript.")
    ap.add_argument("--tracker", type=Path, help="Path to rr_tracker.csv.")
    ap.add_argument("--response", type=Path, help="Path to response_to_reviewers.md/.tex.")
    ap.add_argument("--manuscript", type=Path, default=None, help="Optional revised manuscript (.tex/.md) to verify claimed locators.")
    ap.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output.")
    args = ap.parse_args()

    if args.init_csv:
        if not args.init_csv.is_file():
            print(f"Review file not found: {args.init_csv}", file=sys.stderr)
            return 2
        rows = parse_review_comments_to_rows(args.init_csv.read_text(encoding="utf-8", errors="replace"))
        out = args.out or Path("rr_tracker.csv")
        write_tracker_csv(rows, out)
        print(f"Wrote {len(rows)} atomic review item(s) to {out}")
        return 0

    if args.audit:
        if not args.tracker or not args.tracker.is_file():
            print("Missing or invalid --tracker CSV.", file=sys.stderr)
            return 2
        if not args.response or not args.response.is_file():
            print("Missing or invalid --response file.", file=sys.stderr)
            return 2
        rep = audit_rebuttal(args.tracker, args.response, args.manuscript)
        if args.as_json:
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print(format_markdown(rep))
        return 1 if rep["counts"]["FAIL"] > 0 else 0

    ap.print_help(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
