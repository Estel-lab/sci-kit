#!/usr/bin/env python3
"""Generate sci-kit's canonical Pandoc academic reference template:
  templates/academic_reference.docx

Starts from `pandoc --print-default-data-file reference.docx` so every Pandoc
built-in style ID (Title, Subtitle, Heading1..5, BodyText, FirstParagraph,
Compact, Table, SourceCode, BlockText, etc.) remains 100% compatible with
Pandoc's DOCX writer, then upgrades:
  - A4 page geometry (2.3 cm L/R, 2.2 cm T/B)
  - Bilingual typography: Times New Roman + SimSun (body), Microsoft YaHei (headings),
    Consolas (code), Cambria Math (OMML math)
  - Deep navy / academic blue heading hierarchy with keepNext and H1 bottom rule
  - Booktabs three-line Table style (no vertical borders, crisp top/header/bottom rules)
  - Zero ZIP directory entries

Usage:
  python3 scripts/build_reference_docx.py [--out templates/academic_reference.docx]
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = REPO_ROOT / "templates/academic_reference.docx"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"

# Register standard OOXML namespaces so ElementTree preserves clean prefixes
NS_MAP = {
    "w": W_NS,
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
    "w15": "http://schemas.microsoft.com/office/word/2012/wordml",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}
for _prefix, _uri in NS_MAP.items():
    ET.register_namespace(_prefix, _uri)


def _ensure(parent: ET.Element, tag: str) -> ET.Element:
    el = parent.find(tag)
    if el is None:
        el = ET.SubElement(parent, tag)
    return el


def _set_fonts(rPr: ET.Element, latin: str, east_asia: str) -> None:
    rf = _ensure(rPr, f"{W}rFonts")
    for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        rf.attrib.pop(f"{W}{attr}", None)
    rf.set(f"{W}ascii", latin)
    rf.set(f"{W}hAnsi", latin)
    rf.set(f"{W}eastAsia", east_asia)
    rf.set(f"{W}cs", latin)


def _set_size(rPr: ET.Element, pt: float) -> None:
    val = str(int(round(pt * 2)))
    _ensure(rPr, f"{W}sz").set(f"{W}val", val)
    _ensure(rPr, f"{W}szCs").set(f"{W}val", val)


def _set_color(rPr: ET.Element, hex_rgb: str) -> None:
    col = _ensure(rPr, f"{W}color")
    for attr in ("themeColor", "themeShade", "themeTint"):
        col.attrib.pop(f"{W}{attr}", None)
    col.set(f"{W}val", hex_rgb)


def _set_bold(rPr: ET.Element, bold: bool = True) -> None:
    if bold:
        _ensure(rPr, f"{W}b")
        _ensure(rPr, f"{W}bCs")
    else:
        for tag in (f"{W}b", f"{W}bCs"):
            el = rPr.find(tag)
            if el is not None:
                rPr.remove(el)


def _patch_styles(xml_bytes: bytes) -> bytes:
    root = ET.fromstring(xml_bytes)

    # 1. docDefaults: Times New Roman + SimSun 10.5 pt, 1.22 line spacing
    dd = _ensure(root, f"{W}docDefaults")
    rPrDef = _ensure(_ensure(dd, f"{W}rPrDefault"), f"{W}rPr")
    _set_fonts(rPrDef, "Times New Roman", "SimSun")
    _set_size(rPrDef, 10.5)
    _set_color(rPrDef, "1F2937")
    pPrDef = _ensure(_ensure(dd, f"{W}pPrDefault"), f"{W}pPr")
    sp_def = _ensure(pPrDef, f"{W}spacing")
    sp_def.set(f"{W}after", "100")
    sp_def.set(f"{W}line", "293")
    sp_def.set(f"{W}lineRule", "auto")

    styles_by_id = {
        st.get(f"{W}styleId"): st
        for st in root.findall(f"{W}style")
        if st.get(f"{W}styleId")
    }

    def style_para(
        sid: str,
        *,
        latin: str,
        ea: str,
        pt: float,
        color: str,
        bold: bool = False,
        before: int | None = None,
        after: int | None = None,
        keep_next: bool = False,
        bottom_border: tuple[str, str] | None = None,
        align: str | None = None,
    ) -> None:
        st = styles_by_id.get(sid)
        if st is None:
            return
        rPr = _ensure(st, f"{W}rPr")
        _set_fonts(rPr, latin, ea)
        _set_size(rPr, pt)
        _set_color(rPr, color)
        _set_bold(rPr, bold)
        pPr = _ensure(st, f"{W}pPr")
        if before is not None or after is not None:
            sp = _ensure(pPr, f"{W}spacing")
            if before is not None:
                sp.set(f"{W}before", str(before))
            if after is not None:
                sp.set(f"{W}after", str(after))
        if keep_next:
            _ensure(pPr, f"{W}keepNext")
        if align is not None:
            _ensure(pPr, f"{W}jc").set(f"{W}val", align)
        if bottom_border is not None:
            bcolor, bsz = bottom_border
            pBdr = _ensure(pPr, f"{W}pBdr")
            bot = _ensure(pBdr, f"{W}bottom")
            bot.set(f"{W}val", "single")
            bot.set(f"{W}sz", bsz)
            bot.set(f"{W}space", "4")
            bot.set(f"{W}color", bcolor)

    for body_id in ("Normal", "BodyText", "FirstParagraph", "Compact"):
        style_para(body_id, latin="Times New Roman", ea="SimSun", pt=10.5, color="1F2937", bold=False)

    style_para("Title", latin="Times New Roman", ea="Microsoft YaHei", pt=16.5, color="1B365D", bold=True, before=60, after=100, keep_next=True, align="center")
    style_para("Subtitle", latin="Times New Roman", ea="Microsoft YaHei", pt=11.0, color="4B5563", bold=False, before=0, after=160, keep_next=True, align="center")
    style_para("Author", latin="Times New Roman", ea="SimSun", pt=10.5, color="374151", bold=False, before=0, after=60, align="center")
    style_para("Date", latin="Times New Roman", ea="SimSun", pt=9.5, color="6B7280", bold=False, before=0, after=140, align="center")
    style_para("Heading1", latin="Times New Roman", ea="Microsoft YaHei", pt=13.0, color="1B365D", bold=True, before=260, after=100, keep_next=True, bottom_border=("1B365D", "8"))
    style_para("Heading2", latin="Times New Roman", ea="Microsoft YaHei", pt=11.2, color="0038D8", bold=True, before=200, after=70, keep_next=True)
    style_para("Heading3", latin="Times New Roman", ea="Microsoft YaHei", pt=10.5, color="1F2937", bold=True, before=150, after=50, keep_next=True)
    style_para("Caption", latin="Times New Roman", ea="Microsoft YaHei", pt=9.5, color="1F2937", bold=False, before=100, after=80, keep_next=True)
    style_para("TableCaption", latin="Times New Roman", ea="Microsoft YaHei", pt=9.5, color="1F2937", bold=False, before=100, after=80, keep_next=True)
    style_para("BlockText", latin="Times New Roman", ea="SimSun", pt=9.8, color="374151", bold=False, before=80, after=80)
    style_para("SourceCode", latin="Consolas", ea="SimSun", pt=9.2, color="1B365D", bold=False, before=60, after=60)

    # Inline code character style
    vc = styles_by_id.get("VerbatimChar")
    if vc is not None:
        rPr = _ensure(vc, f"{W}rPr")
        _set_fonts(rPr, "Consolas", "SimSun")
        _set_size(rPr, 9.5)
        _set_color(rPr, "1B365D")

    # Booktabs three-line Table style
    tbl_st = styles_by_id.get("Table")
    if tbl_st is not None:
        rPr = _ensure(tbl_st, f"{W}rPr")
        _set_fonts(rPr, "Times New Roman", "SimSun")
        _set_size(rPr, 9.3)
        _set_color(rPr, "1F2937")
        tblPr = _ensure(tbl_st, f"{W}tblPr")
        for old in list(tblPr.findall(f"{W}tblBorders")):
            tblPr.remove(old)
        bdr = ET.SubElement(tblPr, f"{W}tblBorders")
        for side, val, sz, col in (
            ("top", "single", "12", "111111"),
            ("bottom", "single", "12", "111111"),
            ("insideH", "single", "4", "CBD5E1"),
            ("left", "none", "0", "auto"),
            ("right", "none", "0", "auto"),
            ("insideV", "none", "0", "auto"),
        ):
            el = ET.SubElement(bdr, f"{W}{side}")
            el.set(f"{W}val", val)
            if sz != "0":
                el.set(f"{W}sz", sz)
                el.set(f"{W}space", "0")
                el.set(f"{W}color", col)
        for old in list(tblPr.findall(f"{W}tblCellMar")):
            tblPr.remove(old)
        cm = ET.SubElement(tblPr, f"{W}tblCellMar")
        for side, wv in (("top", "65"), ("bottom", "65"), ("left", "95"), ("right", "95")):
            el = ET.SubElement(cm, f"{W}{side}")
            el.set(f"{W}w", wv)
            el.set(f"{W}type", "dxa")

        # First-row header shading + crisp rule
        for old in list(tbl_st.findall(f"{W}tblStylePr")):
            if old.get(f"{W}type") == "firstRow":
                tbl_st.remove(old)
        fr = ET.SubElement(tbl_st, f"{W}tblStylePr")
        fr.set(f"{W}type", "firstRow")
        fr_rPr = ET.SubElement(fr, f"{W}rPr")
        _set_fonts(fr_rPr, "Times New Roman", "Microsoft YaHei")
        _set_bold(fr_rPr, True)
        _set_color(fr_rPr, "1B365D")
        fr_tcPr = ET.SubElement(fr, f"{W}tcPr")
        shd = ET.SubElement(fr_tcPr, f"{W}shd")
        shd.set(f"{W}val", "clear")
        shd.set(f"{W}color", "auto")
        shd.set(f"{W}fill", "EBF1F8")
        tcBdr = ET.SubElement(fr_tcPr, f"{W}tcBorders")
        hb = ET.SubElement(tcBdr, f"{W}bottom")
        hb.set(f"{W}val", "single")
        hb.set(f"{W}sz", "8")
        hb.set(f"{W}space", "0")
        hb.set(f"{W}color", "111111")

    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _patch_document_page_setup(xml_bytes: bytes) -> bytes:
    root = ET.fromstring(xml_bytes)
    body = root.find(f"{W}body")
    if body is not None:
        sectPr = _ensure(body, f"{W}sectPr")
        pgSz = _ensure(sectPr, f"{W}pgSz")
        # A4 portrait: 210 mm x 297 mm = 11906 x 16838 dxa
        pgSz.set(f"{W}w", "11906")
        pgSz.set(f"{W}h", "16838")
        pgMar = _ensure(sectPr, f"{W}pgMar")
        pgMar.set(f"{W}top", "1247")     # 2.2 cm
        pgMar.set(f"{W}bottom", "1247")  # 2.2 cm
        pgMar.set(f"{W}left", "1304")    # 2.3 cm
        pgMar.set(f"{W}right", "1304")   # 2.3 cm
        pgMar.set(f"{W}header", "708")
        pgMar.set(f"{W}footer", "708")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def build_reference_docx(out_path: Path) -> None:
    raw = subprocess.check_output(["pandoc", "--print-default-data-file", "reference.docx"])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tf:
        tf.write(raw)
        tmp_in = Path(tf.name)
    try:
        with zipfile.ZipFile(tmp_in, "r") as zin, zipfile.ZipFile(
            out_path, "w", compression=zipfile.ZIP_DEFLATED
        ) as zout:
            for item in zin.infolist():
                if item.filename.endswith("/"):
                    continue  # never emit ZIP directory entries
                data = zin.read(item.filename)
                if item.filename == "word/styles.xml":
                    data = _patch_styles(data)
                elif item.filename == "word/document.xml":
                    data = _patch_document_page_setup(data)
                zout.writestr(item.filename, data)
    finally:
        tmp_in.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build canonical academic reference.docx for Pandoc.")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output .docx template path.")
    args = ap.parse_args(argv)
    build_reference_docx(args.out)
    print(f"Wrote {args.out} ({args.out.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
