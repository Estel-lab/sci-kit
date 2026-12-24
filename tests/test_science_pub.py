#!/usr/bin/env python3
"""Offline regression test suite for science-pub manifests, scripts, and auditors."""

from __future__ import annotations

import base64
import importlib.machinery
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Tiny valid 1x1 PNG bytes for offline gallery tests
TINY_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


def _load_module(name: str, path: Path):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    loader.exec_module(mod)
    return mod


class TestRepoGuardrails(unittest.TestCase):
    def test_doctor_repo_only_passes(self) -> None:
        res = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts/doctor.py"), "--repo-only"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, f"doctor --repo-only failed:\n{res.stdout}\n{res.stderr}")
        self.assertIn("FAIL=0", res.stdout)

    def test_manifests_match_owned_skills(self) -> None:
        ag = json.loads((REPO_ROOT / "plugin.json").read_text(encoding="utf-8"))
        cc = json.loads((REPO_ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(ag["skills"], cc["skills"])
        for rel in ag["skills"]:
            self.assertTrue((REPO_ROOT / rel / "SKILL.md").is_file(), f"Missing SKILL.md for {rel}")

    def test_plugin_subcommands_are_manual_only_and_named(self) -> None:
        expected_cmds = ("paper", "figure", "ole", "talk", "doc", "prior-art", "lint", "rebuttal", "review", "doctor")
        ag = json.loads((REPO_ROOT / "plugin.json").read_text(encoding="utf-8"))
        for cmd in expected_cmds:
            rel = f"./skills/{cmd}"
            self.assertIn(rel, ag["skills"], f"{rel} missing from plugin.json")
            text = (REPO_ROOT / "skills" / cmd / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), f"{cmd}/SKILL.md missing YAML frontmatter")
            fm = text.split("\n---\n", 1)[0]
            self.assertIn(f"name: {cmd}", fm)
            self.assertIn("disable-model-invocation: true", fm)


class TestOaPriorArtOffline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_module("oa_prior_art_mod", REPO_ROOT / "bin/oa-prior-art")

    def test_parse_and_format_bibtex_roundtrip(self) -> None:
        sample = """
        @article{mcintyre1966,
          author = {McIntyre, R. J.},
          title = {Multiplication Noise in Uniform Avalanche Diodes},
          journal = {IEEE Transactions on Electron Devices},
          year = {1966},
          volume = {13},
          pages = {164--168},
          doi = {10.1109/t-ed.1966.15651}
        }
        """
        entries = self.mod.parse_bibtex(sample)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["_key"], "mcintyre1966")
        self.assertEqual(self.mod.normalize_doi(entries[0]["doi"]), "10.1109/t-ed.1966.15651")

        rec = self.mod.make_record(
            source="crossref",
            title="Multiplication Noise in Uniform Avalanche Diodes",
            authors=["R. J. McIntyre"],
            year=1966,
            venue="IEEE Transactions on Electron Devices",
            doi="10.1109/t-ed.1966.15651",
            volume="13",
            pages="164-168",
        )
        bib = self.mod.format_bibtex(rec)
        self.assertIn("@article{", bib)
        self.assertIn("10.1109/t-ed.1966.15651", bib)
        self.assertIn("1966", bib)

    def test_retraction_and_preprint_upgrade_detection_offline(self) -> None:
        from unittest import mock

        # Crossref retraction signal + OpenAlex is_retracted signal
        cr_ret = self.mod._crossref_item_to_record({
            "DOI": "10.1000/fake-retracted",
            "title": ["Room-Temperature Superconductivity in Foo"],
            "author": [{"given": "A.", "family": "Smith"}],
            "issued": {"date-parts": [[2023]]},
            "container-title": ["Nature"],
            "update-to": [{"type": "retraction", "DOI": "10.1000/ret-notice"}],
        })
        self.assertTrue(cr_ret["is_retracted"])
        self.assertIn("retraction", cr_ret["retraction_reason"].lower())

        oa_ret = self.mod._openalex_work_to_record({
            "title": "Room-Temperature Superconductivity in Foo",
            "publication_year": 2023,
            "doi": "https://doi.org/10.1000/fake-retracted",
            "is_retracted": True,
            "authorships": [{"author": {"display_name": "A. Smith"}}],
        })
        self.assertTrue(oa_ret["is_retracted"])

        # verify_bib_entry marks retracted DOI as RETRACTED
        with mock.patch.object(self.mod, "crossref_doi", return_value=cr_ret), \
             mock.patch.object(self.mod, "openalex_doi", return_value=oa_ret):
            rep = self.mod.verify_bib_entry(
                {"_key": "smith2023", "title": "Room-Temperature Superconductivity in Foo", "author": "Smith, A.", "year": "2023", "doi": "10.1000/fake-retracted"},
                ads_token=None,
            )
            self.assertEqual(rep["status"], "RETRACTED")
            self.assertTrue(rep["is_retracted"])

        # verify_bib_entry flags arXiv preprint that now has a published journal DOI
        arx_rec = self.mod.make_record(
            source="arxiv",
            title="Excess Noise in HgCdTe Avalanche Photodiodes",
            year=2024,
            authors=["J. Doe"],
            venue="arXiv:cond-mat.mtrl-sci",
            arxiv_id="2401.12345",
        )
        pub_rec = self.mod.make_record(
            source="crossref",
            title="Excess Noise in HgCdTe Avalanche Photodiodes",
            year=2025,
            authors=["J. Doe"],
            venue="Applied Physics Letters",
            doi="10.1063/5.0123456",
        )
        with mock.patch.object(self.mod, "arxiv_lookup", return_value=[arx_rec]), \
             mock.patch.object(self.mod, "_find_published_version", return_value=pub_rec):
            rep_arx = self.mod.verify_bib_entry(
                {"_key": "doe2024", "title": "Excess Noise in HgCdTe Avalanche Photodiodes", "author": "Doe, J.", "year": "2024", "eprint": "2401.12345"},
                ads_token=None,
            )
            self.assertEqual(rep_arx["status"], "WARN")
            self.assertEqual(rep_arx["published_doi"], "10.1063/5.0123456")
            self.assertTrue(any("preprint published" in n for n in rep_arx["notes"]))


class TestPhysicsProseAuditor(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_module(
            "audit_physics_prose_mod",
            REPO_ROOT / "skills/physics-paper-craft/scripts/audit_physics_prose.py",
        )

    def test_flags_recital_coinages_and_skips_caption_decimals(self) -> None:
        sample = (
            "Fig. 2a shows the gain versus bias for all four devices.\n\n"
            "This is a game-changer with 受限轻尾 behavior. "
            "It is worth noting that the model has 1.23, 2.34, 3.45, 4.56, 5.67, 6.78, and 7.89 values.\n\n"
            "**Fig. 2.** Gain curves at 1.11, 2.22, 3.33, 4.44, 5.55, 6.66, 7.77 V.\n"
        )
        rep = self.mod.audit_prose(sample)
        rules = {f["rule"] for f in rep["findings"]}
        self.assertIn("CURVE-RECITAL-OPENER", rules)
        self.assertIn("BANNED-COINAGE-OR-JARGON", rules)
        self.assertIn("OVER-DEFENSIVE-CLICHE", rules)
        self.assertIn("NUMERIC-DENSITY-HIGH", rules)
        # Ensure only the body paragraph (not the **Fig. 2.** caption) triggered NUMERIC-DENSITY-HIGH
        dec_findings = [f for f in rep["findings"] if f["rule"] == "NUMERIC-DENSITY-HIGH"]
        self.assertEqual(len(dec_findings), 1)

    def test_uncited_empirical_assertion_opt_in_check(self) -> None:
        sample = (
            "Earlier reports demonstrated a 40% reduction in dark current at 77 K.\n\n"
            "Previous studies confirmed excess noise suppression \\cite{mcintyre1966}. "
            "Most devices showed similar scaling across bias.\n\n"
            "Excess noise factor is defined as the normalized second moment of gain. "
            "Our model demonstrates a 35% drop in kurtosis at 10 V.\n"
        )
        rep_off = self.mod.audit_prose(sample, check_uncited=False)
        self.assertNotIn("UNCITED-EMPIRICAL-ASSERTION", {f["rule"] for f in rep_off["findings"]})

        rep_on = self.mod.audit_prose(sample, check_uncited=True)
        uncited = [f for f in rep_on["findings"] if f["rule"] == "UNCITED-EMPIRICAL-ASSERTION"]
        # Only paragraph 1 should trigger; para 2 has adjacent citation, para 3 is definitional + self-report
        self.assertEqual(len(uncited), 1)
        self.assertEqual(uncited[0]["line"], 1)


class TestStyleGalleryFromDir(unittest.TestCase):
    def test_from_dir_auto_attaches_default_palettes(self) -> None:
        script = REPO_ROOT / "skills/paper-figure-style/scripts/build_style_gallery.py"
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "origin_arch_a").mkdir()
            (d / "lab_classic_quartet").mkdir()
            (d / "origin_arch_a" / "fig1.png").write_bytes(TINY_PNG)
            (d / "lab_classic_quartet" / "fig1.png").write_bytes(TINY_PNG)
            out_html = d / "gallery.html"
            res = subprocess.run(
                [sys.executable, str(script), "--from-dir", str(d), "--stage", "palette", "--out", str(out_html)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            html = out_html.read_text(encoding="utf-8")
            self.assertIn("#1B83FE", html)
            self.assertIn("#386CB0", html)
            self.assertIn("grayscale", html.lower())


class TestFigureLayoutAuditor(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        try:
            import matplotlib  # noqa: F401
            cls.has_mpl = True
        except Exception:
            cls.has_mpl = False
        cls.mod = _load_module(
            "audit_figure_layout_mod",
            REPO_ROOT / "skills/paper-figure-style/scripts/audit_figure_layout.py",
        )

    def test_clean_plot_ignores_offrange_ghost_ticks_and_dirty_plot_fails(self) -> None:
        if not self.has_mpl:
            self.skipTest("matplotlib not installed")
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        # Clean plot with exact limits where Matplotlib often creates off-range ghost ticks
        fig, ax = plt.subplots(figsize=(3.4, 2.5), constrained_layout=True)
        ax.plot([0.0, 1.0, 2.0], [0.0, 2.0, 4.0], label="Model")
        ax.set_xlim(0.0, 2.0)
        ax.set_ylim(0.0, 4.0)
        ax.set_xlabel("Bias (V)", fontsize=8)
        ax.set_ylabel("Gain", fontsize=8)
        ax.tick_params(labelsize=7.5)
        ax.legend(fontsize=7.5, frameon=False)
        clean_rep = self.mod.audit_figure(fig, min_font_pt=7.0)
        plt.close(fig)
        self.assertEqual(clean_rep["counts"]["FAIL"], 0, f"Unexpected clean failures: {clean_rep['findings']}")

        # Dirty plot: tiny font + non-zero bar baseline
        fig2, ax2 = plt.subplots(figsize=(3.4, 2.5))
        ax2.bar(["A", "B"], [10.0, 12.0])
        ax2.set_ylim(8.0, 14.0)
        ax2.set_xlabel("Condition", fontsize=4.5)
        dirty_rep = self.mod.audit_figure(fig2, min_font_pt=7.0)
        plt.close(fig2)
        dirty_rules = {f["rule"] for f in dirty_rep["findings"]}
        self.assertGreater(dirty_rep["counts"]["FAIL"], 0)
        self.assertTrue(any("FONT" in r for r in dirty_rules), f"Expected font finding in {dirty_rules}")
        self.assertIn("BAR-ZERO-ORIGIN", dirty_rules)


class TestPptxDeckAuditor(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        try:
            import pptx  # noqa: F401
            cls.has_pptx = True
        except Exception:
            cls.has_pptx = False
        cls.mod = _load_module(
            "audit_pptx_deck_mod",
            REPO_ROOT / "skills/research-talk-ppt/scripts/audit_pptx_deck.py",
        )

    def test_detects_bare_title_ascii_math_and_hides_backup(self) -> None:
        if not self.has_pptx:
            self.skipTest("python-pptx not installed")
        from pptx import Presentation
        from pptx.util import Inches

        with tempfile.TemporaryDirectory() as td:
            deck = Path(td) / "sample.pptx"
            prs = Presentation()
            cover = prs.slides.add_slide(prs.slide_layouts[5])
            cover.shapes.title.text = "Cover: Avalanche Noise Study"

            s2 = prs.slides.add_slide(prs.slide_layouts[5])
            s2.shapes.title.text = "Results"
            tb = s2.shapes.add_textbox(Inches(1), Inches(2), Inches(6), Inches(1))
            tb.text_frame.text = "Excess noise follows gamma_2 = 10^16 under TBD bias."

            s3 = prs.slides.add_slide(prs.slide_layouts[5])
            s3.shapes.title.text = "Backup: Sensitivity table confirms robustness"
            prs.save(str(deck))

            rep = self.mod.audit_deck(deck)
            rules = {f["rule"] for f in rep["findings"]}
            self.assertIn("GHOST-DECK-TOPIC-ONLY", rules)
            self.assertIn("ASCII-MATH-LEAK", rules)
            self.assertIn("UNRESOLVED-PLACEHOLDER", rules)
            self.assertIn("SPEAKER-NOTES-EMPTY", rules)

            hidden = self.mod.hide_backup_slides(deck, from_slide=3, out_path=deck)
            self.assertEqual(hidden, 1)
            prs2 = Presentation(str(deck))
            self.assertEqual(prs2.slides[2]._element.get("show"), "0")


class TestOmmlHelperAndDocxAuditor(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.omml = _load_module(
            "omml_helper_mod",
            REPO_ROOT / "skills/physics-paper-craft/scripts/omml_helper.py",
        )
        cls.auditor = _load_module(
            "audit_docx_omml_mod",
            REPO_ROOT / "skills/physics-paper-craft/scripts/audit_docx_omml.py",
        )

    def test_sanitize_preserves_cases_rowbreak_and_rewrites_nested_paren_pow(self) -> None:
        expr = r"\begin{cases} a, & \mathrm{M2a}, \\ \sum_j b_j, & \mathrm{M2b}. \end{cases}"
        san = self.omml.sanitize_latex_for_mathml(expr)
        self.assertIn(r"\\ \sum_j", san)
        self.assertNotIn(r"\\text{ }", san)

        inv = self.omml.sanitize_latex_for_mathml(r"(I - Q(m\alpha))^{-1}")
        self.assertIn(r"\left[I - Q(m\alpha)\right]^{-1}", inv)

        with self.assertRaises(ValueError):
            self.omml.sanitize_latex_for_mathml(r"\underbrace{x + y}_{\text{Term I}}")
        with self.assertRaises(ValueError):
            self.omml.sanitize_latex_for_mathml("a + \x07lpha")

        findings = self.omml.check_latex_source(r"\underbrace{x}_a + (I - Q(m\alpha))^{-1}")
        rules = {f["rule"] for f in findings}
        self.assertIn("OMML-UNSAFE-UNDERBRACE", rules)
        self.assertIn("OMML-NESTED-PAREN-POWER", rules)

    def test_audit_docx_passes_clean_and_catches_all_defects(self) -> None:
        import zipfile

        clean_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
            ' xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">'
            "<w:body>"
            "<w:p><w:r><w:t>Clean derivation.</w:t></w:r>"
            "<m:oMath><m:d><m:e><m:r><m:t>I - Q</m:t></m:r></m:e></m:d></m:oMath></w:p>"
            "<w:tbl><w:tblPr><w:tblW w:w='9000' w:type='dxa'/></w:tblPr>"
            "<w:tblGrid><w:gridCol w:w='9000'/></w:tblGrid>"
            "<w:tr><w:tc><w:tcPr><w:shd w:val='clear' w:fill='F4F7FB'/></w:tcPr>"
            "<w:p><w:r><w:t>OK</w:t></w:r></w:p></w:tc></w:tr></w:tbl>"
            "</w:body></w:document>"
        )
        dirty_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
            ' xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">'
            "<w:body>"
            "<w:p><w:r><w:t>Leaked $x + y$ raw math</w:t></w:r>"
            "<m:oMath>"
            "<m:d><m:e/></m:d>"
            "<m:groupChr><m:e><m:r><m:t>a</m:t></m:r></m:e></m:groupChr>"
            "<m:r><m:t>text</m:t></m:r>"
            "</m:oMath></w:p>"
            "<w:tbl><w:tr><w:tc><w:tcPr><w:shd w:val='solid' w:fill='000000'/></w:tcPr>"
            "<w:p><w:r><w:t>Bad</w:t></w:r></w:p></w:tc></w:tr></w:tbl>"
            "</w:body></w:document>"
        )
        with tempfile.TemporaryDirectory() as td:
            clean_p = Path(td) / "clean.docx"
            with zipfile.ZipFile(clean_p, "w") as zf:
                zf.writestr("word/document.xml", clean_xml)
            rep_clean = self.auditor.audit_docx(clean_p)
            self.assertEqual(rep_clean["counts"]["FAIL"], 0, rep_clean["findings"])
            self.assertEqual(rep_clean["counts"]["WARN"], 0, rep_clean["findings"])

            dirty_p = Path(td) / "dirty.docx"
            with zipfile.ZipFile(dirty_p, "w") as zf:
                zf.writestr("word/", "")  # triggers ZIP-DIR-ENTRY
                zf.writestr("word/document.xml", dirty_xml)
            rep_dirty = self.auditor.audit_docx(dirty_p)
            rules = {f["rule"] for f in rep_dirty["findings"]}
            self.assertIn("ZIP-DIR-ENTRY", rules)
            self.assertIn("OMML-EMPTY-DELIMITER", rules)
            self.assertIn("OMML-COLLAPSED-GROUPCHR", rules)
            self.assertIn("OMML-LEAKED-TEXT-TOKEN", rules)
            self.assertIn("PROSE-RAW-LATEX-LEAK", rules)
            self.assertIn("TABLE-SOLID-SHADING", rules)


class TestPanDocxPipeline(unittest.TestCase):
    def test_md_and_tex_produce_clean_omml_docx(self) -> None:
        import shutil

        if shutil.which("pandoc") is None:
            self.skipTest("pandoc not installed")
        pan_docx = REPO_ROOT / "bin/pan-docx"
        auditor = _load_module(
            "audit_docx_omml_mod2",
            REPO_ROOT / "skills/physics-paper-craft/scripts/audit_docx_omml.py",
        )
        md_sample = (
            "# 推导测试\n\n"
            "给定行内逆矩阵 $(I - Q(m\\alpha))^{-1}$ 与分支方程：\n\n"
            "$$h_m(s) = \\begin{cases} \\sum_j a_j, & \\mathrm{M2a}, \\\\ \\sum_j b_j, & \\mathrm{M2b}. \\end{cases}$$\n\n"
            "| 项 | 误差 |\n|---|---|\n| Check 1 | `0` |\n"
        )
        tex_sample = (
            r"\documentclass{article}" "\n"
            r"\usepackage{amsmath}" "\n"
            r"\begin{document}" "\n"
            r"\section{Rank-1 Recoil}" "\n"
            r"Left-multiplying by $(I - Q(m\alpha))^{-1}$ yields:" "\n"
            r"\begin{equation}" "\n"
            r"\Delta\rho_{2\alpha} = \frac{4 C_{2\alpha}}{\rho_{\mathrm{M2}}(2\alpha)}, \quad "
            r"\bar{c}_m = \begin{cases} \sum_j a_j, & \mathrm{M2a}, \\ \sum_j b_j, & \mathrm{M2b}. \end{cases}" "\n"
            r"\end{equation}" "\n"
            r"\end{document}" "\n"
        )
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            md_in = d / "note.md"
            md_out = d / "note.docx"
            md_in.write_text(md_sample, encoding="utf-8")
            for preset in ("ucas", "compact"):
                md_out = d / f"note_{preset}.docx"
                r_md = subprocess.run(
                    ["bash", str(pan_docx), str(md_in), str(md_out), "--preset", preset],
                    capture_output=True, text=True,
                )
                self.assertEqual(r_md.returncode, 0, f"pan-docx .md ({preset}) failed:\n{r_md.stdout}\n{r_md.stderr}")
                rep_md = auditor.audit_docx(md_out)
                self.assertEqual(rep_md["counts"]["FAIL"], 0, rep_md["findings"])
                self.assertGreaterEqual(rep_md["stats"]["omml_equations"], 2)
                import zipfile as _zf
                with _zf.ZipFile(md_out) as zf:
                    self.assertIn('m:val="STIX Two Math"', zf.read("word/settings.xml").decode("utf-8"))

            tex_in = d / "paper.tex"
            tex_out = d / "paper.docx"
            tex_in.write_text(tex_sample, encoding="utf-8")
            r_tex = subprocess.run(["bash", str(pan_docx), str(tex_in), str(tex_out)], capture_output=True, text=True)
            self.assertEqual(r_tex.returncode, 0, f"pan-docx .tex failed:\n{r_tex.stdout}\n{r_tex.stderr}")
            rep_tex = auditor.audit_docx(tex_out)
            self.assertEqual(rep_tex["counts"]["FAIL"], 0, rep_tex["findings"])
            self.assertGreaterEqual(rep_tex["stats"]["omml_equations"], 2)

    def test_typst_templates_compile(self) -> None:
        import shutil

        typst_bin = shutil.which("typst") or str(Path.home() / ".local/bin/typst")
        if not Path(typst_bin).is_file():
            self.skipTest("typst not installed")
        with tempfile.TemporaryDirectory() as td:
            for rel in ("templates/modern_report.typ", "templates/ucas_note.typ", "templates/touying_talk.typ"):
                tmpl = REPO_ROOT / rel
                out_pdf = Path(td) / (tmpl.stem + ".pdf")
                res = subprocess.run([typst_bin, "compile", str(tmpl), str(out_pdf)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, f"typst compile {rel} failed:\n{res.stdout}\n{res.stderr}")
                warns = [ln for ln in res.stderr.splitlines() if ln.lstrip().lower().startswith("warning:")]
                self.assertEqual(warns, [], f"typst compile {rel} emitted warnings:\n{res.stderr}")
                self.assertTrue(out_pdf.is_file() and out_pdf.stat().st_size > 2000)


class TestAuditSubmissionAndRebuttal(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sub_mod = _load_module("audit_submission_mod", REPO_ROOT / "bin/audit-submission")
        cls.reb_mod = _load_module(
            "audit_rebuttal_mod",
            REPO_ROOT / "skills/physics-paper-craft/scripts/audit_rebuttal.py",
        )

    def _make_png_with_dpi(self, path: Path, dpi: int) -> None:
        import struct
        import zlib

        def chunk(ctype: bytes, data: bytes) -> bytes:
            crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
            return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

        ppm = int(round(dpi / 0.0254))
        ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0)
        phys = struct.pack(">IIB", ppm, ppm, 1)
        raw = b"\x00" + b"\xff\x00\x00" * 2 + b"\x00" + b"\x00\xff\x00" * 2
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"pHYs", phys) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
        path.write_bytes(png)

    def test_audit_submission_catches_defects_and_passes_clean_package(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            bib = d / "refs.bib"
            bib.write_text(
                "@article{used2024, title={Used}, author={A. B}, year={2024}}\n"
                "@article{unused2020, title={Unused}, author={C. D}, year={2020}}\n",
                encoding="utf-8",
            )
            self._make_png_with_dpi(d / "fig_low.png", dpi=72)
            self._make_png_with_dpi(d / "fig_hi.png", dpi=300)

            dirty_tex = d / "dirty.tex"
            dirty_tex.write_text(
                "\\documentclass{article}\n\\begin{document}\n"
                "We cite \\cite{used2024,missing2099} and test XYZQ and XYZQ twice.\n"
                "See Eq.~\\eqref{eq:missing} and TBD value.\n"
                "\\label{eq:dup}\\label{eq:dup}\n"
                "\\includegraphics{fig_low.png}\n"
                "\\includegraphics{fig_absent.png}\n"
                "\\bibliography{refs}\n\\end{document}\n",
                encoding="utf-8",
            )
            rep_dirty = self.sub_mod.audit_submission(dirty_tex)
            rules = {f["rule"] for f in rep_dirty["findings"]}
            self.assertEqual(rep_dirty["verdict"], "FAIL")
            self.assertIn("CITE-MISSING-IN-BIB", rules)
            self.assertIn("BIB-UNUSED-ENTRY", rules)
            self.assertIn("LABEL-DUPLICATE", rules)
            self.assertIn("REF-MISSING-LABEL", rules)
            self.assertIn("FIG-MISSING", rules)
            self.assertIn("FIG-LOW-DPI", rules)
            self.assertIn("ACRONYM-UNDEFINED", rules)
            self.assertIn("PLACEHOLDER-LEAK", rules)

            clean_bib = d / "clean.bib"
            clean_bib.write_text("@article{used2024, title={Used}, author={A. B}, year={2024}}\n", encoding="utf-8")
            clean_tex = d / "clean.tex"
            clean_tex.write_text(
                "\\documentclass{article}\n\\begin{document}\n"
                "We evaluate an avalanche photodiode (APD) in \\cite{used2024}; the APD gain obeys Eq.~\\eqref{eq:gain}.\n"
                "\\begin{equation}\\label{eq:gain} M = 10 \\end{equation}\n"
                "\\includegraphics{fig_hi.png}\n"
                "\\bibliography{clean}\n\\end{document}\n",
                encoding="utf-8",
            )
            rep_clean = self.sub_mod.audit_submission(clean_tex)
            self.assertEqual(rep_clean["verdict"], "PASS", rep_clean["findings"])

    def test_rebuttal_init_csv_and_audit(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            reviews = d / "reviews.md"
            reviews.write_text(
                "## Reviewer 1\n"
                "1. Clarify the dead-space boundary condition in Section 2.\n"
                "2. Add error bars to Fig. 1.\n"
                "## Reviewer 2\n"
                "Minor 1: Fix typo in Eq. (3).\n",
                encoding="utf-8",
            )
            tracker = d / "rr_tracker.csv"
            rows = self.reb_mod.parse_review_comments_to_rows(reviews.read_text(encoding="utf-8"))
            self.assertEqual([r["id"] for r in rows], ["R1-C1", "R1-C2", "R2-C1"])
            self.assertEqual(rows[2]["severity"], "minor")
            self.reb_mod.write_tracker_csv(rows, tracker)

            ms = d / "revised.tex"
            ms.write_text("\\section{Model}\\label{sec:model}\n\\begin{figure}\\label{fig:gain}\\end{figure}\n", encoding="utf-8")
            bad_resp = d / "bad_response.md"
            bad_resp.write_text(
                "### R1-C1\nThe reviewer misunderstood this point; obviously see \\label{sec:missing} and TBD.\n",
                encoding="utf-8",
            )
            rep_bad = self.reb_mod.audit_rebuttal(tracker, bad_resp, ms)
            bad_rules = {f["rule"] for f in rep_bad["findings"]}
            self.assertIn("REBUTTAL-OPEN-ITEM", bad_rules)
            self.assertIn("REBUTTAL-UNADDRESSED-ID", bad_rules)
            self.assertIn("REBUTTAL-PLACEHOLDER", bad_rules)
            self.assertIn("REBUTTAL-DEFENSIVE-TONE", bad_rules)
            self.assertIn("REBUTTAL-MISSING-LOCATOR", bad_rules)

            # Now mark all done and write a clean rebuttal
            for r in rows:
                r["status"] = "done"
                r["manuscript_locator"] = "\\label{sec:model}"
            self.reb_mod.write_tracker_csv(rows, tracker)
            good_resp = d / "good_response.md"
            good_resp.write_text(
                "### R1-C1\nThank you. Clarified in \\ref{sec:model}.\n"
                "### R1-C2\nAdded error bars in Fig. 1 (\\ref{fig:gain}).\n"
                "### R2-C1\nCorrected the typo in Section 1.\n",
                encoding="utf-8",
            )
            rep_good = self.reb_mod.audit_rebuttal(tracker, good_resp, ms)
            self.assertEqual(rep_good["verdict"], "PASS", rep_good["findings"])


class TestLintTalkTyp(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_module("lint_talk_typ_mod", REPO_ROOT / "bin/lint-talk-typ")

    def test_catches_markdown_bold_math_linebreak_ascii_sub_missing_image_and_forbid(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "ok.png").write_bytes(TINY_PNG)
            dirty = (
                "Some **markdown bold** and bare F_M2a outside math.\n"
                "Broken math $W = 1.4\\ \\mu$ and Policy A3 leak.\n"
                '#image("missing.png")\n'
            )
            rep = self.mod.lint_typst_text(
                dirty,
                source_path=d / "talk.typ",
                root_dir=d,
                forbid_terms=self.mod.PRESETS["prl-physics"],
            )
            rules = {f["rule"] for f in rep["findings"]}
            self.assertEqual(rep["verdict"], "FAIL")
            self.assertIn("TYP-MARKDOWN-BOLD", rules)
            self.assertIn("TYP-MATH-BACKSLASH-SPACE", rules)
            self.assertIn("TYP-ASCII-SUBSCRIPT", rules)
            self.assertIn("TYP-MISSING-IMAGE", rules)
            self.assertIn("TYP-FORBIDDEN-TERM", rules)

            clean = (
                "Some *Typst bold* and clean $F_(\"M2a\") approx 1.13 thin \"sl\"$.\n"
                '#image("ok.png")\n'
            )
            rep_ok = self.mod.lint_typst_text(
                clean,
                source_path=d / "talk.typ",
                root_dir=d,
                forbid_terms=self.mod.PRESETS["prl-physics"],
                tone_rules=self.mod.load_tone_rules(),
            )
            self.assertEqual(rep_ok["verdict"], "PASS", rep_ok["findings"])
            self.assertEqual(rep_ok["counts"]["WARN"], 0, rep_ok["findings"])

    def test_shared_academic_tone_rules_and_compile_gate(self) -> None:
        tone_rules = self.mod.load_tone_rules()
        self.assertGreaterEqual(len(tone_rules), 8)

        # 1. Regex families catch Chinese slang, Chinese cliches, English hype (FAIL), and 'novel' (WARN)
        slang_typ = (
            "== 突破行业天花板：彻底解决低噪声器件痛点\n"
            "这套方案性价比极高，堪比强平替，开辟了新途径。\n"
            "This groundbreaking method works for the first time with a novel model.\n"
        )
        rep_typ = self.mod.lint_typst_text(slang_typ, tone_rules=tone_rules)
        self.assertEqual(rep_typ["verdict"], "FAIL")
        self.assertGreaterEqual(rep_typ["counts"]["FAIL"], 7)
        self.assertGreaterEqual(rep_typ["counts"]["WARN"], 1)  # 'novel' watch

        # Ensure 'novel' alone triggers WARN (not FAIL) so cited titles don't hard-crash non-strict mode
        rep_novel = self.mod.lint_typst_text("A novel approach in Ref. [1].\n", tone_rules=tone_rules)
        self.assertEqual(rep_novel["counts"]["FAIL"], 0)
        self.assertEqual(rep_novel["counts"]["WARN"], 1)

        prose_mod = _load_module(
            "audit_physics_prose_tone_mod",
            REPO_ROOT / "skills/physics-paper-craft/scripts/audit_physics_prose.py",
        )
        rep_prose = prose_mod.audit_prose("现有模型严重滞后，本文一锤定音并彻底消除噪声，is unprecedented.\n")
        self.assertEqual(rep_prose["verdict"], "FAIL")
        self.assertIn("NON-ACADEMIC-TONE", {f["rule"] for f in rep_prose["findings"]})

        # 2. sync_tone_to_vale.py renders valid Vale existence YAML covering all ZH families
        sync_mod = _load_module("sync_tone_to_vale_mod", REPO_ROOT / "scripts/sync_tone_to_vale.py")
        vale_yml = sync_mod.render_vale_zh_yaml()
        self.assertIn("nonword: true", vale_yml)
        self.assertIn("天花板", vale_yml)
        self.assertIn("受限轻尾", vale_yml)
        self.assertIn("严重滞后", vale_yml)

        reb_mod = _load_module(
            "audit_rebuttal_tone_mod",
            REPO_ROOT / "skills/physics-paper-craft/scripts/audit_rebuttal.py",
        )
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            tracker = d / "t.csv"
            reb_mod.write_tracker_csv(
                [{"id": "R1-C1", "reviewer": "R1", "severity": "major", "summary": "s", "decision": "clarify", "manuscript_locator": "Sec. 1", "status": "done", "evidence_note": ""}],
                tracker,
            )
            resp = d / "resp.md"
            resp.write_text("### R1-C1\n我们这套方案性价比极高，一锤定音。\n", encoding="utf-8")
            rep_reb = reb_mod.audit_rebuttal(tracker, resp)
            self.assertIn("REBUTTAL-NON-ACADEMIC-TONE", {f["rule"] for f in rep_reb["findings"]})

            # 3. --compile hard gate MUST block PDF output when lint fails (tone or multi-table)
            bad_typ = d / "bad.typ"
            bad_pdf = d / "bad.pdf"
            bad_typ.write_text("= 01 摘要\n== 本方案实现硬创新\n", encoding="utf-8")
            rc = self.mod.main([str(bad_typ), "--strict", "--compile", str(bad_pdf)])
            self.assertEqual(rc, 1)
            self.assertFalse(bad_pdf.exists(), "--compile must not create PDF when lint fails")

    def test_catches_latex_in_typst_math_and_font_compile_warning(self) -> None:
        import shutil

        dirty = (
            "Bad math $\\gamma_2 = \\dfrac{\\mathbb{E}[(G-M)^4]}{\\sigma^4} - 3$ and $\\alpha \\approx 0$.\n"
            'Clean math $gamma_2 = (bb(E)[(G-M)^4])/(sigma^4) - 3$ and string $"\\gamma"$ is ignored.\n'
        )
        rep = self.mod.lint_typst_text(dirty, tone_rules=[])
        latex_hits = [f for f in rep["findings"] if f["rule"] == "TYP-LATEX-IN-MATH"]
        self.assertEqual(rep["verdict"], "FAIL")
        self.assertEqual(len(latex_hits), 2, rep["findings"])

        typst_bin = shutil.which("typst") or str(Path.home() / ".local/bin/typst")
        if Path(typst_bin).is_file():
            with tempfile.TemporaryDirectory() as td:
                d = Path(td)
                font_typ = d / "missing_font.typ"
                font_pdf = d / "missing_font.pdf"
                font_typ.write_text(
                    '#set text(font: "NonExistentFontXYZ12345")\n= Clean Heading\nHello world.\n',
                    encoding="utf-8",
                )
                rc_strict = self.mod.main(
                    [str(font_typ), "--no-tone-check", "--no-visual-audit", "--strict", "--profile", "doc", "--compile", str(font_pdf)]
                )
                self.assertEqual(rc_strict, 1, "--strict must block on typst unknown font warning")


class TestSyncMetricsRevDiffAndPrlGates(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sm_mod = _load_module("sync_metrics_mod", REPO_ROOT / "bin/sync-metrics")
        cls.rd_mod = _load_module("rev_diff_mod", REPO_ROOT / "bin/rev-diff")
        cls.sub_mod = _load_module("audit_submission_mod2", REPO_ROOT / "bin/audit-submission")
        cls.fig_mod = _load_module(
            "audit_figure_layout_mod2",
            REPO_ROOT / "skills/paper-figure-style/scripts/audit_figure_layout.py",
        )

    def test_sync_metrics_emits_tex_typ_and_catches_stale_values(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            raw = {
                "max_dl_pct": "0.84%",
                "cont_mc": {"n_cases": 16},
                "_deprecated": {"6/6 cases": "Updated to 16 cases"},
                "_required_keys": ["max_dl_pct", "cont_mc_n_cases"],
            }
            flat = self.sm_mod.flatten_metrics(raw)
            tex = self.sm_mod.render_tex(flat, "metrics.json")
            typ = self.sm_mod.render_typ(flat, "metrics.json")
            self.assertIn(r"\newcommand{\MetricMaxDlPct}{0.84\%}", tex)
            self.assertIn('#let m-max-dl-pct = "0.84%"', typ)

            bad_doc = d / "bad.md"
            bad_doc.write_text("We ran 6/6 cases only.\n", encoding="utf-8")
            rep_bad = self.sm_mod.verify_documents(raw, flat, [bad_doc])
            bad_rules = {f["rule"] for f in rep_bad["findings"]}
            self.assertEqual(rep_bad["verdict"], "FAIL")
            self.assertIn("METRICS-STALE-VALUE", bad_rules)
            self.assertIn("METRICS-REQUIRED-ABSENT", bad_rules)

            good_doc = d / "good.md"
            good_doc.write_text("All 16 cases agree within 0.84%.\n", encoding="utf-8")
            rep_good = self.sm_mod.verify_documents(raw, flat, [good_doc])
            self.assertEqual(rep_good["verdict"], "PASS", rep_good["findings"])

    def test_rev_diff_extracts_docx_comments_to_rebuttal_csv(self) -> None:
        import zipfile

        doc_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
            '<w:p><w:commentRangeStart w:id="1"/><w:r><w:t>renewal floor 1.13</w:t></w:r><w:commentRangeEnd w:id="1"/></w:p>'
            '</w:body></w:document>'
        )
        comments_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<w:comments xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:comment w:id="1" w:author="Advisor" w:date="2026-12-23T10:00:00Z">'
            '<w:p><w:r><w:t>Clarify uniform-field assumption here.</w:t></w:r></w:p>'
            '</w:comment></w:comments>'
        )
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            docx_p = d / "reviewed.docx"
            with zipfile.ZipFile(docx_p, "w") as zf:
                zf.writestr("word/document.xml", doc_xml)
                zf.writestr("word/comments.xml", comments_xml)
            rows = self.rd_mod.extract_docx_comments(docx_p)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["id"], "R1-C1")
            self.assertEqual(rows[0]["reviewer"], "Advisor")
            self.assertIn("renewal floor 1.13", rows[0]["notes"])
            out_csv = d / "rr_tracker.csv"
            self.rd_mod.write_tracker_csv(rows, out_csv)
            self.assertIn("Clarify uniform-field assumption", out_csv.read_text(encoding="utf-8"))

    def test_audit_submission_prl_budget_and_symbol_collision(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            sym_p = d / "symbols.json"
            sym_p.write_text(
                json.dumps({
                    "rules": [{
                        "name": "field-vs-enf",
                        "pattern": r"P_\{\\mathrm\{POP\}\}\s*/\s*F\^2",
                        "hint": "Use \\mathcal{E} for electric field, not F.",
                    }]
                }),
                encoding="utf-8",
            )
            bib_p = d / "refs.bib"
            bib_p.write_text("@article{ref1, title={T}, author={A}, year={2024}}\n", encoding="utf-8")
            tex_p = d / "prl.tex"
            long_abs = "word " * 140  # ~700 chars > 600 PRL limit
            tex_p.write_text(
                "\\documentclass{revtex4-2}\n\\begin{document}\n"
                f"\\begin{{abstract}}{long_abs}\\end{{abstract}}\n"
                "See \\cite{ref1} with $\\eta \\propto P_{\\mathrm{POP}} / F^2$.\n"
                "\\bibliography{refs}\n\\end{document}\n",
                encoding="utf-8",
            )
            rep = self.sub_mod.audit_submission(tex_p, venue="prl", symbol_map=sym_p)
            rules = {f["rule"] for f in rep["findings"]}
            self.assertEqual(rep["verdict"], "FAIL")
            self.assertIn("PRL-ABSTRACT-TOO-LONG", rules)
            self.assertIn("SYMBOL-COLLISION", rules)
            self.assertIn("prl_budget", rep["stats"])

    def test_figure_gate_fail_on_missing_glyph_warning(self) -> None:
        try:
            import matplotlib  # noqa: F401
        except Exception:
            self.skipTest("matplotlib not installed")
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            script = d / "missing_glyph.py"
            out_png = d / "out.png"
            # Trigger a deterministic missing-glyph warning by requesting CJK chars absent from DejaVu Sans
            script.write_text(
                "import matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt\n"
                "matplotlib.rcParams['font.family'] = 'DejaVu Sans'\n"
                "fig, ax = plt.subplots(figsize=(3.5, 2.5))\n"
                "ax.plot([0, 1], [0, 1])\n"
                "ax.set_xlabel('Missing CJK: 缺字形', fontsize=8)\n"
                "ax.set_ylabel('Value', fontsize=8)\n"
                f"fig.savefig(r'{out_png}', dpi=150)\n"
                "plt.close(fig)\n",
                encoding="utf-8",
            )
            reps = self.fig_mod.run_script_with_gate(script, min_font_pt=7.0, fail_on_font_warning=True)
            self.assertEqual(len(reps), 1)
            rules = {f["rule"] for f in reps[0]["findings"]}
            self.assertIn("FONT-MISSING-GLYPH", rules)
            self.assertEqual(reps[0]["verdict"], "FAIL")


class TestAuditVisual(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_module("audit_visual_mod", REPO_ROOT / "bin/audit-visual")
        try:
            import numpy  # noqa: F401
            import PIL  # noqa: F401
            import pymupdf  # noqa: F401

            cls.has_deps = True
        except Exception:
            cls.has_deps = False

    def test_clean_templates_pass_zero_false_positives(self) -> None:
        if not self.has_deps:
            self.skipTest("pymupdf/PIL/numpy not installed")
        import shutil

        typst_bin = shutil.which("typst") or str(Path.home() / ".local/bin/typst")
        with tempfile.TemporaryDirectory() as td:
            def _fresh_or_static(stem: str) -> Path:
                typ_p = REPO_ROOT / "templates" / f"{stem}.typ"
                if Path(typst_bin).is_file() and typ_p.is_file():
                    out_p = Path(td) / f"{stem}.pdf"
                    res = subprocess.run([typst_bin, "compile", str(typ_p), str(out_p)], capture_output=True, text=True)
                    self.assertEqual(res.returncode, 0, f"Failed to compile {typ_p.name}:\n{res.stderr}")
                    return out_p
                return REPO_ROOT / "templates" / f"{stem}.pdf"

            rep_slide = self.mod.run_audit([_fresh_or_static("touying_talk")], profile="slide", use_cache=False)
            self.assertEqual(rep_slide["verdict"], "PASS", rep_slide["findings"])
            self.assertEqual(rep_slide["recommended_subagent_model"], "flash")

            rep_doc = self.mod.run_audit([_fresh_or_static("ucas_note")], profile="doc", use_cache=False)
            self.assertEqual(rep_doc["verdict"], "PASS", rep_doc["findings"])
            self.assertEqual(rep_doc["recommended_subagent_model"], "flash")

            rep_modern = self.mod.run_audit([_fresh_or_static("modern_report")], profile="doc", use_cache=False)
            self.assertEqual(rep_modern["verdict"], "PASS", rep_modern["findings"])
            self.assertEqual(rep_modern["recommended_subagent_model"], "flash")

    def test_pdf_defects_and_incremental_cache_lifecycle(self) -> None:
        if not self.has_deps:
            self.skipTest("pymupdf/PIL/numpy not installed")
        import pymupdf
        from PIL import Image, ImageDraw

        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            # Build a 3-page dirty PDF: p1 overlap+clip+stretched img, p2 blank, p3 orphan tail
            sq = Image.new("RGB", (80, 80), (240, 240, 240))
            ImageDraw.Draw(sq).rectangle([10, 10, 70, 70], outline=(20, 80, 180), width=4)
            sq_path = d / "square.png"
            sq.save(sq_path)

            dirty_pdf = d / "dirty.pdf"
            doc = pymupdf.open()
            p1 = doc.new_page(width=595, height=842)
            p1.insert_text((60, 120), "Overlapping text line A", fontsize=14)
            p1.insert_text((62, 121), "Overlapping text line B", fontsize=14)
            p1.insert_text((560, 200), "Clipped past right border!", fontsize=14)
            p1.insert_image(pymupdf.Rect(60, 260, 360, 320), filename=str(sq_path), keep_proportion=False)  # 5:1 vs 1:1
            doc.new_page(width=595, height=842)  # p2 blank
            p3 = doc.new_page(width=595, height=842)
            p3.insert_text((72, 95), "Single dangling orphan line.", fontsize=12)
            doc.save(dirty_pdf)
            doc.close()

            rep = self.mod.run_audit([dirty_pdf], profile="doc", use_cache=False)
            rules = {f["rule"] for f in rep["findings"]}
            self.assertEqual(rep["verdict"], "FAIL")
            self.assertIn("VIS-TEXT-OVERLAP", rules)
            self.assertIn("VIS-CLIP", rules)
            self.assertIn("VIS-IMG-DISTORT", rules)
            self.assertIn("VIS-BLANK", rules)
            self.assertIn("VIS-SPARSE-PAGE", rules)

            # Incremental cache lifecycle on a clean 2-page PDF
            clean_pdf = d / "clean.pdf"
            doc2 = pymupdf.open()
            c1 = doc2.new_page(width=640, height=360)
            c1.insert_text((50, 90), "Slide 1 clean headline with clear spacing", fontsize=16)
            c2 = doc2.new_page(width=640, height=360)
            c2.insert_text((50, 90), "Slide 2 clean headline with clear spacing", fontsize=16)
            doc2.save(clean_pdf)
            doc2.close()

            cache_dir = d / ".qa_cache"
            out_dir = d / "qa_out"

            # Tier 1 draft run MUST NOT overwrite cache
            r_t1 = self.mod.run_audit([clean_pdf], profile="slide", cache_dir=cache_dir, sheet=False)
            self.assertEqual(r_t1["verdict"], "PASS", r_t1["findings"])
            self.assertEqual(r_t1["counts"]["changed"], 2)
            self.assertFalse(any(cache_dir.glob("*.json")) if cache_dir.exists() else False)

            # Tier 2 first sheet run builds contact_sheet_01.png and commits cache
            r_t2a = self.mod.run_audit([clean_pdf], profile="slide", cache_dir=cache_dir, out_dir=out_dir, sheet=True)
            self.assertEqual(r_t2a["status"], "AUDITED")
            self.assertEqual(len(r_t2a["contact_sheets"]), 1)
            self.assertTrue(Path(r_t2a["contact_sheets"][0]).is_file())

            # Tier 2 repeat run without changes skips sheet cleanly
            r_t2b = self.mod.run_audit([clean_pdf], profile="slide", cache_dir=cache_dir, out_dir=out_dir, sheet=True)
            self.assertEqual(r_t2b["status"], "ALL_UNCHANGED")
            self.assertEqual(r_t2b["counts"]["changed"], 0)
            self.assertEqual(r_t2b["counts"]["unchanged"], 2)
            self.assertEqual(r_t2b["contact_sheets"], [])

            # Modify ONLY page 2 -> only 1 page selected for incremental sheet
            doc3 = pymupdf.open()
            c1 = doc3.new_page(width=640, height=360)
            c1.insert_text((50, 90), "Slide 1 clean headline with clear spacing", fontsize=16)
            c2 = doc3.new_page(width=640, height=360)
            c2.insert_text((50, 90), "Slide 2 UPDATED claim with big dark box", fontsize=16)
            c2.draw_rect(pymupdf.Rect(60, 140, 420, 300), color=(0.1, 0.2, 0.7), fill=(0.1, 0.2, 0.7))
            doc3.save(clean_pdf)
            doc3.close()

            r_t2c = self.mod.run_audit([clean_pdf], profile="slide", cache_dir=cache_dir, out_dir=out_dir, sheet=True)
            self.assertEqual(r_t2c["status"], "AUDITED")
            self.assertEqual(r_t2c["counts"]["changed"], 1)
            self.assertEqual(r_t2c["counts"]["unchanged"], 1)
            self.assertEqual(r_t2c["counts"]["selected_for_sheet"], 1)

    def test_figure_edge_clip_ole_placeholder_and_ref_pairwise_sheet(self) -> None:
        if not self.has_deps:
            self.skipTest("pymupdf/PIL/numpy not installed")
        from PIL import Image, ImageDraw

        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            # Clean 600 DPI figure (interior plot with generous white margin)
            good_fig = d / "fig_good.png"
            im_good = Image.new("RGB", (600, 400), (255, 255, 255))
            dr = ImageDraw.Draw(im_good)
            dr.rectangle([80, 60, 520, 340], outline=(30, 30, 30), width=3)
            dr.line([(90, 320), (260, 180), (500, 90)], fill=(27, 131, 254), width=5)
            im_good.save(good_fig, dpi=(600, 600))

            # Edge-clipped figure
            clip_fig = d / "fig_clip.png"
            im_clip = Image.new("RGB", (600, 400), (255, 255, 255))
            ImageDraw.Draw(im_clip).rectangle([0, 60, 520, 340], fill=(20, 20, 20))
            im_clip.save(clip_fig, dpi=(600, 600))

            rep_good = self.mod.run_audit([good_fig], profile="figure", use_cache=False)
            self.assertEqual(rep_good["verdict"], "PASS", rep_good["findings"])
            self.assertEqual(rep_good["recommended_subagent_model"], "inherit")

            rep_clip = self.mod.run_audit(
                [clip_fig],
                profile="figure",
                refs=[good_fig],
                out_dir=d / "qa_fig",
                use_cache=False,
                sheet=True,
            )
            clip_rules = {f["rule"] for f in rep_clip["findings"]}
            self.assertEqual(rep_clip["verdict"], "FAIL")
            self.assertIn("VIS-EDGE-CLIP", clip_rules)
            self.assertEqual(len(rep_clip["contact_sheets"]), 1)
            self.assertEqual(len(rep_clip["suspect_images"]), 1)

            # Broken OLE slide with tiny centered icon in empty interior
            ole_bad = d / "slide_05.png"
            im_ole = Image.new("RGB", (1920, 1080), (255, 255, 255))
            odr = ImageDraw.Draw(im_ole)
            odr.rectangle([0, 0, 1920, 110], fill=(20, 60, 130))  # header banner
            odr.rectangle([920, 500, 990, 570], fill=(200, 40, 40), outline=(0, 0, 0), width=2)  # tiny icon
            im_ole.save(ole_bad)

            rep_ole = self.mod.run_audit([ole_bad], profile="ole", use_cache=False)
            ole_rules = {f["rule"] for f in rep_ole["findings"]}
            self.assertEqual(rep_ole["verdict"], "FAIL")
            self.assertIn("VIS-OLE-PLACEHOLDER", ole_rules)
            self.assertEqual(rep_ole["recommended_subagent_model"], "inherit")

            # Unmatched --ref warns explicitly instead of silently skipping
            rep_unmatched = self.mod.run_audit(
                [good_fig, clip_fig],
                profile="figure",
                refs=[ole_bad],
                use_cache=False,
            )
            self.assertIn("VIS-REF-UNMATCHED", {f["rule"] for f in rep_unmatched["findings"]})

            # 3-column REF | CAND | DIFF heatmap tile width >= 1300
            with Image.open(rep_clip["contact_sheets"][0]) as sh_im:
                self.assertGreaterEqual(sh_im.width, 1350)

    def test_math_fractions_no_false_overlap_stale_cleanup_and_doc_layout_rules(self) -> None:
        if not self.has_deps:
            self.skipTest("pymupdf/PIL/numpy not installed")
        import shutil
        import pymupdf

        with tempfile.TemporaryDirectory() as td:
            d = Path(td)

            # 1. Real Typst display fractions MUST produce zero VIS-TEXT-OVERLAP false positives
            typst_bin = shutil.which("typst") or str(Path.home() / ".local/bin/typst")
            if Path(typst_bin).is_file():
                math_typ = d / "math_frac.typ"
                math_pdf = d / "math_frac.pdf"
                math_typ.write_text(
                    "#set page(paper: \"a4\", margin: 2cm)\n"
                    "= Fraction Stress Test\n"
                    "$ gamma_1 = (bb(E)[(G - M)^3]) / (sigma^3), quad "
                    "gamma_2 = (bb(E)[(G - M)^4]) / (sigma^4) - 3, quad "
                    "C_4 = kappa_4 / M^4 = (kappa_4 / v^2) dot (v / M^2)^2 $\n",
                    encoding="utf-8",
                )
                r = subprocess.run([typst_bin, "compile", str(math_typ), str(math_pdf)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                rep_math = self.mod.run_audit([math_pdf], profile="doc", use_cache=False)
                self.assertEqual(rep_math["verdict"], "PASS", rep_math["findings"])

            # 2. Multi-column slide table (10 visual rows x 3 cols = 30 cells) MUST NOT trigger VIS-DENSE-SLIDE
            table_pdf = d / "slide_table.pdf"
            doc_t = pymupdf.open()
            pg = doc_t.new_page(width=640, height=360)
            for row in range(10):
                y = 60 + row * 24
                for col, x in enumerate((40, 230, 420)):
                    pg.insert_text((x, y), f"Row {row} Col {col} value", fontsize=10)
            doc_t.save(table_pdf)
            doc_t.close()
            rep_tbl = self.mod.run_audit([table_pdf], profile="slide", use_cache=False)
            self.assertNotIn("VIS-DENSE-SLIDE", {f["rule"] for f in rep_tbl["findings"]})

            # 3. Mid-document sparse page + bottom orphan heading + annotated suspect ROI crop
            doc_pdf = d / "doc_layout.pdf"
            doc_l = pymupdf.open()
            p1 = doc_l.new_page(width=595, height=842)
            for i in range(6):
                p1.insert_text((72, 110 + i * 24), f"Body paragraph line {i} explaining results cleanly.", fontsize=10)
            p1.insert_text((72, 715), "Section 2: Stranded Heading", fontsize=14)
            p2 = doc_l.new_page(width=595, height=842)
            p2.insert_text((72, 95), "Only two lines left before an accidental pagebreak.", fontsize=10)
            p2.insert_text((72, 115), "Second short line.", fontsize=10)
            p3 = doc_l.new_page(width=595, height=842)
            for i in range(10):
                p3.insert_text((72, 110 + i * 24), f"Final page full paragraph line {i} with normal density.", fontsize=10)
            doc_l.save(doc_pdf)
            doc_l.close()

            out_dir = d / "qa_doc"
            out_dir.mkdir()
            # Plant stale sheet from an imaginary previous run to verify cleanup
            stale_sheet = out_dir / "contact_sheet_02.png"
            stale_sheet.write_bytes(TINY_PNG)

            rep_doc = self.mod.run_audit([doc_pdf], profile="doc", out_dir=out_dir, use_cache=False, sheet=True)
            doc_rules = {f["rule"] for f in rep_doc["findings"]}
            self.assertIn("VIS-ORPHAN-HEADING", doc_rules)
            self.assertIn("VIS-SPARSE-PAGE", doc_rules)
            self.assertFalse(stale_sheet.exists(), "Stale contact_sheet_02.png must be cleaned before regenerating")
            self.assertTrue(any(p.endswith("__roi.png") for p in rep_doc["suspect_images"]), rep_doc["suspect_images"])

            # 4. FAIL page hash MUST NOT be committed to .qa_cache/
            fail_pdf = d / "fail_cache.pdf"
            doc_f = pymupdf.open()
            pf = doc_f.new_page(width=640, height=360)
            pf.insert_text((60, 120), "Colliding heading A", fontsize=14)
            pf.insert_text((62, 121), "Colliding heading B", fontsize=14)
            doc_f.save(fail_pdf)
            doc_f.close()
            cdir = d / ".qa_cache"
            r_f1 = self.mod.run_audit([fail_pdf], profile="slide", cache_dir=cdir, out_dir=d / "qa_f", sheet=True)
            self.assertEqual(r_f1["verdict"], "FAIL")
            r_f2 = self.mod.run_audit([fail_pdf], profile="slide", cache_dir=cdir, out_dir=d / "qa_f", sheet=True)
            self.assertEqual(r_f2["status"], "AUDITED")
            self.assertEqual(r_f2["counts"]["changed"], 1)

            # 5. Vector curve/divider vs text collision (VIS-TEXT-VECTOR-OVERLAP) + white-halo exemption
            vec_pdf = d / "vector_overlap.pdf"
            doc_v = pymupdf.open()
            # Page 1: red vector curve slicing directly through unhaloed label -> MUST warn
            pv1 = doc_v.new_page(width=595, height=400)
            pv1.draw_polyline([(60, 120), (220, 150), (380, 180)], color=(0.85, 0.15, 0.15), width=1.5)
            pv1.insert_text((170, 153), "Unhaloed curve label", fontsize=11)
            # Page 2: same curve, but covered by a white halo rect before text + clean frame around text -> PASS
            pv2 = doc_v.new_page(width=595, height=400)
            pv2.draw_rect(pymupdf.Rect(50, 50, 500, 320), color=(0.1, 0.1, 0.1), width=1.0)
            pv2.draw_polyline([(60, 120), (220, 150), (380, 180)], color=(0.85, 0.15, 0.15), width=1.5)
            pv2.draw_rect(pymupdf.Rect(165, 138, 320, 160), color=None, fill=(1.0, 1.0, 1.0))
            pv2.insert_text((170, 153), "Properly haloed label", fontsize=11)
            pv2.insert_text((80, 260), "Clean label inside plot frame", fontsize=11)
            doc_v.save(vec_pdf)
            doc_v.close()

            rep_vec = self.mod.run_audit([vec_pdf], profile="doc", use_cache=False)
            p1_rules = {f["rule"] for f in rep_vec["items"][0]["findings"]}
            p2_rules = {f["rule"] for f in rep_vec["items"][1]["findings"]}
            self.assertIn("VIS-TEXT-VECTOR-OVERLAP", p1_rules, rep_vec["items"][0]["findings"])
            self.assertNotIn("VIS-TEXT-VECTOR-OVERLAP", p2_rules, rep_vec["items"][1]["findings"])

            # 6. Subtle cross-block floating label touch (~15% raw overlap) MUST trigger WARN: VIS-TEXT-TOUCH
            touch_pdf = d / "label_touch.pdf"
            doc_tc = pymupdf.open()
            ptc = doc_tc.new_page(width=400, height=200)
            ptc.insert_text((80, 100), "Electric field label", fontsize=10)
            ptc.insert_text((100, 109.5), "Gen 2", fontsize=10)
            doc_tc.save(touch_pdf)
            doc_tc.close()
            rep_tc = self.mod.run_audit([touch_pdf], profile="doc", use_cache=False)
            self.assertIn("VIS-TEXT-TOUCH", {f["rule"] for f in rep_tc["findings"]}, rep_tc["findings"])

            # 7. Heading glued closer to body than intra-paragraph leading MUST trigger WARN: VIS-SPACING-INVERSION
            rhythm_pdf = d / "spacing_inversion.pdf"
            doc_rh = pymupdf.open()
            prh = doc_rh.new_page(width=595, height=842)
            prh.insert_text((72, 120), "1.3 Heading Glued To Body", fontsize=12)
            # Tight 1.0 pt gap below heading vs generous 6.0 pt gap between body lines
            prh.insert_text((72, 132), "First body paragraph line with full width prose content here.", fontsize=10)
            prh.insert_text((72, 148), "Second body paragraph line with generous normal line leading.", fontsize=10)
            prh.insert_text((72, 164), "Third body paragraph line confirming normal intra-para gap.", fontsize=10)
            prh.insert_text((72, 180), "Fourth body paragraph line confirming normal intra-para gap.", fontsize=10)
            doc_rh.save(rhythm_pdf)
            doc_rh.close()
            rep_rh = self.mod.run_audit([rhythm_pdf], profile="doc", use_cache=False)
            self.assertIn("VIS-SPACING-INVERSION", {f["rule"] for f in rep_rh["findings"]}, rep_rh["findings"])

            # 8. Heading with less space above than below (Gestalt grouping inversion) + --dump-page diagnostic
            inv_pdf = d / "heading_above_lt_below.pdf"
            doc_iv = pymupdf.open()
            piv = doc_iv.new_page(width=595, height=842)
            piv.insert_text((72, 120), "Preceding body paragraph line one with normal full width.", fontsize=10)
            piv.insert_text((72, 136), "Preceding body paragraph line two right above heading.", fontsize=10)
            piv.insert_text((72, 154), "1.4 Inverted Proximity Heading", fontsize=12)
            piv.insert_text((72, 180), "Following body paragraph line one placed too far below.", fontsize=10)
            piv.insert_text((72, 196), "Following body paragraph line two with normal spacing.", fontsize=10)
            piv.insert_text((72, 212), "Following body paragraph line three with normal spacing.", fontsize=10)
            doc_iv.save(inv_pdf)
            doc_iv.close()
            rep_iv = self.mod.run_audit([inv_pdf], profile="doc", use_cache=False)
            self.assertIn("VIS-SPACING-INVERSION", {f["rule"] for f in rep_iv["findings"]}, rep_iv["findings"])
            dump_txt = self.mod.dump_pdf_page(inv_pdf, 1)
            self.assertIn("1.4 Inverted Proximity Heading", dump_txt)
            self.assertIn("Fonts (", dump_txt)


if __name__ == "__main__":
    unittest.main()
