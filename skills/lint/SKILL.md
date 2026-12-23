---
name: lint
description: Run unified static QA across manuscripts (.md/.tex), submission packages (.tex+.bib+figs), R&R rebuttals, Word (.docx), and talks (.pptx).
disable-model-invocation: true
---

# `/science-pub:lint` — Unified Academic Artifact Linter

Run the matching deterministic auditors for the target file(s) in `$ARGUMENTS`:

- **Pre-submission package (`.tex` / `.md` + `.bib` + figures)**:
  ```bash
  audit-submission <file> [--bib refs.bib] [--min-dpi 300]
  ```
  Checks two-way `\cite`↔`.bib` alignment, `\ref`↔`\label`, duplicate labels, figure existence & raster DPI, undefined repeated acronyms, and unresolved placeholders.
- **Markdown / LaTeX prose & physics red lines (`.md`, `.tex`)**:
  ```bash
  lint-manuscript <file>
  python3 ~/.agents/skills/physics-paper-craft/scripts/audit_physics_prose.py <file> --check-uncited
  ```
- **BibTeX file (`.bib`)**:
  ```bash
  oa-prior-art --verify-bib <refs.bib>
  ```
- **R&R rebuttal package (`rr_tracker.csv` + `response.md`)**:
  ```bash
  python3 ~/.agents/skills/physics-paper-craft/scripts/audit_rebuttal.py --audit --tracker <rr_tracker.csv> --response <response.md> [--manuscript <rev.tex>]
  ```
- **Word documents (`.docx`)**:
  ```bash
  audit-docx-omml <file>
  ```
- **Post-render PDF / figure / OLE visual QA (`.pdf`, `.png`)**:
  ```bash
  audit-visual <file...> --profile <slide|doc|figure|ole> [--sheet --out-dir qa/] [--ref ...]
  ```
  Tier-1 (`<0.5 s` script-only, zero LLM vision) by default; pass `--sheet` at final delivery for `.qa_cache/` incremental diff + contact sheet (`flash` subagent for `slide`/`doc`, `inherit` for `figure`/`ole`).
- **PowerPoint decks (`.pptx`)**:
  ```bash
  python3 ~/.agents/skills/research-talk-ppt/scripts/audit_pptx_deck.py <file>
  ```

## Output Format

Group findings by severity (`FAIL` first, then `WARN`) with exact file/line/slide locations and concise actionable fixes. Do not edit the target file unless the user asked to fix findings.
