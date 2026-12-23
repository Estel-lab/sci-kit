#!/usr/bin/env python3
"""Generate science-pub's canonical Pandoc academic reference templates:
  - templates/ucas_reference.docx     (UCAS 2022 thesis typography, NO cover page)
  - templates/academic_reference.docx (Compact modern technical-note preset)

Both start from `pandoc --print-default-data-file reference.docx` so every Pandoc
built-in style ID remains 100% compatible with Pandoc's DOCX writer.

UCAS 2022 preset (`--preset ucas`, extracted from 校发学位字〔2022〕40号 Word/LaTeX templates):
  - A4 portrait (210 x 297 mm), margins: top/bottom 2.54 cm (1440 dxa), left/right 3.17 cm (1797 dxa)
  - Body (Normal / BodyText / FirstParagraph): Times New Roman + SimSun (宋体), 12 pt (小四),
    1.25x line spacing (line=300), justified (both), 2-char first-line indent (firstLineChars=200)
  - Title: SimHei (黑体) + TNR, 16 pt (三号), bold, centered, black
  - Heading 1: SimHei (黑体) + TNR, 14 pt (四号), bold, centered, before 24 pt / after 18 pt, keepNext
  - Heading 2: SimHei (黑体) + TNR, 12 pt (小四), left, before 24 pt / after 6 pt, keepNext
  - Heading 3/4: SimHei (黑体) + TNR, 12 pt (小四), left, before 12 pt / after 6 pt, keepNext
  - Caption / TableCaption: SimSun + TNR, 10.5 pt (五号), bold, centered, keepNext
  - Table: classic academic three-line table (top/bottom 1.5 pt black, header bottom 0.75 pt black,
    no vertical borders, 10.5 pt SimSun + TNR)
  - Footer: centered 9 pt (小五) Arabic PAGE number field; no cover page.

Usage:
  python3 scripts/build_reference_docx.py --preset ucas
  python3 scripts/build_reference_docx.py --preset compact
  python3 scripts/build_reference_docx.py --all
"""

from __future__ import annotations

import argparse
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_UCAS_OUT = REPO_ROOT / "templates/ucas_reference.docx"
DEFAULT_COMPACT_OUT = REPO_ROOT / "templates/academic_reference.docx"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
W = f"{{{W_NS}}}"
R = f"{{{R_NS}}}"

NS_MAP = {
    "w": W_NS,
    "r": R_NS,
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


def _set_indent(pPr: ET.Element, first_line_chars: int | None = None, first_line_dxa: int | None = None) -> None:
    ind = _ensure(pPr, f"{W}ind")
    if first_line_chars is not None:
        ind.set(f"{W}firstLineChars", str(first_line_chars))
    if first_line_dxa is not None:
        ind.set(f"{W}firstLine", str(first_line_dxa))


def _style_para(
    styles_by_id: dict[str, ET.Element],
    sid: str,
    *,
    latin: str,
    ea: str,
    pt: float,
    color: str,
    bold: bool = False,
    before: int | None = None,
    after: int | None = None,
    line: int | None = None,
    keep_next: bool = False,
    bottom_border: tuple[str, str] | None = None,
    align: str | None = None,
    first_line_chars: int | None = None,
    first_line_dxa: int | None = None,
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
    if before is not None or after is not None or line is not None:
        sp = _ensure(pPr, f"{W}spacing")
        if before is not None:
            sp.set(f"{W}before", str(before))
        if after is not None:
            sp.set(f"{W}after", str(after))
        if line is not None:
            sp.set(f"{W}line", str(line))
            sp.set(f"{W}lineRule", "auto")
    if keep_next:
        _ensure(pPr, f"{W}keepNext")
    if align is not None:
        _ensure(pPr, f"{W}jc").set(f"{W}val", align)
    if first_line_chars is not None or first_line_dxa is not None:
        _set_indent(pPr, first_line_chars, first_line_dxa)
    if bottom_border is not None:
        bcolor, bsz = bottom_border
        pBdr = _ensure(pPr, f"{W}pBdr")
        bot = _ensure(pBdr, f"{W}bottom")
        bot.set(f"{W}val", "single")
        bot.set(f"{W}sz", bsz)
        bot.set(f"{W}space", "4")
        bot.set(f"{W}color", bcolor)


def _patch_table_style(
    styles_by_id: dict[str, ET.Element],
    *,
    body_pt: float,
    header_fill: str | None,
    header_color: str,
    header_ea: str,
    inside_h: str | None,
) -> None:
    tbl_st = styles_by_id.get("Table")
    if tbl_st is None:
        return
    rPr = _ensure(tbl_st, f"{W}rPr")
    _set_fonts(rPr, "Times New Roman", "SimSun")
    _set_size(rPr, body_pt)
    _set_color(rPr, "000000" if header_fill is None else "1F2937")
    pPr = _ensure(tbl_st, f"{W}pPr")
    _set_indent(pPr, first_line_chars=0, first_line_dxa=0)
    sp = _ensure(pPr, f"{W}spacing")
    sp.set(f"{W}before", "0")
    sp.set(f"{W}after", "0")
    sp.set(f"{W}line", "240")
    sp.set(f"{W}lineRule", "auto")

    tblPr = _ensure(tbl_st, f"{W}tblPr")
    for old in list(tblPr.findall(f"{W}tblBorders")):
        tblPr.remove(old)
    bdr = ET.SubElement(tblPr, f"{W}tblBorders")
    border_specs = [
        ("top", "single", "12", "000000"),
        ("bottom", "single", "12", "000000"),
        ("left", "none", "0", "auto"),
        ("right", "none", "0", "auto"),
        ("insideV", "none", "0", "auto"),
    ]
    if inside_h:
        border_specs.append(("insideH", "single", "4", inside_h))
    else:
        border_specs.append(("insideH", "none", "0", "auto"))
    for side, val, sz, col in border_specs:
        el = ET.SubElement(bdr, f"{W}{side}")
        el.set(f"{W}val", val)
        if sz != "0":
            el.set(f"{W}sz", sz)
            el.set(f"{W}space", "0")
            el.set(f"{W}color", col)

    for old in list(tblPr.findall(f"{W}tblCellMar")):
        tblPr.remove(old)
    cm = ET.SubElement(tblPr, f"{W}tblCellMar")
    for side, wv in (("top", "60"), ("bottom", "60"), ("left", "95"), ("right", "95")):
        el = ET.SubElement(cm, f"{W}{side}")
        el.set(f"{W}w", wv)
        el.set(f"{W}type", "dxa")

    for old in list(tbl_st.findall(f"{W}tblStylePr")):
        if old.get(f"{W}type") == "firstRow":
            tbl_st.remove(old)
    fr = ET.SubElement(tbl_st, f"{W}tblStylePr")
    fr.set(f"{W}type", "firstRow")
    fr_rPr = ET.SubElement(fr, f"{W}rPr")
    _set_fonts(fr_rPr, "Times New Roman", header_ea)
    _set_bold(fr_rPr, True)
    _set_color(fr_rPr, header_color)
    fr_tcPr = ET.SubElement(fr, f"{W}tcPr")
    if header_fill:
        shd = ET.SubElement(fr_tcPr, f"{W}shd")
        shd.set(f"{W}val", "clear")
        shd.set(f"{W}color", "auto")
        shd.set(f"{W}fill", header_fill)
    tcBdr = ET.SubElement(fr_tcPr, f"{W}tcBorders")
    hb = ET.SubElement(tcBdr, f"{W}bottom")
    hb.set(f"{W}val", "single")
    hb.set(f"{W}sz", "6")
    hb.set(f"{W}space", "0")
    hb.set(f"{W}color", "000000")


def _patch_styles(xml_bytes: bytes, preset: str) -> bytes:
    root = ET.fromstring(xml_bytes)
    styles_by_id = {
        st.get(f"{W}styleId"): st
        for st in root.findall(f"{W}style")
        if st.get(f"{W}styleId")
    }
    dd = _ensure(root, f"{W}docDefaults")
    rPrDef = _ensure(_ensure(dd, f"{W}rPrDefault"), f"{W}rPr")
    pPrDef = _ensure(_ensure(dd, f"{W}pPrDefault"), f"{W}pPr")

    if preset == "ucas":
        # Official UCAS 2022 standard (校发学位字〔2022〕40号): 小四 12 pt 宋体 + TNR, 1.25x line
        _set_fonts(rPrDef, "Times New Roman", "SimSun")
        _set_size(rPrDef, 12.0)
        _set_color(rPrDef, "000000")
        sp_def = _ensure(pPrDef, f"{W}spacing")
        sp_def.set(f"{W}before", "0")
        sp_def.set(f"{W}after", "0")
        sp_def.set(f"{W}line", "300")
        sp_def.set(f"{W}lineRule", "auto")

        for body_id in ("Normal", "BodyText", "FirstParagraph"):
            _style_para(
                styles_by_id, body_id,
                latin="Times New Roman", ea="SimSun", pt=12.0, color="000000", bold=False,
                before=0, after=0, line=300, align="both",
                first_line_chars=200, first_line_dxa=480,
            )
        _style_para(
            styles_by_id, "Compact",
            latin="Times New Roman", ea="SimSun", pt=12.0, color="000000", bold=False,
            before=0, after=0, line=300, align="both",
            first_line_chars=0, first_line_dxa=0,
        )
        _style_para(
            styles_by_id, "Title",
            latin="Times New Roman", ea="SimHei", pt=16.0, color="000000", bold=True,
            before=120, after=160, line=240, keep_next=True, align="center",
            first_line_chars=0, first_line_dxa=0,
        )
        _style_para(
            styles_by_id, "Subtitle",
            latin="Times New Roman", ea="SimSun", pt=12.0, color="333333", bold=False,
            before=0, after=160, line=240, keep_next=True, align="center",
            first_line_chars=0, first_line_dxa=0,
        )
        _style_para(
            styles_by_id, "Author",
            latin="Times New Roman", ea="SimSun", pt=12.0, color="000000", bold=False,
            before=0, after=60, line=240, align="center", first_line_chars=0, first_line_dxa=0,
        )
        _style_para(
            styles_by_id, "Date",
            latin="Times New Roman", ea="SimSun", pt=10.5, color="333333", bold=False,
            before=0, after=160, line=240, align="center", first_line_chars=0, first_line_dxa=0,
        )
        # Heading 1: 黑体 四号 14 pt 加粗居中, 段前24pt 段后18pt
        _style_para(
            styles_by_id, "Heading1",
            latin="Times New Roman", ea="SimHei", pt=14.0, color="000000", bold=True,
            before=480, after=360, line=240, keep_next=True, align="center",
            first_line_chars=0, first_line_dxa=0,
        )
        # Heading 2: 黑体 小四 12 pt 左对齐, 段前24pt 段后6pt
        _style_para(
            styles_by_id, "Heading2",
            latin="Times New Roman", ea="SimHei", pt=12.0, color="000000", bold=False,
            before=480, after=120, line=240, keep_next=True, align="left",
            first_line_chars=0, first_line_dxa=0,
        )
        # Heading 3 / 4: 黑体 小四 12 pt 左对齐, 段前12pt 段后6pt
        for hid in ("Heading3", "Heading4"):
            _style_para(
                styles_by_id, hid,
                latin="Times New Roman", ea="SimHei", pt=12.0, color="000000", bold=False,
                before=240, after=120, line=240, keep_next=True, align="left",
                first_line_chars=0, first_line_dxa=0,
            )
        # Caption / TableCaption: 五号 10.5 pt 宋体加粗居中
        for cid in ("Caption", "TableCaption", "ImageCaption"):
            _style_para(
                styles_by_id, cid,
                latin="Times New Roman", ea="SimSun", pt=10.5, color="000000", bold=True,
                before=120, after=80, line=240, keep_next=True, align="center",
                first_line_chars=0, first_line_dxa=0,
            )
        _style_para(
            styles_by_id, "BlockText",
            latin="Times New Roman", ea="SimSun", pt=10.5, color="1F2937", bold=False,
            before=80, after=80, line=260, align="both", first_line_chars=0, first_line_dxa=0,
        )
        _style_para(
            styles_by_id, "SourceCode",
            latin="Consolas", ea="SimSun", pt=9.5, color="1F2937", bold=False,
            before=60, after=60, line=240, align="left", first_line_chars=0, first_line_dxa=0,
        )
        _style_para(
            styles_by_id, "Header",
            latin="Times New Roman", ea="SimSun", pt=9.0, color="000000", bold=False,
            before=0, after=0, line=240, align="center", first_line_chars=0, first_line_dxa=0,
        )
        _style_para(
            styles_by_id, "Footer",
            latin="Times New Roman", ea="SimSun", pt=9.0, color="000000", bold=False,
            before=0, after=0, line=240, align="center", first_line_chars=0, first_line_dxa=0,
        )
        _patch_table_style(
            styles_by_id,
            body_pt=10.5,
            header_fill=None,
            header_color="000000",
            header_ea="SimSun",
            inside_h=None,  # Pure classic UCAS three-line booktabs table (top, header-bottom, bottom)
        )
    else:
        # Compact modern technical-note preset
        _set_fonts(rPrDef, "Times New Roman", "SimSun")
        _set_size(rPrDef, 10.5)
        _set_color(rPrDef, "1F2937")
        sp_def = _ensure(pPrDef, f"{W}spacing")
        sp_def.set(f"{W}after", "100")
        sp_def.set(f"{W}line", "293")
        sp_def.set(f"{W}lineRule", "auto")

        for body_id in ("Normal", "BodyText", "FirstParagraph", "Compact"):
            _style_para(styles_by_id, body_id, latin="Times New Roman", ea="SimSun", pt=10.5, color="1F2937", bold=False)
        _style_para(styles_by_id, "Title", latin="Times New Roman", ea="Microsoft YaHei", pt=16.5, color="1B365D", bold=True, before=60, after=100, keep_next=True, align="center")
        _style_para(styles_by_id, "Subtitle", latin="Times New Roman", ea="Microsoft YaHei", pt=11.0, color="4B5563", bold=False, before=0, after=160, keep_next=True, align="center")
        _style_para(styles_by_id, "Author", latin="Times New Roman", ea="SimSun", pt=10.5, color="374151", bold=False, before=0, after=60, align="center")
        _style_para(styles_by_id, "Date", latin="Times New Roman", ea="SimSun", pt=9.5, color="6B7280", bold=False, before=0, after=140, align="center")
        _style_para(styles_by_id, "Heading1", latin="Times New Roman", ea="Microsoft YaHei", pt=13.0, color="1B365D", bold=True, before=260, after=100, keep_next=True, bottom_border=("1B365D", "8"))
        _style_para(styles_by_id, "Heading2", latin="Times New Roman", ea="Microsoft YaHei", pt=11.2, color="0038D8", bold=True, before=200, after=70, keep_next=True)
        _style_para(styles_by_id, "Heading3", latin="Times New Roman", ea="Microsoft YaHei", pt=10.5, color="1F2937", bold=True, before=150, after=50, keep_next=True)
        for cid in ("Caption", "TableCaption", "ImageCaption"):
            _style_para(styles_by_id, cid, latin="Times New Roman", ea="Microsoft YaHei", pt=9.5, color="1F2937", bold=False, before=100, after=80, keep_next=True)
        _style_para(styles_by_id, "BlockText", latin="Times New Roman", ea="SimSun", pt=9.8, color="374151", bold=False, before=80, after=80)
        _style_para(styles_by_id, "SourceCode", latin="Consolas", ea="SimSun", pt=9.2, color="1B365D", bold=False, before=60, after=60)
        _patch_table_style(
            styles_by_id,
            body_pt=9.3,
            header_fill="EBF1F8",
            header_color="1B365D",
            header_ea="Microsoft YaHei",
            inside_h="CBD5E1",
        )

    vc = styles_by_id.get("VerbatimChar")
    if vc is not None:
        rPr = _ensure(vc, f"{W}rPr")
        _set_fonts(rPr, "Consolas", "SimSun")
        _set_size(rPr, 10.0 if preset == "ucas" else 9.5)
        _set_color(rPr, "1F2937" if preset == "ucas" else "1B365D")

    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _patch_document_page_setup(xml_bytes: bytes, preset: str, footer_rid: str | None = None) -> bytes:
    root = ET.fromstring(xml_bytes)
    body = root.find(f"{W}body")
    if body is not None:
        sectPr = _ensure(body, f"{W}sectPr")
        pgSz = _ensure(sectPr, f"{W}pgSz")
        pgSz.set(f"{W}w", "11906")
        pgSz.set(f"{W}h", "16838")
        pgMar = _ensure(sectPr, f"{W}pgMar")
        if preset == "ucas":
            # Exact UCAS 2022 Word template margins: top/bottom 2.54 cm (1440), left/right 3.17 cm (1797)
            pgMar.set(f"{W}top", "1440")
            pgMar.set(f"{W}bottom", "1440")
            pgMar.set(f"{W}left", "1797")
            pgMar.set(f"{W}right", "1797")
            pgMar.set(f"{W}header", "851")
            pgMar.set(f"{W}footer", "851")
            pgMar.set(f"{W}gutter", "0")
        else:
            pgMar.set(f"{W}top", "1247")
            pgMar.set(f"{W}bottom", "1247")
            pgMar.set(f"{W}left", "1304")
            pgMar.set(f"{W}right", "1304")
            pgMar.set(f"{W}header", "708")
            pgMar.set(f"{W}footer", "708")
        if footer_rid:
            for old in list(sectPr.findall(f"{W}footerReference")):
                if old.get(f"{W}type") == "default":
                    sectPr.remove(old)
            fref = ET.Element(f"{W}footerReference")
            fref.set(f"{W}type", "default")
            fref.set(f"{R}id", footer_rid)
            sectPr.insert(0, fref)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def _build_page_number_footer_xml() -> bytes:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:ftr xmlns:w="{W_NS}">'
        "<w:p>"
        '<w:pPr><w:pStyle w:val="Footer"/><w:jc w:val="center"/></w:pPr>'
        "<w:r><w:rPr>"
        '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="SimSun" w:cs="Times New Roman"/>'
        '<w:sz w:val="18"/><w:szCs w:val="18"/>'
        '</w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
        '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
        '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
        "<w:r><w:rPr>"
        '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="SimSun" w:cs="Times New Roman"/>'
        '<w:sz w:val="18"/><w:szCs w:val="18"/>'
        "</w:rPr><w:t>1</w:t></w:r>"
        '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        "</w:p></w:ftr>"
    ).encode("utf-8")


def _add_footer_to_rels_and_ct(rels_bytes: bytes, ct_bytes: bytes) -> tuple[bytes, bytes, str]:
    rels_text = rels_bytes.decode("utf-8")
    rid = "rIdFooterPageNum"
    while f'Id="{rid}"' in rels_text:
        rid += "1"
    rel_tag = (
        f'<Relationship Id="{rid}" '
        f'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" '
        f'Target="footer_pagenum.xml"/>'
    )
    if "footer_pagenum.xml" not in rels_text:
        rels_text = rels_text.replace("</Relationships>", rel_tag + "</Relationships>", 1)

    ct_text = ct_bytes.decode("utf-8")
    ov_tag = (
        '<Override PartName="/word/footer_pagenum.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
    )
    if "/word/footer_pagenum.xml" not in ct_text:
        ct_text = ct_text.replace("</Types>", ov_tag + "</Types>", 1)

    return rels_text.encode("utf-8"), ct_text.encode("utf-8"), rid


def _patch_settings_math_font(xml_bytes: bytes, math_font: str) -> bytes:
    """Set Word document default OMML math font (<m:mathFont>) to STIX Two Math (or custom)."""
    text = xml_bytes.decode("utf-8")
    if "<m:mathFont" in text:
        import re
        text = re.sub(r'(<m:mathFont\s+m:val=")[^"]*(")', rf"\g<1>{math_font}\g<2>", text, count=1)
    elif "<m:mathPr>" in text:
        text = text.replace("<m:mathPr>", f'<m:mathPr><m:mathFont m:val="{math_font}"/>', 1)
    return text.encode("utf-8")


def build_reference_docx(out_path: Path, preset: str = "ucas", math_font: str = "STIX Two Math") -> None:
    raw = subprocess.check_output(["pandoc", "--print-default-data-file", "reference.docx"])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tf:
        tf.write(raw)
        tmp_in = Path(tf.name)
    try:
        with zipfile.ZipFile(tmp_in, "r") as zin:
            files = {
                item.filename: zin.read(item.filename)
                for item in zin.infolist()
                if not item.filename.endswith("/")
            }
        footer_rid = None
        if preset == "ucas" and "word/_rels/document.xml.rels" in files and "[Content_Types].xml" in files:
            new_rels, new_ct, footer_rid = _add_footer_to_rels_and_ct(
                files["word/_rels/document.xml.rels"], files["[Content_Types].xml"]
            )
            files["word/_rels/document.xml.rels"] = new_rels
            files["[Content_Types].xml"] = new_ct
            files["word/footer_pagenum.xml"] = _build_page_number_footer_xml()

        files["word/styles.xml"] = _patch_styles(files["word/styles.xml"], preset=preset)
        files["word/document.xml"] = _patch_document_page_setup(
            files["word/document.xml"], preset=preset, footer_rid=footer_rid
        )
        if "word/settings.xml" in files:
            files["word/settings.xml"] = _patch_settings_math_font(files["word/settings.xml"], math_font=math_font)

        with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for name, data in files.items():
                zout.writestr(name, data)
    finally:
        tmp_in.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build canonical academic reference.docx templates for Pandoc.")
    ap.add_argument("--preset", choices=("ucas", "compact"), default="ucas", help="Style preset (default: ucas).")
    ap.add_argument("--math-font", default="STIX Two Math", help="Default Word OMML math font (default: STIX Two Math).")
    ap.add_argument("--out", type=Path, default=None, help="Output .docx template path.")
    ap.add_argument("--all", action="store_true", help="Build both templates/ucas_reference.docx and templates/academic_reference.docx.")
    args = ap.parse_args(argv)
    if args.all:
        build_reference_docx(DEFAULT_UCAS_OUT, preset="ucas", math_font=args.math_font)
        print(f"Wrote {DEFAULT_UCAS_OUT} ({DEFAULT_UCAS_OUT.stat().st_size:,} bytes, math_font={args.math_font})")
        build_reference_docx(DEFAULT_COMPACT_OUT, preset="compact", math_font=args.math_font)
        print(f"Wrote {DEFAULT_COMPACT_OUT} ({DEFAULT_COMPACT_OUT.stat().st_size:,} bytes, math_font={args.math_font})")
        return 0
    out = args.out or (DEFAULT_UCAS_OUT if args.preset == "ucas" else DEFAULT_COMPACT_OUT)
    build_reference_docx(out, preset=args.preset, math_font=args.math_font)
    print(f"Wrote {out} ({out.stat().st_size:,} bytes, math_font={args.math_font})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
