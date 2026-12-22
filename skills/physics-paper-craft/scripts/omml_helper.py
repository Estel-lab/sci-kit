#!/usr/bin/env python3
"""Shared LaTeX -> Microsoft Word native OMML helper with built-in pitfall guards.

Encapsulates the production lessons from latex2mathml + Microsoft Office MML2OMML.XSL:
  1. Never mangle LaTeX row-breaks (`\\ `) inside `\\begin{cases}`/`aligned` into literal `text`
     (only replace single escaped spaces `(?<!\\)\\ `).
  2. Reject `\\underbrace` / `\\overbrace` by default (they collapse to tiny stubs in OMML;
     stack multiple centered `<m:oMathPara>` rows instead).
  3. Flag or auto-normalize nested parentheses inside superscripted powers `(...(...))^{-1}`
     -> `\\left[...(...)\\right]^{-1}` (prevents empty `( )^{-1}` delimiters in OMML).
  4. Flag ASCII control chars (`< 0x20`, e.g., `\\a` from unescaped `\\alpha` in non-raw Python strings).
  5. Inspect generated `<m:oMath>` trees immediately for empty `<m:d>` or leaked `text` runs.

Can be imported by python-docx build scripts OR run as a standalone LaTeX static checker:
  python3 skills/physics-paper-craft/scripts/omml_helper.py --check-latex "(I - Q(m\\alpha))^{-1}"
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from typing import Iterable

MATH_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

DEFAULT_FONT_MATH = "STIX Two Math"

DEFAULT_UPRIGHT_TOKENS = frozenset({
    "max", "min", "log", "ln", "exp", "lim", "det", "sin", "cos", "tan",
    "Cov", "Var", "Corr", "E", "M1", "M2", "M2a", "M2b", "M3",
    "birth", "fl", "no", "imp", "exit", "inj", "spine", "loc", "bulk",
    "HDII", "true", "Term", "tot", "sib", "main", "Hg", "Cd", "Te",
    "Kane", "ball", "POP", "alloy", "eff", "geo", "flag",
})

XSL_CANDIDATES = (
    Path(r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"),
    Path(r"C:\Program Files (x86)\Microsoft Office\root\Office16\MML2OMML.XSL"),
    Path("/mnt/c/Program Files/Microsoft Office/root/Office16/MML2OMML.XSL"),
    Path("/mnt/c/Program Files (x86)/Microsoft Office/root/Office16/MML2OMML.XSL"),
)

# Nested parentheses directly preceding a superscript `^`, e.g. `(I - Q(m\alpha))^{-1}`
NESTED_PAREN_POW_RE = re.compile(r"\(([^()]*\([^()]*\)[^()]*)\)\^")
BRACE_DECORATOR_RE = re.compile(r"\\(underbrace|overbrace)\b")
CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def check_latex_source(expr: str) -> list[dict[str, str]]:
    """Pure-stdlib static check for LaTeX patterns known to break MML2OMML.XSL."""
    findings: list[dict[str, str]] = []
    if CONTROL_CHAR_RE.search(expr):
        bad = [hex(ord(ch)) for ch in CONTROL_CHAR_RE.findall(expr)]
        findings.append({
            "severity": "FAIL",
            "rule": "LATEX-CONTROL-CHAR",
            "message": f"ASCII control character(s) {bad} found (likely unescaped \\a/\\b/\\f/\\r/\\t in a non-raw Python string).",
        })
    for m in BRACE_DECORATOR_RE.finditer(expr):
        findings.append({
            "severity": "FAIL",
            "rule": "OMML-UNSAFE-UNDERBRACE",
            "message": f"\\{m.group(1)} collapses in Word OMML; split into stacked <m:oMathPara> lines instead.",
        })
    for m in NESTED_PAREN_POW_RE.finditer(expr):
        findings.append({
            "severity": "WARN",
            "rule": "OMML-NESTED-PAREN-POWER",
            "message": f"Nested parentheses before superscript `{m.group(0)}` can render empty in MML2OMML; use \\left[...\\right]^.",
        })
    return findings


def sanitize_latex_for_mathml(
    expr: str,
    *,
    allow_groupchr: bool = False,
    fix_nested_paren_pow: bool = True,
) -> str:
    """Normalize LaTeX macros safely for latex2mathml -> MML2OMML.XSL conversion."""
    if CONTROL_CHAR_RE.search(expr):
        raise ValueError("LaTeX input contains ASCII control characters (use raw strings r'...' or escape backslashes).")
    if not allow_groupchr and BRACE_DECORATOR_RE.search(expr):
        raise ValueError("\\underbrace/\\overbrace collapse in Word OMML; use stacked multi-line equations instead.")

    s = expr.strip()
    if fix_nested_paren_pow:
        s = NESTED_PAREN_POW_RE.sub(lambda m: r"\left[" + m.group(1) + r"\right]^", s)

    s = s.replace(r"\text{--}", r"\text{–}")
    s = s.replace(r"\mathbb{E}", r"\mathrm{E}")
    s = s.replace(r"\perp", r"\bot")
    s = s.replace(r"\simeq", r"\approx")
    s = re.sub(r"\\(max|min|lim|det)\b", lambda m: r"\mathrm{" + m.group(1) + "}", s)
    s = s.replace(r"\qquad", r"\text{      }")
    s = s.replace(r"\quad", r"\text{   }")
    s = s.replace(r"\, ", r"\text{ }")
    s = s.replace(r"\,", r"\text{ }")
    # Preserve row-breaks `\\` in cases/arrays while adding spacing after prose commas
    s = re.sub(r"(?<!\\),\s+(?!\\\\)", lambda _: r",\text{ }", s)
    s = re.sub(r"\\Bigl([\(\[\{])", r"\\left\1", s)
    s = re.sub(r"\\Bigr([\)\]\}])", r"\\right\1", s)
    s = re.sub(r"\\bigl([\(\[\{])", r"\1", s)
    s = re.sub(r"\\bigr([\)\]\}])", r"\1", s)
    # CRITICAL: Only replace single escaped space `\ `, NEVER LaTeX row-break `\\ `!
    s = re.sub(r"(?<!\\)\\ ", r"\\text{ }", s)
    return s


def load_omml_xslt(xsl_path: Path | None = None):
    """Load Microsoft Office MML2OMML.XSL as an lxml XSLT transform."""
    from lxml import etree  # lazy import so pure-stdlib callers work anywhere

    candidates: list[Path] = []
    if xsl_path is not None:
        candidates.append(Path(xsl_path))
    if os.environ.get("MML2OMML_XSL"):
        candidates.append(Path(os.environ["MML2OMML_XSL"]))
    candidates.extend(XSL_CANDIDATES)
    for cand in candidates:
        if cand.is_file():
            return etree.XSLT(etree.parse(str(cand)))
    raise FileNotFoundError(
        "MML2OMML.XSL not found. Install Microsoft Office or set MML2OMML_XSL."
    )


def check_omml_element(omml_root) -> list[dict[str, str]]:
    """Inspect an <m:oMath> XML tree (lxml or xml.etree) for known rendering defects."""
    findings: list[dict[str, str]] = []
    for d in omml_root.findall(f".//{{{MATH_NS}}}d"):
        elems = d.findall(f"{{{MATH_NS}}}e")
        texts = "".join((t.text or "") for e in elems for t in e.findall(f".//{{{MATH_NS}}}t")).strip()
        if not texts:
            findings.append({
                "severity": "FAIL",
                "rule": "OMML-EMPTY-DELIMITER",
                "message": "Empty <m:d> delimiter pair (e.g. rendered as `( )`).",
            })
    for gc in omml_root.findall(f".//{{{MATH_NS}}}groupChr"):
        findings.append({
            "severity": "FAIL",
            "rule": "OMML-COLLAPSED-GROUPCHR",
            "message": "<m:groupChr> (from \\underbrace/\\overbrace) collapses in Word OMML.",
        })
    for mt in omml_root.findall(f".//{{{MATH_NS}}}t"):
        txt = mt.text or ""
        if CONTROL_CHAR_RE.search(txt):
            findings.append({
                "severity": "FAIL",
                "rule": "OMML-CONTROL-CHAR",
                "message": f"Control character in <m:t>: {txt!r}",
            })
        if re.fullmatch(r"\s*text\s*", txt):
            findings.append({
                "severity": "FAIL",
                "rule": "OMML-LEAKED-TEXT-TOKEN",
                "message": "Literal `text` run inside <m:t> (typically a mangled `\\\\ ` -> `\\\\text{ }`).",
            })
    return findings


def latex_to_omml_element(
    latex_expr: str,
    *,
    xslt=None,
    size_pt: float = 10.5,
    upright_tokens: Iterable[str] = DEFAULT_UPRIGHT_TOKENS,
    math_font: str = DEFAULT_FONT_MATH,
    strict: bool = True,
):
    """Convert LaTeX math into a validated Microsoft Word <m:oMath> lxml element."""
    from lxml import etree
    import latex2mathml.converter

    if xslt is None:
        xslt = load_omml_xslt()
    cleaned = sanitize_latex_for_mathml(latex_expr)
    mml_str = latex2mathml.converter.convert(cleaned)
    mml_root = etree.fromstring(mml_str.encode("utf-8"))
    omml_root = xslt(mml_root).getroot()

    upright = set(upright_tokens)
    sz_half_pt = str(int(round(size_pt * 2)))
    for mr in omml_root.findall(f".//{{{MATH_NS}}}r"):
        mt = mr.find(f"{{{MATH_NS}}}t")
        if mt is not None and mt.text and mt.text.strip() in upright:
            mrpr = mr.find(f"{{{MATH_NS}}}rPr")
            if mrpr is None:
                mrpr = etree.Element(f"{{{MATH_NS}}}rPr")
                mr.insert(0, mrpr)
            if mrpr.find(f"{{{MATH_NS}}}nor") is None:
                etree.SubElement(mrpr, f"{{{MATH_NS}}}nor")
        rpr = mr.find(f"{{{WORD_NS}}}rPr")
        if rpr is None:
            rpr = etree.Element(f"{{{WORD_NS}}}rPr")
            mr.insert(0, rpr)
        rfonts = rpr.find(f"{{{WORD_NS}}}rFonts")
        if rfonts is None:
            rfonts = etree.Element(f"{{{WORD_NS}}}rFonts")
            rpr.insert(0, rfonts)
        rfonts.set(f"{{{WORD_NS}}}ascii", math_font)
        rfonts.set(f"{{{WORD_NS}}}hAnsi", math_font)
        sz = rpr.find(f"{{{WORD_NS}}}sz")
        if sz is None:
            sz = etree.SubElement(rpr, f"{{{WORD_NS}}}sz")
        sz.set(f"{{{WORD_NS}}}val", sz_half_pt)

    if strict:
        errs = [f for f in check_omml_element(omml_root) if f["severity"] == "FAIL"]
        if errs:
            msg = "; ".join(f"{e['rule']}: {e['message']}" for e in errs)
            raise ValueError(f"OMML validation failed for `{latex_expr}`: {msg}")
    return omml_root


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Static checker & sanitizer for LaTeX -> Word OMML expressions.")
    ap.add_argument("--check-latex", metavar="EXPR", help="Run static pitfall checks and print sanitized LaTeX.")
    args = ap.parse_args(argv)
    if not args.check_latex:
        ap.print_help()
        return 0
    findings = check_latex_source(args.check_latex)
    for f in findings:
        print(f"[{f['severity']}] {f['rule']}: {f['message']}")
    if any(f["severity"] == "FAIL" for f in findings):
        return 1
    print("Sanitized:", sanitize_latex_for_mathml(args.check_latex))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
