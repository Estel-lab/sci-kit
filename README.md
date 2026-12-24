<div align="center">

# `science-pub`

**End-to-End Academic Research Skill Bundle & Deterministic CLI Toolkit**

*Physics Manuscript Craft · Two-Round HTML Figure Design · Live OriginPro OLE · Research Talk Architecture · 4-Source Prior-Art & BibTeX Verification*

English | [简体中文](README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Dual Harness](https://img.shields.io/badge/Harness-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Pi-2D8A68.svg)](#quick-start)

</div>

---

`science-pub` is a dual-harness AI Agent Skill plugin and deterministic script suite built for **physics, semiconductor, optics, device, and computational research workflows**. It pairs structured methodology skills with executable verification scripts so quality gates are enforced by code rather than model memory alone.

## Design Principles

- **Dual-Harness Native Packaging**: Ships both `plugin.json` (**Antigravity**) and `.claude-plugin/plugin.json` (**Claude Code**, exposing `/science-pub:<skill>`), plus shared `~/.agents/skills/` symlinks for **Codex** and **Pi**.
- **Reference, Don't Fork External Skills**: Third-party and companion skills are declared in [`dependencies.json`](dependencies.json) without vendoring their source code, keeping upstream `npx skills` / `git pull` updates clean and low-frequency skills at zero persistent context load (`disable-model-invocation: true`).
- **Deterministic Gates First**: Visual layout collisions, prohibited coinages/curve-recital prose, PowerPoint Ghost-Deck/ASCII-math defects, OriginPro OLE ProgID integrity, and BibTeX citation hallucinations are checked programmatically.

---

## Owned Skills (`skills/`)

| Skill | Invocation (Antigravity / Claude Code) | Core Workflow & Executable Scripts |
| :--- | :--- | :--- |
| **`science-pub`** | Manual (`/science-pub`) | Zero-context-load single-entry router across all owned skills, local CLIs, and referenced external skills. |
| **`physics-paper-craft`** | Auto (`/science-pub:physics-paper-craft`) | 5 non-negotiable physics writing rules (causal Results, intuition-first concepts, zero figure-number redundancy, verified literature grounding, zero coinages) + 50-point pre-delivery scorecard + [`audit_physics_prose.py`](skills/physics-paper-craft/scripts/audit_physics_prose.py). |
| **`paper-figure-style`** | Auto (`/science-pub:paper-figure-style`) | **Two-Round HTML Funnel**: Round-1 grayscale architecture comparison (with anti-monotony & `D → T → R → M → B` heterogeneous chart-form gate) → Round-2 palette comparison seeded with [`default_palettes.json`](skills/paper-figure-style/references/default_palettes.json) → [`audit_figure_layout.py`](skills/paper-figure-style/scripts/audit_figure_layout.py) object/raster QA → 600 DPI export & manuscript color sync. Includes [`lab_house_c.mplstyle`](skills/paper-figure-style/references/lab_house_c.mplstyle), [`extract_palette.py`](skills/paper-figure-style/scripts/extract_palette.py), and [`build_style_gallery.py`](skills/paper-figure-style/scripts/build_style_gallery.py). |
| **`origin-ppt-ole`** | Auto (`/science-pub:origin-ppt-ole`) | Windows COM batch embedding of live, double-clickable `Origin95.Graph` OLE objects from `.opju` into `.pptx` slides via [`embed_origin_ole.py`](skills/origin-ppt-ole/scripts/embed_origin_ole.py), with WSL-to-Temp staging, clipboard polling, `win -d` fallback, ZIP ProgID verification, and 3-way visual QA. |
| **`research-talk-ppt`** | Auto (`/science-pub:research-talk-ppt`) | **One Slide, One Claim** & Ghost-Deck logic test, 6 scene presets ([`scene-presets.md`](skills/research-talk-ppt/references/scene-presets.md)), 300 DPI red-box literature evidence cropper ([`crop_pdf_evidence.py`](skills/research-talk-ppt/scripts/crop_pdf_evidence.py)), automated `.pptx` QA & backup-slide hiding ([`audit_pptx_deck.py`](skills/research-talk-ppt/scripts/audit_pptx_deck.py)), and handoff to `ppt-master`. |

### Plugin Slash Subcommands (`/science-pub:<cmd>`, Zero Context Load)

Typing `/science-pub` in Antigravity CLI or Claude Code autocompletes 10 lightweight plugin-only subcommands (`disable-model-invocation: true`, intentionally not symlinked into `~/.agents/skills/` so the `science-pub:` namespace stays intact):

`/science-pub:paper` · `/science-pub:figure` · `/science-pub:ole` · `/science-pub:talk` · `/science-pub:doc` · `/science-pub:prior-art` · `/science-pub:lint` · `/science-pub:review` · `/science-pub:rebuttal` · `/science-pub:doctor`

---

## Owned Deterministic CLIs (`bin/`)

### 1. `oa-prior-art` — Pure-Stdlib 4-Source Prior-Art Search, BibTeX Export & Verification

Zero third-party Python dependencies. Queries **OpenAlex**, **Crossref**, **arXiv**, and **NASA ADS** (essential for APS/AIP/IOP/SPIE physics classics) with automatic deduplication.

```bash
# 4-source prior-art search (2020+)
oa-prior-art --source all --search "HgCdTe avalanche photodiode excess noise" --year-from 2020 --n 6

# Authoritative DOI lookup with ready-to-paste BibTeX
oa-prior-art --doi 10.1109/t-ed.1966.15651 --bibtex

# Anti-hallucination BibTeX audit (outputs PASS / WARN / MISMATCH / NOT_FOUND)
oa-prior-art --verify-bib refs.bib --bib-report bib_audit.md
```

> **Optional NASA ADS Token**: Get a free token at [NASA ADS Settings](https://ui.adsabs.harvard.edu/user/settings/token), then either export `ADS_API_KEY` or save it to `~/.config/oa-prior-art/ads_token` (`chmod 600`). OpenAlex, Crossref, and arXiv work out of the box with no key.

### 2. `lint-manuscript` — Unified Manuscript Static Linter

Wrapper around [`Estel-lab/sci-writing-craft`](https://github.com/Estel-lab/sci-writing-craft) combining `prose_audit` (including unresolved draft-placeholder detection), **Vale** (7 STEM/APS YAML rules), and **ChkTeX**.

```bash
lint-manuscript path/to/draft.md
lint-manuscript path/to/manuscript.tex --format json
```

Set `SCI_WRITING_CRAFT_DIR` if your clone of `sci-writing-craft` is not at `~/src/sci-writing-craft`.

### 3. `audit-submission` — Cross-File Pre-Submission Package Verifier

Pure-stdlib checker for `.tex`/`.md` + `.bib` + figure directories: verifies two-way `\cite`↔`.bib` integrity, `\ref`↔`\label` (including duplicate labels), figure asset existence & raster DPI (`>=300`), repeated undefined acronyms, unresolved placeholders, optional **APS PRL word-equivalent (≤3,750) & abstract (≤600 chars) budgets (`--venue prl`)**, and **physical symbol-collision rules (`--symbol-map`)**.

```bash
audit-submission manuscript.tex --venue prl --symbol-map symbols.json --min-dpi 300
audit-submission draft.md --bib refs.bib --json
```

### 4. `sync-metrics`, `lint-talk-typ`, `rev-diff` & `pan-docx` — Single-Source Authoring & QA

- **`sync-metrics`** (`metrics.json` → `metrics.tex` / `metrics.typ` + `--verify`): single-source numeric macro binding & stale-number check across prose, captions, and slides.
- **`lint-talk-typ`**: `<0.1 s` Typst/Touying pre-flight gate catching Markdown `**bold**`, math `\ ` linebreaks, bare ASCII subscripts, broken `#image`, forbidden terms, and cropped PNG edge-bleed (`--check-crops`).
- **`rev-diff`**: pure-stdlib Word comment extractor (`rev-diff docx-comments reviewed.docx -o rr_tracker.csv` feeding `audit_rebuttal.py`) and `latexdiff` wrapper (`rev-diff tex old.tex new.tex -o diff.tex --pdf`).
- **`audit-visual`**: unified Two-Tier post-render visual QA gate (`--profile slide|doc|figure|ole`, `PyMuPDF + PIL/numpy`) catching missing glyphs, page/edge clipping, blank/OLE placeholder frames, image aspect distortion, severe text overlap, and heuristic layout suspects in `<0.5 s` (Tier 1 draft), plus `.qa_cache/` incremental page-hash diff & contact sheets (`--sheet`) for fast Tier-2 subagent review (`flash` for slides/docs, `inherit` for 600 DPI figures/OLE).
- **`pan-docx` / `audit-docx-omml` / `word2pdf`**: single-source `.tex`/`.md` → Word with `STIX Two Math` OMML injection, `<0.1 s` XML/OMML draft gate (zero Word COM), and `--qa-final` single Word COM export piped into `audit-visual`.

---

## Key Script Examples

```bash
# Figure workflow: zero-JSON Round-1 architecture or Round-2 palette HTML gallery
python3 skills/paper-figure-style/scripts/build_style_gallery.py \
  --from-dir ./fig_candidates --stage auto --out ./gallery.html

# Figure QA: run Matplotlib script and audit font floors, clipping, overlap & bar zero-origin
python3 skills/paper-figure-style/scripts/audit_figure_layout.py \
  --run-script plot_fig2.py --png fig2.png --min-font 7.0

# Physics prose QA: flag curve-recital openers, banned coinages, dense unanchored decimals
python3 skills/physics-paper-craft/scripts/audit_physics_prose.py manuscript.md

# Research talk QA: check Ghost-Deck titles, raw ASCII math, overlaps, notes & hide backup slides
python3 skills/research-talk-ppt/scripts/audit_pptx_deck.py talk.pptx --hide-backups-from 15

# Crop high-DPI (300 DPI) red-boxed figure evidence from a reference PDF
python3 skills/research-talk-ppt/scripts/crop_pdf_evidence.py paper.pdf \
  --page 3 --crop 0.08,0.10,0.92,0.52 --box 0.15,0.20,0.85,0.75 \
  --label "McIntyre (1966) IEEE TED" --out ref_fig.png
```

---

## Quick Start

### 1. Clone and Link Locally (Linux / WSL / macOS)

```bash
git clone https://github.com/Estel-lab/science-pub.git ~/src/science-pub
cd ~/src/science-pub
bash scripts/link_local.sh
```

`link_local.sh` performs:
1. Mounts the Antigravity plugin at `~/.gemini/config/plugins/science-pub`.
2. Symlinks all 5 owned skills into `~/.agents/skills/` (shared across Codex, Claude Code, Pi, and Antigravity).
3. Symlinks `bin/oa-prior-art` and `bin/lint-manuscript` into `~/.local/bin/`.

For **Claude Code** plugin namespace (`/science-pub:<skill>`), point Claude Code's plugin loader at this repository (uses `.claude-plugin/plugin.json`).

### 2. Optional Python Scientific & Presentation Packages

Core tools (`oa-prior-art`, `extract_palette.py`, `build_style_gallery.py`, `audit_physics_prose.py`) use Python standard library only. For full figure/PPT QA and publication palettes:

```bash
pip install matplotlib pymupdf python-pptx lxml pillow pyyaml \
            cmcrameri palettable tol-colors SciencePlots tueplots
```

For Windows/WSL live OriginPro OLE embedding (`origin-ppt-ole`), install `originpro` and `pywin32` in your Windows Python environment (e.g., Miniconda) with OriginPro and PowerPoint installed.

### 3. Run the Full-Stack Health Check

```bash
python3 scripts/doctor.py
# On WSL with Windows Miniconda + OriginPro COM stack:
python3 scripts/doctor.py --check-win
```

---

## Referenced Companion & External Skills

`science-pub` coordinates with external skills declared in [`dependencies.json`](dependencies.json) without duplicating their repositories:

- **Companion Repo**: [`Estel-lab/sci-writing-craft`](https://github.com/Estel-lab/sci-writing-craft) — IMRaD blueprints, APS/LaTeX linting, local textbook lookup, submission/rebuttal/review playbooks.
- **Auto-Invoked Companions**: `pptx`, `origin-publication-figures`, `academic-humanizer`, `paper-fetch`, `docx`, `llm-wiki`.
- **On-Demand Manual Companions** *(zero persistent context cost)*: `/ppt-master` (`hugohe3/ppt-master`, Route B editable `.pptx`), `/seaslides-typst-slides-skill`, `/tylina`, `/typst-science`, `/prl-paper-style`, `/journal-abbrev`, `/semanticscholar-skill`, `/figgenie-paper-diagram`, `/scientific-figure-editor`, `/academic-figure-patterns`, `/gorden-ppt-skill`.

---

## Repository Structure

```text
science-pub/
├── plugin.json                         # Antigravity plugin manifest
├── .claude-plugin/plugin.json          # Claude Code plugin manifest (/science-pub:<skill>)
├── dependencies.json                   # Referenced external/companion skills manifest
├── bin/
│   ├── oa-prior-art                    # 4-source prior-art search + BibTeX export & verifier
│   ├── lint-manuscript                 # Unified manuscript linter wrapper
│   ├── lint-talk-typ                   # Typst/Touying slide & crop edge-bleed pre-flight linter
│   ├── sync-metrics                    # Single-source metrics.json -> LaTeX/Typst macros & verifier
│   ├── rev-diff                        # Word comment -> R&R CSV extractor & latexdiff wrapper
│   ├── audit-submission                # Cross-file package, PRL word-budget & symbol-collision verifier
│   ├── pan-docx                        # Single-source .tex/.md -> Word OMML + PDF pipeline
│   ├── audit-docx-omml                 # Fast XML/OMML/table pre-flight gate
│   └── word2pdf                        # Windows Microsoft Word COM PDF exporter
├── templates/
│   ├── revtex_prl_4page.tex            # APS REVTeX 4.2 4-page PRL Letter skeleton
│   ├── ucas_article.tex                # Academic LaTeX article template
│   ├── touying_talk.typ                # Route A Typst + Touying 16:9 talk template
│   ├── modern_report.typ               # Default modern sans-serif fast Typst report/note template
│   ├── ucas_note.typ                   # Formal UCAS 2022 serif Typst derivation/report template
│   └── {ucas,academic}_reference.docx  # Native Word reference stylesheets
├── scripts/
│   ├── link_local.sh                   # Plugin, ~/.agents/skills, and ~/.local/bin linker
│   └── doctor.py                       # Full-stack health & environment verifier
└── skills/
    ├── science-pub/                        # Manual workflow router (/science-pub)
    ├── physics-paper-craft/            # 5 physics writing red lines + author voice profile + prose/rebuttal auditors
    ├── paper-figure-style/             # 2-round HTML funnel, palettes, mplstyle, layout/font-warning auditor
    ├── origin-ppt-ole/                 # Windows COM live Origin95.Graph OLE embedder
    └── research-talk-ppt/              # Route A Typst + Route B ppt-master, PDF red-box cropper, PPTX auditor
```

---

## License

Released under the [MIT License](LICENSE). Third-party skills referenced in `dependencies.json` and scientific methodology works cited in references remain under their respective licenses and copyrights.
