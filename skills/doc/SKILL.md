---
name: doc
description: Build or audit single-source academic documents (.tex/.typ/.md -> Word/PDF) via pan-docx, audit-docx-omml, word2pdf, and UCAS/Typst templates.
disable-model-invocation: true
---

# `/science-pub:doc` — Three-Track Single-Source Document Build & Word QA

Execute the `science-pub` single-source document pipeline for `$ARGUMENTS`. Never convert `PDF -> DOCX`.

## Track Selection

| Use Case | Source & Template | Command |
| :--- | :--- | :--- |
| **Journal manuscript / SM** | `.tex` (`templates/ucas_article.tex` or venue class) | `pan-docx <in.tex> [out.docx] --pdf` (WSL `latexmk` or Windows TeX Live fallback) |
| **Fast PDF reports / tech notes (Default)** | `.typ` (`templates/modern_report.typ` sans-serif; or `templates/ucas_note.typ` serif UCAS) | `lint-talk-typ <in.typ> --profile doc --no-tone-check --compile <out.pdf>` |
| **Advisor-editable Word notes** | `.md` | Draft: `pan-docx <in.md> [out.docx] --preset ucas` (zero COM); Final: `--qa-final qa/` |

## Standalone QA & Helper Commands

- XML/OMML/table pre-flight gate (`<0.1 s`, draft default): `audit-docx-omml <doc.docx>`
- Tier-2 final visual QA (single Word COM export → `3×2` contact sheet + `.qa_cache/` diff → `flash` read-only subagent): `pan-docx <in.md> --preset ucas --qa-final qa/` (or `word2pdf <in.docx> out.pdf && audit-visual out.pdf --profile doc --sheet --out-dir qa/`)
- Bespoke `python-docx` OMML helper (when custom callouts/tracked changes are required): `skills/physics-paper-craft/scripts/omml_helper.py` (default `STIX Two Math`).

If the user asks to inspect or surgically edit an existing `.docx` with tracked changes or comments, also load the `docx` skill.
