---
name: science-pub
description: Personal academic workflow router (`/science-pub`) mapping writing, figures, OriginPro/OLE, research talks, and prior-art/BibTeX verification across owned and referenced skills.
disable-model-invocation: true
---

# `science-pub` — Personal Academic Workflow Router

Use this single entry point whenever you want to locate or dispatch the right
academic skill or CLI without memorizing individual names.

## Plugin Slash Subcommands (`/science-pub:<cmd>`, Zero Context Load)

Type `/science-pub` in Antigravity CLI or Claude Code to autocomplete these plugin-namespaced shortcuts (`disable-model-invocation: true`, kept out of `~/.agents/skills/` so the `science-pub:` namespace is never shadowed):

| Command | Dispatches To |
| :--- | :--- |
| `/science-pub:paper` | `physics-paper-craft` (5 red lines, 50-point gate, `audit_physics_prose.py`, `codex-critic plan` on outline) |
| `/science-pub:figure` | `paper-figure-style` (Round-1 grayscale HTML → Round-2 palette HTML → `audit_figure_layout.py`) |
| `/science-pub:ole` | `origin-ppt-ole` (Windows COM batch `Origin95.Graph` OLE embedding & ZIP ProgID audit) |
| `/science-pub:talk` | `research-talk-ppt` (Default Route A logo-free `stargazer` Typst + Touying; `--strict --forbid-preset prl-physics`; `codex-critic plan` + `evidence`; explicit Route B `/ppt-master`) |
| `/science-pub:doc` | 3-track single-source build (`pan-docx`, `typst compile`, `audit-docx-omml`, `word2pdf`) |
| `/science-pub:prior-art` | `oa-prior-art` (4-source search, DOI → BibTeX, retraction/preprint `.bib` audit, `3W` scan, L3 claim check) |
| `/science-pub:lint` | `audit-submission` + `lint-manuscript` + `audit_physics_prose.py --check-uncited` / `audit-docx-omml` / `audit_pptx_deck.py` |
| `/science-pub:review` | Multi-perspective pre-submission review (mechanical gate → cross-section consistency → Physics Referee + Devil's Advocate → mandatory `codex-critic evidence` in `agy`) |
| `/science-pub:rebuttal` | R&R comment decomposition CSV + point-by-point drafting + `audit_rebuttal.py` + mandatory `codex-critic evidence` in `agy` |
| `/science-pub:doctor` | `scripts/doctor.py` + `agy plugin validate --strict` |

## Owned Bundle Skills (`~/src/science-pub/skills/`)

| Task | Skill (Antigravity / Claude Code) | Role |
| :--- | :--- | :--- |
| **Physics argument & 5 red-line gate** | `physics-paper-craft` (`/science-pub:physics-paper-craft`) | Causal Results, intuition-first concepts, zero coinages/non-physics terms, zero figure-number redundancy, 50-point pre-delivery scorecard |
| **Paper figures (Architecture → Palette HTML → Sync)** | `paper-figure-style` (`/science-pub:paper-figure-style`) | Round-1 grayscale architecture HTML → Round-2 palette HTML (`default_palettes.json`) → `audit_figure_layout.py` → 600 DPI export & manuscript color sync |
| **Live OriginPro OLE in PowerPoint** | `origin-ppt-ole` (`/science-pub:origin-ppt-ole`) | Windows COM batch `Origin95.Graph` OLE embedding + ZIP ProgID check + 3-way QA |
| **Research talk architecture & dual render** | `research-talk-ppt` (`/science-pub:research-talk-ppt`) | One Slide One Claim, Ghost-Deck test, 6 talk presets (`scene-presets.md`), `crop_pdf_evidence.py`, `codex-critic` (`plan` + `evidence`) → **Default Route A** (logo-free `stargazer` Typst + Touying via `templates/touying_talk.typ`, optional Tylina polish), or explicit **Route B** editable `.pptx` via `/ppt-master` + `audit_pptx_deck.py` |

## Codex Independent Stage Review Matrix (`codex-critic`, agy-only)

When running in Antigravity (`agy`), enforce independent read-only Codex review (`bash "$HOME/.gemini/config/skills/codex-critic/scripts/review.sh" plan|evidence`) at these agreed high-risk academic milestones (never recurse inside Codex — `CODEX_THREAD_ID` / `CRITIC_RUNNING` must be unset; pass exact absolute paths for `.gitignore`d directories such as `results/` and `.scratch/`; report the Codex report path and original verdict verbatim, and never fabricate conclusions on failure):

| Workflow / Skill | Mandatory Codex Milestones (in `agy`) | What Codex Audits |
| :--- | :--- | :--- |
| **Paper / Outline** (`physics-paper-craft`, `/science-pub:paper`) | `plan` before locking outline/argument spine; full draft routes to `/science-pub:review` (`evidence`) | Causal spine, strongest physical counter-example, alternative mechanisms, scope honesty |
| **Pre-Submission Review** (`/science-pub:review`) | `evidence` before final submission handoff | Cross-model Creator ≠ Critic audit of numbers, claims, citations, and referee findings |
| **R&R Rebuttal** (`/science-pub:rebuttal`) | `evidence` after `audit_rebuttal.py` before final R&R submission | Missed sub-comments, ungrounded promises, locator accuracy, defensiveness |
| **Research Talk** (`research-talk-ppt`, `/science-pub:talk`) | `plan` on Ghost-Deck/blueprint before coding slides; `evidence` before final delivery | Strict One Slide, One Claim (`一页一事`), causal storyline gaps, numeric/DOI grounding |
| **Figures & Tooling** (`paper-figure-style`, `origin-ppt-ole`, `doc`, `lint`, `doctor`) | **Skipped by default** (use deterministic gates + visual QA; optional `evidence` only for complex data-transform scripts) | Fast HTML/script/visual QA without adding unnecessary latency to routine work |

## Local Deterministic CLIs (`~/src/science-pub/bin/` → `~/.local/bin/`)

- **Single-source academic document build & Word QA (never `PDF -> DOCX`)**:
  - `pan-docx <in.tex|in.md> [out.docx] [--preset ucas|compact] [--pdf] [--qa-final <dir>] [--bib refs.bib]`
    - Default `--preset ucas`: cover-free UCAS 2022 typography (`templates/ucas_reference.docx`, 宋体+TNR 小四 12 pt / 黑体标题 / 三线表 / 小五页码) + automatic `STIX Two Math` OMML font injection (`--math-font`) + automatic `<0.1 s` `audit-docx-omml` (**zero Word COM during drafts**).
    - Tier-2 final QA (`--qa-final <dir>`, backwards-compatible alias `--qa-pages`): runs `word2pdf` once and pipes into `audit-visual --profile doc --sheet` (`3×2` contact sheet + `.qa_cache/` incremental diff + suspect crops, inspected by a **`flash` read-only subagent**).
    - `.tex --pdf` compiles via WSL `latexmk` or automatic Windows TeX Live `latexmk.exe` fallback; `.md --pdf` exports via `word2pdf`.
  - `audit-docx-omml <doc.docx>` — `<0.1 s` pure-stdlib XML/OMML/table pre-flight gate (empty `<m:d>`, leaked `text`/raw LaTeX, collapsed `<m:groupChr>`, solid shading, ZIP dir entries).
  - `word2pdf <in.docx> [out.pdf] [--pages <dir>] [--dpi 130]` — real Windows Microsoft Word COM (`FileFormat=17`) PDF export (reserve for final PDF/Tier-2 QA, never routine draft loops).
  - **Three-track authoring dispatch**:
    - Journal manuscripts / SM (PRL, SST, IEEE) → `.tex` single source (`templates/revtex_prl_4page.tex` or `templates/ucas_article.tex`) + `sync-metrics` + `pan-docx --pdf`
    - Fast PDF-only reports / technical notes / handbooks → Typst `.typ` (**default** `templates/modern_report.typ` sans-serif `Noto Sans CJK SC`, or `templates/ucas_note.typ` formal serif UCAS 2022; compile + Tier-1 QA via `lint-talk-typ <in.typ> --profile doc --no-tone-check --compile <out.pdf>`)
    - Advisor-editable Word notes / outlines → `.md` + `pan-docx --preset ucas` (drafts: zero COM) → `--qa-final qa/` (final delivery only)
  - Bespoke `python-docx` OMML helper (when custom callout cards/tracked changes are required): `skills/physics-paper-craft/scripts/omml_helper.py` (default `STIX Two Math`).
  - **Single-source numeric binding & revision loop**:
    - `sync-metrics metrics.json --emit-tex metrics.tex --emit-typ metrics.typ --verify draft.md talk.typ` (zero-drift LaTeX/Typst metric macros + stale-value check)
    - `rev-diff docx-comments reviewed.docx -o rr_tracker.csv` (extract advisor Word comments directly into `audit_rebuttal.py` CSV) / `rev-diff tex old.tex new.tex -o diff.tex --pdf` (`latexdiff` wrapper)
- **4-source prior-art, BibTeX export & `.bib` verification**:
  - `oa-prior-art --source all --search "..." --year-from 2020 --n 6` (OpenAlex + Crossref + arXiv + NASA ADS)
  - `oa-prior-art --doi <doi> --bibtex` (authoritative DOI lookup & ready-to-paste BibTeX)
  - `oa-prior-art --verify-bib refs.bib --bib-report bib_audit.md` (anti-hallucination BibTeX audit)
- **Unified manuscript, submission-package, visual QA & physics-craft lint**:
  - **Cross-repo sandbox note**: `~/.local/bin/{audit-visual,lint-talk-typ}` symlink into `~/src/science-pub/bin/` and route heavy PDF/image checks via `~/miniconda3/bin/python3`; when running from another workspace whose shell sandbox hides `~/src/science-pub` or `~/miniconda3` (`exit 127`), batch multi-checks via `run_checks` or run the single CLI outside the sandbox.
  - `audit-visual <pdf|png ...> --profile <slide|doc|figure|ole> [--sheet --out-dir qa/] [--ref ...] [--dump-page N]` — Two-Tier post-render visual gate (`PyMuPDF + PIL/numpy`, auto-routes `~/miniconda3/bin/python3`):
    - **Tier 1 (Drafts, default)**: `<0.5 s` deterministic checks (`FAIL`: tofu, clipping, blank/OLE placeholder, aspect distortion `>5%`, span-level text overlap `>25%` with math ink-gap verification; `WARN` → `SUSPECT`: cross-block label touch `VIS-TEXT-TOUCH`, stroked vector-vs-text collision `VIS-TEXT-VECTOR-OVERLAP`, heading vertical-rhythm inversion `VIS-SPACING-INVERSION`, mid-doc/tail sparse page, bottom orphan heading, Y-clustered dense slide, low DPI, `--ref` mismatch), zero PNG dumps, zero LLM vision. Use `--dump-page N` to inspect exact page bboxes/gaps/fonts without ad-hoc scripts.
    - **Tier 2 (Final delivery / post-redesign, `--sheet`)**: cleans stale sheets, runs `.qa_cache/` incremental page-hash diff (never caching `FAIL` pages), builds color-coded contact sheets (`2×2` slide, `3×2` doc, 3-column `REF|CAND|DIFF` heatmap for `--ref`) + red-box annotated `suspects/` & `__roi.png` zooms ONLY for changed/suspect items, then runs **1 contact-sheet sweep** via a read-only subagent (**`flash`** for slides/docs; **`inherit`** for 600 DPI paper figures & Origin/OLE comparisons).
  - `audit-submission <manuscript.tex|md> [--bib refs.bib] [--min-dpi 300] [--venue prl] [--symbol-map symbols.json]` (two-way `\cite`↔`.bib`, `\ref`↔`\label`, figure existence/DPI, acronym first-use, placeholder gate, APS PRL 3750-word/600-char budget & symbol-collision checks)
  - `lint-manuscript <draft.md|tex>` (`prose_audit` + placeholder gate + Vale + ChkTeX)
  - `lint-talk-typ <talk.typ> [--root .] [--profile slide|doc] [--forbid-preset prl-physics] [--compile out.pdf] [--qa-sheet qa/]` (`<0.1 s` Typst pre-flight gate catching `**bold**`, math `\ `, accidental LaTeX commands `TYP-LATEX-IN-MATH`, missing images, and `typst compile` stderr font warnings under `--strict`, plus auto Tier-1 `audit-visual` after `--compile`; `--qa-sheet` builds Tier-2 contact sheet)
  - `python3 ~/.agents/skills/physics-paper-craft/scripts/audit_physics_prose.py <draft.md> [--check-uncited]`
  - `python3 ~/.agents/skills/physics-paper-craft/scripts/audit_rebuttal.py --audit --tracker rr_tracker.csv --response response.md --manuscript revised.tex`
- **Full-stack bundle health check**:
  - `python3 ~/src/science-pub/scripts/doctor.py --check-win`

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

When the user invokes `/science-pub <task>` (or starts any paper-writing, figure-design, or research-talk task):
1. Pick the minimal 1–2 skills/CLIs above that own the task and read the selected skill's `SKILL.md` (or tell the user the exact `/manual-skill` name if a manual skill is needed).
   - **Academic Prose Dual-Sign Rule (涉及正式学术文字默认双签)**:
     - **Manuscripts, outlines, cover letters, rebuttals, and peer reviews (`.md` / `.tex` / `.docx`)**: Always co-run **`physics-paper-craft`** (physics causality & 5 red lines) + **`sci-writing-craft`** (IMRaD prose craft, certainty calibration, and `lint-manuscript` running `prose_audit + Vale + ChkTeX` synced with `references/academic_tone_rules.json`).
     - **Research talk slides (`.typ`)**: Follow `sci-writing-craft`'s restrained academic prose standards while running **`lint-talk-typ --root . --strict --compile`** (same `academic_tone_rules.json` rules without Vale false-positives on Typst syntax) + `codex-critic` semantic review.
     - **Everyday chat / pure code debugging**: Do not invoke `sci-writing-craft`.
2. **Proactively brief the user in 3–5 lines before editing or rendering**: state the chosen `science-pub` skill/route (e.g., `.tex` vs `.md` + `pan-docx`, Round-1/Round-2 HTML funnel, Route A `Typst + Touying` vs Route B `/ppt-master`), the staged execution path and design rationale, the deterministic QA gates that will run, and which decision points require user sign-off.
3. Execute directly without loading unrelated skills once the path is clear or confirmed.
