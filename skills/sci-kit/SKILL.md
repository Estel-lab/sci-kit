---
name: sci-kit
description: Personal academic workflow router (`/sci-kit`) mapping writing, figures, OriginPro/OLE, research talks, and prior-art/BibTeX verification across owned and referenced skills.
disable-model-invocation: true
---

# `sci-kit` — Personal Academic Workflow Router

Use this single entry point whenever you want to locate or dispatch the right
academic skill or CLI without memorizing individual names.

## Owned Bundle Skills (`~/src/sci-kit/skills/`)

| Task | Skill (Antigravity / Claude Code) | Role |
| :--- | :--- | :--- |
| **Physics argument & 5 red-line gate** | `physics-paper-craft` (`/sci-kit:physics-paper-craft`) | Causal Results, intuition-first concepts, zero coinages/non-physics terms, zero figure-number redundancy, 50-point pre-delivery scorecard |
| **Paper figures (Architecture → Palette HTML → Sync)** | `paper-figure-style` (`/sci-kit:paper-figure-style`) | Round-1 grayscale architecture HTML → Round-2 palette HTML (`default_palettes.json`) → `audit_figure_layout.py` → 600 DPI export & manuscript color sync |
| **Live OriginPro OLE in PowerPoint** | `origin-ppt-ole` (`/sci-kit:origin-ppt-ole`) | Windows COM batch `Origin95.Graph` OLE embedding + ZIP ProgID check + 3-way QA |
| **Research talk architecture & presets** | `research-talk-ppt` (`/sci-kit:research-talk-ppt`) | One Slide One Claim, Ghost-Deck test, 6 talk presets (`scene-presets.md`), `crop_pdf_evidence.py` 300 DPI red-box crops → handoff to `ppt-master` |

## Local Deterministic CLIs (`~/src/sci-kit/bin/` → `~/.local/bin/`)

- **4-source prior-art, BibTeX export & `.bib` verification**:
  - `oa-prior-art --source all --search "..." --year-from 2020 --n 6` (OpenAlex + Crossref + arXiv + NASA ADS)
  - `oa-prior-art --doi <doi> --bibtex` (authoritative DOI lookup & ready-to-paste BibTeX)
  - `oa-prior-art --verify-bib refs.bib --bib-report bib_audit.md` (anti-hallucination BibTeX audit)
- **Unified manuscript & physics-craft lint**:
  - `lint-manuscript <draft.md|tex>` (`prose_audit` + placeholder gate + Vale + ChkTeX)
  - `python3 ~/.agents/skills/physics-paper-craft/scripts/audit_physics_prose.py <draft.md>`
- **Full-stack bundle health check**:
  - `python3 ~/src/sci-kit/scripts/doctor.py --check-win`

## Referenced Companion & Third-Party Skills (Not Copied; Upstream-Updatable)

### Auto-Invoked Companions
- **`sci-writing-craft`** (`~/src/sci-writing-craft`) — Primary manuscript engineering (IMRaD, APS/LaTeX, 5-book MinerU lookup, submission/rebuttal/review playbooks).
- **`academic-humanizer`** — Final English voice polish & AI-tell removal.
- **`docx`** — Word `.docx` formatting, OMML equations, tracked changes.
- **`origin-publication-figures`** — Native OriginPro `.opju` reconstruction & 2027 LabTalk rules.
- **`ppt-master`** (v8.0.0) — Editable PPTX rendering (native DrawingML + OMML).
- **`pptx`** — Existing `.pptx` text extraction, surgical XML edits, schema QA.
- **`llm-wiki`** / **`paper-fetch`** — Local research vault lookup & legal PDF retrieval chain.

### Manual On-Demand Tools (Zero Persistent Context Load — Invoke by Typing `/name`)
- `/prl-paper-style` — 200-paper official PRL Letter style, phrasebook & `prl.mplstyle`.
- `/journal-abbrev` — ISO 4 / MEDLINE journal abbreviation & `.bib` standardization.
- `/semanticscholar-skill` — Semantic Scholar citation traversal & author h-index.
- `/figgenie-paper-diagram` — Non-data SVG architecture / mechanism diagrams.
- `/scientific-figure-editor` — Deep multi-panel pruning reference (`references/composition.md`).
- `/academic-figure-patterns` — Deep chart-form pattern library (`docs/CLAIM_TO_PATTERN.md`, `patterns/`).
- `/gorden-ppt-skill` — 21 built-in Chinese PPT templates or fixed-template text swap.

## Quick Dispatch Rule

When the user invokes `/sci-kit <task>`:
1. Pick the minimal 1–2 skills/CLIs above that own the task.
2. Read the selected skill's `SKILL.md` (or tell the user the exact `/manual-skill` name if a manual skill is needed) and execute directly without loading unrelated skills.
