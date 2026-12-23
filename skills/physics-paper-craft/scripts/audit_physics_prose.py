#!/usr/bin/env python3
"""Deterministic first-pass auditor for physics-paper-craft's 5 red-line rules.

Pure Python stdlib. Scans .md, .tex, or .txt drafts for mechanical indicators of:
  1. CURVE-RECITAL-OPENER     : Paragraphs starting with "Fig. X shows..." / "如图X所示" (Rule 1)
  2. BANNED-COINAGE-OR-JARGON : Coined labels & non-physics engineering/marketing terms (Rule 3)
  3. NUMERIC-DENSITY-HIGH     : Prose paragraphs overloaded with decimal readouts from figures (Rule 4)
  4. OVER-DEFENSIVE-CLICHE    : Repetitive disclaimers or empty generic closer clichés (Rule 5)

Usage:
  python3 audit_physics_prose.py draft.md
  python3 audit_physics_prose.py draft.tex --extra-ban "custom-coinage,某生造词" --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

RECITAL_PATTERNS = [
    re.compile(r"^(?:Fig(?:ure)?\.?\s*\d+[a-z()]*|Panel\s+[a-z()]+)\s+(?:shows|illustrates|presents|displays|depicts|plots|compares)\b", re.I),
    re.compile(r"^As\s+shown\s+in\s+Fig(?:ure)?\.?\s*\d+", re.I),
    re.compile(r"^(?:如图|图)\s*\d+\s*(?:\([a-zA-Z]\)|[a-zA-Z])?\s*(?:所示|展示了|给出了|显示了|描绘了)"),
]

DEFAULT_BANNED_TERMS = [
    # Verified user-flagged Chinese coinages & non-physics engineering terms
    ("受限轻尾", "State the literal physical tail behavior instead of a coined 4-character label."),
    ("重尾级联", "Describe the multiplicative tail distribution literally."),
    ("传统接收机", "Use exact statistical/detector physics phrasing instead of systems-engineering jargon."),
    ("赋能", "Remove non-physics buzzword."),
    ("抓手", "Remove non-physics buzzword."),
    ("降维打击", "Remove colloquial marketing phrase."),
    # English AI coinages & non-physics hype
    ("supervision paradox", "Replace coined branding label with literal mechanism."),
    ("cascade-locking regime", "Replace coined label unless rigorously defined/cited."),
    ("game-changer", "Remove hype phrasing."),
    ("delve into", "Replace AI cliché with direct analytical verb."),
    ("paradigm shift", "Avoid grandiose unsubstantiated framing."),
]

CLICHE_PATTERNS = [
    (re.compile(r"\b(?:it should be noted that|it is worth noting that|it must be emphasized that)\b", re.I),
     "Trim throat-clearing / defensive filler; state the scope boundary cleanly once."),
    (re.compile(r"\b(?:opens new avenues|paves the way for|future work will (?:explore|investigate))\b", re.I),
     "Replace generic closer cliché with a concrete criterion-based next-step payoff (Rule 5)."),
    (re.compile(r"(?:值得注意的是|需要指出的是|为未来研究开辟了新道路)"),
     "Trim defensive/cliché filler; state the physical rule or bounded payoff directly."),
]

DECIMAL_RE = re.compile(r"(?<![A-Za-z0-9_.])\d+\.\d+(?![A-Za-z0-9_.])")
TONE_RULES_PATH = Path(__file__).resolve().parents[3] / "references" / "academic_tone_rules.json"


def _load_shared_tone_rules() -> list[dict[str, Any]]:
    if not TONE_RULES_PATH.is_file():
        return []
    data = json.loads(TONE_RULES_PATH.read_text(encoding="utf-8"))
    out: list[dict[str, Any]] = []
    for fam in data.get("families", []):
        flags = re.I if fam.get("case_insensitive") else 0
        sev = "WARN" if fam.get("severity", "FAIL").upper() == "WARN" else "ERROR"
        out.append({
            "id": fam["id"],
            "label": fam.get("label", fam["id"]),
            "severity": sev,
            "regex": re.compile(fam["pattern"], flags),
            "suggestion": fam.get("suggestion", ""),
        })
    return out

# Three-condition uncited empirical assertion patterns (opt-in via --check-uncited)
UNCITED_EMPIRICAL_RE = re.compile(
    r"\b(?:demonstrated|showed|observed|reported|proved|confirmed|established|measured|found\s+that|revealed\s+that)\b"
    r"|\b\d+(?:\.\d+)?%"
    r"|\b(?:most|several|numerous|previous\s+studies|prior\s+work|earlier\s+reports|widely\s+accepted|commonly\s+assumed)\b",
    re.I,
)
CITATION_MARKER_RE = re.compile(
    r"\\cite[a-zA-Z*]*\s*(?:\[[^\]]*\]\s*){0,2}\{[^}]+\}"
    r"|\[@[A-Za-z0-9_:-]+"
    r"|\[\s*\d+(?:\s*[-–,]\s*\d+)*\s*\]"
    r"|\([A-Z][A-Za-z-]+(?:\s+et\s+al\.?)?,?\s*(?:19|20)\d{2}[a-z]?\)"
    r"|\bet\s+al\.?\s*\((?:19|20)\d{2}\)"
)
DEFINITIONAL_OR_SELF_RE = re.compile(
    r"\b(?:is\s+defined\s+as|refers?\s+to|we\s+define|denotes?|here\s+we|in\s+this\s+(?:work|paper|study|letter|section)|"
    r"our\s+(?:model|results|data|measurements|simulations|calculations|device|analysis|framework)|"
    r"we\s+(?:show|demonstrate|observe|find|report|measure|calculate|compute|obtain|propose|derive)|"
    r"Fig(?:ure)?\.?\s*\d+|Table\s*\d+|Eq(?:uation)?\.?\s*\(?\d+|Section\s*\d+|Sec\.\s*\d+)\b",
    re.I,
)


def _split_sentences(para: str) -> list[str]:
    # Protect common abbreviations before sentence splitting
    protected = re.sub(r"\b(Fig|Eq|Ref|Sec|Tab|al|et|vs|cf|e\.g|i\.e|Dr|Prof)\.", r"\1<DOT>", para)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\\])", protected)
    return [p.replace("<DOT>", ".").strip() for p in parts if p.strip()]


def _detect_uncited_in_para(para: str) -> list[str]:
    """Return sentences with empirical/quantitative assertions lacking a citation in self or adjacent sentence."""
    sents = _split_sentences(para)
    hits: list[str] = []
    for idx, sent in enumerate(sents):
        if not UNCITED_EMPIRICAL_RE.search(sent):
            continue
        if DEFINITIONAL_OR_SELF_RE.search(sent):
            continue
        window = " ".join(sents[max(0, idx - 1) : min(len(sents), idx + 2)])
        if CITATION_MARKER_RE.search(window):
            continue
        hits.append(sent)
    return hits


def _extract_paragraphs(text: str) -> list[tuple[int, str]]:
    """Split text into (start_line, paragraph_text), skipping fenced code blocks, tables, headings, captions."""
    lines = text.splitlines()
    paras: list[tuple[int, str]] = []
    buf: list[str] = []
    start_ln = 1
    in_fence = False

    def flush() -> None:
        nonlocal buf
        if buf:
            joined = " ".join(s.strip() for s in buf if s.strip()).strip()
            if joined:
                paras.append((start_ln, joined))
            buf = []

    for ln, raw in enumerate(lines, start=1):
        st = raw.strip()
        if st.startswith(("```", "~~~")):
            flush()
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        # Skip headings, table rows, horizontal rules, LaTeX comments, display math delimiters
        if not st or st.startswith(("#", "|", "---", "===", "%", "$$", "\\begin{", "\\end{", "\\caption")):
            flush()
            continue
        if not buf:
            start_ln = ln
        buf.append(st)
    flush()
    return paras


def audit_prose(
    text: str,
    *,
    extra_ban: list[str] | None = None,
    max_decimals_per_para: int = 6,
    check_uncited: bool = False,
) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    banned = list(DEFAULT_BANNED_TERMS)
    for term in extra_ban or []:
        t = term.strip()
        if t:
            banned.append((t, "Custom banned coinage / non-physics term."))

    # Line-level checks for banned terms, shared academic tone families, and clichés
    tone_rules = _load_shared_tone_rules()
    in_fence = False
    for ln, raw in enumerate(text.splitlines(), start=1):
        st = raw.strip()
        if st.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence or st.startswith("%"):
            continue
        low = st.lower()
        seen_terms: set[str] = set()
        for term, hint in banned:
            if term.lower() in low:
                seen_terms.add(term.lower())
                findings.append({
                    "line": ln,
                    "severity": "ERROR",
                    "rule": "BANNED-COINAGE-OR-JARGON",
                    "match": term,
                    "message": f"Forbidden coinage/non-physics term '{term}'. {hint}",
                })
        for fam in tone_rules:
            for tm in fam["regex"].finditer(st):
                tok = tm.group(0)
                if tok.lower() in seen_terms:
                    continue
                seen_terms.add(tok.lower())
                findings.append({
                    "line": ln,
                    "severity": fam["severity"],
                    "rule": "NON-ACADEMIC-TONE",
                    "match": tok,
                    "message": f"[{fam['label']}] Non-academic/colloquial term '{tok}'. {fam['suggestion']}",
                })
        for pat, hint in CLICHE_PATTERNS:
            for m in pat.finditer(st):
                findings.append({
                    "line": ln,
                    "severity": "WARN",
                    "rule": "OVER-DEFENSIVE-CLICHE",
                    "match": m.group(0),
                    "message": f"Cliché/over-defensive phrase '{m.group(0)}'. {hint}",
                })

    # Paragraph-level checks
    paras = _extract_paragraphs(text)
    for start_ln, para in paras:
        is_recital = False
        for pat in RECITAL_PATTERNS:
            m = pat.match(para)
            if m:
                is_recital = True
                findings.append({
                    "line": start_ln,
                    "severity": "WARN",
                    "rule": "CURVE-RECITAL-OPENER",
                    "match": m.group(0),
                    "message": f"Paragraph opens with figure-recital '{m.group(0)}' — lead with the physical question or causal exclusion (Rule 1).",
                })
                break

        # Skip true figure/table captions (e.g., "**Fig. 2.** ..." or "Figure 2: ...") for numeric density
        is_caption = (not is_recital) and bool(
            re.match(r"^(?:\*\*)?(?:Fig(?:ure)?\.?\s*\d+|Table\s*\d+|图\s*\d+|表\s*\d+)\s*(?:[:.\uFF1A\u2014—]|\*\*)", para, re.I)
        )
        if is_caption:
            continue

        # Remove inline math/URLs/DOIs before counting decimal readouts
        clean_p = re.sub(r"https?://\S+|10\.\d{4,9}/\S+", " ", para)
        decimals = DECIMAL_RE.findall(clean_p)
        if len(decimals) >= max_decimals_per_para:
            findings.append({
                "line": start_ln,
                "severity": "WARN",
                "rule": "NUMERIC-DENSITY-HIGH",
                "match": f"{len(decimals)} decimals ({', '.join(decimals[:5])}...)",
                "message": f"Paragraph packs {len(decimals)} decimal values — check if detailed readouts belong in figures/tables/captions (Rule 4).",
            })

        if check_uncited:
            for sent in _detect_uncited_in_para(para):
                snippet = (sent[:85] + "...") if len(sent) > 88 else sent
                findings.append({
                    "line": start_ln,
                    "severity": "WARN",
                    "rule": "UNCITED-EMPIRICAL-ASSERTION",
                    "match": snippet,
                    "message": "Empirical/quantitative background claim has no citation in this or adjacent sentence (verify if literature citation is needed).",
                })

    findings.sort(key=lambda f: (f["line"], 0 if f["severity"] == "ERROR" else 1, f["rule"]))
    errs = sum(1 for f in findings if f["severity"] == "ERROR")
    warns = sum(1 for f in findings if f["severity"] == "WARN")
    return {
        "paragraphs_checked": len(paras),
        "verdict": "FAIL" if errs else ("WARN" if warns else "PASS"),
        "counts": {"ERROR": errs, "WARN": warns},
        "findings": findings,
    }


def format_markdown(path: Path, rep: dict[str, Any]) -> str:
    lines = [
        f"# Physics Paper Craft Audit [{rep['verdict']}]: `{path.name}`",
        f"- Paragraphs checked: **{rep['paragraphs_checked']}** | ERROR=**{rep['counts']['ERROR']}**, WARN=**{rep['counts']['WARN']}**",
        "",
    ]
    if not rep["findings"]:
        lines.append("All mechanical physics-craft checks passed.")
    else:
        lines.append("| Line | Severity | Rule | Match | Guidance |")
        lines.append("|---:|---|---|---|---|")
        for f in rep["findings"]:
            msg = f["message"].replace("|", "\\|")
            mt = f["match"].replace("|", "\\|")
            lines.append(f"| {f['line']} | **{f['severity']}** | `{f['rule']}` | `{mt}` | {msg} |")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministic audit for physics-paper-craft red-line rules.")
    ap.add_argument("file", type=Path, help="Manuscript draft (.md, .tex, .txt).")
    ap.add_argument("--extra-ban", default="", help="Comma-separated extra banned terms.")
    ap.add_argument("--max-decimals", type=int, default=6, help="Decimal threshold per paragraph (default: 6).")
    ap.add_argument("--check-uncited", action="store_true", help="Also flag empirical/quantitative background claims lacking nearby citations.")
    ap.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output.")
    args = ap.parse_args()

    if not args.file.is_file():
        print(f"File not found: {args.file}", file=sys.stderr)
        return 2

    extra = [s for s in args.extra_ban.split(",") if s.strip()]
    rep = audit_prose(
        args.file.read_text(encoding="utf-8", errors="replace"),
        extra_ban=extra,
        max_decimals_per_para=args.max_decimals,
        check_uncited=args.check_uncited,
    )
    if args.as_json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(args.file, rep))
    return 1 if rep["counts"]["ERROR"] > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
