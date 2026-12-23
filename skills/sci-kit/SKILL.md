---
name: sci-kit
description: Personal academic workflow router (`/sci-kit`) mapping writing, figures, OriginPro/OLE, research talks, and prior-art/BibTeX verification across owned and referenced skills.
disable-model-invocation: true
---

# `sci-kit` — Personal Academic Workflow Router

Use this single entry point whenever you want to locate or dispatch the right
academic skill or CLI without memorizing individual names.

## Plugin Slash Subcommands (`/sci-kit:<cmd>`, Zero Context Load)

Type `/sci-kit` in Antigravity CLI or Claude Code to autocomplete these plugin-namespaced shortcuts (`disable-model-invocation: true`, kept out of `~/.agents/skills/` so the `sci-kit:` namespace is never shadowed):

| Command | Dispatches To |
| :--- | :--- |
| `/sci-kit:paper` | `physics-paper-craft` (5 red lines, 50-point gate, `audit_physics_prose.py`) |
| `/sci-kit:figure` | `paper-figure-style` (Round-1 grayscale HTML → Round-2 palette HTML → `audit_figure_layout.py`) |
| `/sci-kit:ole` | `origin-ppt-ole` (Windows COM batch `Origin95.Graph` OLE embedding & ZIP ProgID audit) |
| `/sci-kit:talk` | `research-talk-ppt` (Default Route A Typst + Touying; explicit Route B `/ppt-master`) |
| `/sci-kit:doc` | 3-track single-source build (`pan-docx`, `typst compile`, `audit-docx-omml`, `word2pdf`) |
| `/sci-kit:prior-art` | `oa-prior-art` (4-source search, DOI → BibTeX, retraction/preprint `.bib` audit, `3W` scan, L3 claim check) |
| `/sci-kit:lint` | `audit-submission` + `lint-manuscript` + `audit_physics_prose.py --check-uncited` / `audit-docx-omml` / `audit_pptx_deck.py` |
| `/sci-kit:review` | Multi-perspective pre-submission review (mechanical gate → cross-section consistency → Physics Referee + Devil's Advocate → optional `codex-critic`) |
| `/sci-kit:rebuttal` | R&R comment decomposition CSV + point-by-point drafting + `audit_rebuttal.py` coverage/locator/tone audit |
| `/sci-kit:doctor` | `scripts/doctor.py` + `agy plugin validate --strict` |

## Owned Bundle Skills (`~/src/sci-kit/skills/`)

| Task | Skill (Antigravity / Claude Code) | Role |
| :--- | :--- | :--- |
| **Physics argument & 5 red-line gate** | `physics-paper-craft` (`/sci-kit:physics-paper-craft`) | Causal Results, intuition-first concepts, zero coinages/non-physics terms, zero figure-number redundancy, 50-point pre-delivery scorecard |
| **Paper figures (Architecture → Palette HTML → Sync)** | `paper-figure-style` (`/sci-kit:paper-figure-style`) | Round-1 grayscale architecture HTML → Round-2 palette HTML (`default_palettes.json`) → `audit_figure_layout.py` → 600 DPI export & manuscript color sync |
| **Live OriginPro OLE in PowerPoint** | `origin-ppt-ole` (`/sci-kit:origin-ppt-ole`) | Windows COM batch `Origin95.Graph` OLE embedding + ZIP ProgID check + 3-way QA |
| **Research talk architecture & dual render** | `research-talk-ppt` (`/sci-kit:research-talk-ppt`) | One Slide One Claim, Ghost-Deck test, 6 talk presets (`scene-presets.md`), `crop_pdf_evidence.py` → **Default Route A** (`Typst + Touying` via `templates/touying_talk.typ`, optional Tylina polish), or explicit **Route B** editable `.pptx` via `/ppt-master` + `audit_pptx_deck.py` |

## Local Deterministic CLIs (`~/src/sci-kit/bin/` → `~/.local/bin/`)

- **Single-source academic document build & Word QA (never `PDF -> DOCX`)**:
  - `pan-docx <in.tex|in.md> [out.docx] [--preset ucas|compact] [--pdf] [--qa-pages <dir>] [--bib refs.bib]`
    - Default `--preset ucas`: cover-free UCAS 2022 typography (`templates/ucas_reference.docx`, 宋体+TNR 小四 12 pt / 黑体标题 / 三线表 / 小五页码) + automatic `STIX Two Math` OMML font injection (`--math-font`) + automatic `audit-docx-omml`.
    - `.tex --pdf` compiles via WSL `latexmk` or automatic Windows TeX Live `latexmk.exe` fallback; `.md --pdf` exports via `word2pdf`.
  - `audit-docx-omml <doc.docx>` — `<0.1 s` pure-stdlib XML/OMML/table pre-flight gate (empty `<m:d>`, leaked `text`/raw LaTeX, collapsed `<m:groupChr>`, solid shading, ZIP dir entries).
  - `word2pdf <in.docx> [out.pdf] [--pages <dir>] [--dpi 130]` — real Windows Microsoft Word COM (`FileFormat=17`) PDF export + optional `pdftoppm` PNG rendering for visual QA.
  - **Three-track authoring dispatch**:
    - Journal manuscripts / SM (PRL, SST, IEEE) → `.tex` single source (`templates/revtex_prl_4page.tex` or `templates/ucas_article.tex`) + `sync-metrics` + `pan-docx --pdf`
    - PDF-only Chinese derivations / lab reports → Typst `.typ` (`templates/ucas_note.typ`, `typst compile` in ~0.03 s)
    - Advisor-editable Word notes / outlines → `.md` + `pan-docx --preset ucas --qa-pages qa/`
  - Bespoke `python-docx` OMML helper (when custom callout cards/tracked changes are required): `skills/physics-paper-craft/scripts/omml_helper.py` (default `STIX Two Math`).
  - **Single-source numeric binding & revision loop**:
    - `sync-metrics metrics.json --emit-tex metrics.tex --emit-typ metrics.typ --verify draft.md talk.typ` (zero-drift LaTeX/Typst metric macros + stale-value check)
    - `rev-diff docx-comments reviewed.docx -o rr_tracker.csv` (extract advisor Word comments directly into `audit_rebuttal.py` CSV) / `rev-diff tex old.tex new.tex -o diff.tex --pdf` (`latexdiff` wrapper)
- **4-source prior-art, BibTeX export & `.bib` verification**:
  - `oa-prior-art --source all --search "..." --year-from 2020 --n 6` (OpenAlex + Crossref + arXiv + NASA ADS)
  - `oa-prior-art --doi <doi> --bibtex` (authoritative DOI lookup & ready-to-paste BibTeX)
  - `oa-prior-art --verify-bib refs.bib --bib-report bib_audit.md` (anti-hallucination BibTeX audit)
- **Unified manuscript, submission-package & physics-craft lint**:
  - `audit-submission <manuscript.tex|md> [--bib refs.bib] [--min-dpi 300] [--venue prl] [--symbol-map symbols.json]` (two-way `\cite`↔`.bib`, `\ref`↔`\label`, figure existence/DPI, acronym first-use, placeholder gate, APS PRL 3750-word/600-char budget & symbol-collision checks)
  - `lint-manuscript <draft.md|tex>` (`prose_audit` + placeholder gate + Vale + ChkTeX)
  - `lint-talk-typ <talk.typ> [--root .] [--forbid-preset prl-physics] [--check-crops ...]` (`<0.1 s` Typst/Touying pre-flight gate: Markdown `**`, math `\ `, bare ASCII subscripts, missing images, crop edge-bleed)
  - `python3 ~/.agents/skills/physics-paper-craft/scripts/audit_physics_prose.py <draft.md> [--check-uncited]`
  - `python3 ~/.agents/skills/physics-paper-craft/scripts/audit_rebuttal.py --audit --tracker rr_tracker.csv --response response.md --manuscript revised.tex`
- **Full-stack bundle health check**:
  - `python3 ~/src/sci-kit/scripts/doctor.py --check-win`

## Referenced Companion & Third-Party Skills (Not Copied; Upstream-Updatable)

### Auto-Invoked Companions
- **`sci-writing-craft`** (`~/src/sci-writing-craft`) — Primary manuscript engineering (IMRaD, APS/LaTeX, 5-book MinerU lookup, submission/rebuttal/review playbooks).
- **`academic-humanizer`** — Final English voice polish & AI-tell removal.
- **`docx`** — Word `.docx` formatting, OMML equations, tracked changes (local WSL overrides route to `pan-docx` / `audit-docx-omml` / `word2pdf` + `STIX Two Math`).
- **`origin-publication-figures`** — Native OriginPro `.opju` reconstruction & 2027 LabTalk rules.
- **`pptx`** — Existing `.pptx` text extraction, surgical XML edits, schema QA.
- **`llm-wiki`** / **`paper-fetch`** — Local research vault lookup & legal PDF retrieval chain.

### Manual On-Demand Tools (Zero Persistent Context Load — Invoke by Typing `/name`)
- `/prl-paper-style` — 200-paper official PRL Letter style, phrasebook & `prl.mplstyle`.
- `/journal-abbrev` — ISO 4 / MEDLINE journal abbreviation & `.bib` standardization.
- `/semanticscholar-skill` — Semantic Scholar citation traversal & author h-index.
- `/figgenie-paper-diagram` — Non-data SVG architecture / mechanism diagrams.
- `/scientific-figure-editor` — Deep multi-panel pruning reference (`references/composition.md`).
- `/academic-figure-patterns` — Deep chart-form pattern library (`docs/CLAIM_TO_PATTERN.md`, `patterns/`).
- `/ppt-master` (v8.0.0) — Editable `.pptx` rendering (native DrawingML + OMML); manual-only (`disable-model-invocation: true`) so talks default to Route A (`Typst + Touying`) unless `.pptx` or Origin OLE is requested.
- `/gorden-ppt-skill` — 21 built-in Chinese PPT templates or fixed-template text swap.
- `/seaslides-typst-slides-skill` — Official Touying/Typst slide engine (Quick Mode & Full Mode, backing `research-talk-ppt` Route A).
- `/tylina` — Official Tylina Typst live-editor coediting, page preview, and validation.
- `/typst-science` — Source-faithful scientific/engineering Typst notation, units, and equations.

## Quick Dispatch Rule

When the user invokes `/sci-kit <task>` (or starts any paper-writing, figure-design, or research-talk task):
1. Pick the minimal 1–2 skills/CLIs above that own the task and read the selected skill's `SKILL.md` (or tell the user the exact `/manual-skill` name if a manual skill is needed).
2. **Proactively brief the user in 3–5 lines before editing or rendering**: state the chosen `sci-kit` skill/route (e.g., `.tex` vs `.md` + `pan-docx`, Round-1/Round-2 HTML funnel, Route A `Typst + Touying` vs Route B `/ppt-master`), the staged execution path and design rationale, the deterministic QA gates that will run, and which decision points require user sign-off.
3. Execute directly without loading unrelated skills once the path is clear or confirmed.
