---
name: doc
description: Build or audit single-source academic documents (.tex/.typ/.md -> Word/PDF) via pan-docx, audit-docx-omml, word2pdf, and UCAS/Typst templates.
disable-model-invocation: true
---

# `/sci-kit:doc` — Three-Track Single-Source Document Build & Word QA

Execute the `sci-kit` single-source document pipeline for `$ARGUMENTS`. Never convert `PDF -> DOCX`.

## Track Selection

| Use Case | Source & Template | Command |
| :--- | :--- | :--- |
| **Journal manuscript / SM** | `.tex` (`templates/ucas_article.tex` or venue class) | `pan-docx <in.tex> [out.docx] --pdf` (WSL `latexmk` or Windows TeX Live fallback) |
| **Fast PDF-only derivations / notes** | `.typ` (`templates/ucas_note.typ`) | `typst compile <in.typ> <out.pdf>` |
| **Advisor-editable Word notes** | `.md` | `pan-docx <in.md> [out.docx] --preset ucas --qa-pages qa/` (or `--preset compact`) |

## Standalone QA & Helper Commands

- XML/OMML/table pre-flight gate (`<0.1 s`): `audit-docx-omml <doc.docx>`
- Real Microsoft Word COM PDF + page PNGs: `word2pdf <in.docx> [out.pdf] --pages qa/ --dpi 130`
- Bespoke `python-docx` OMML helper (when custom callouts/tracked changes are required): `skills/physics-paper-craft/scripts/omml_helper.py` (default `STIX Two Math`).

If the user asks to inspect or surgically edit an existing `.docx` with tracked changes or comments, also load the `docx` skill.
