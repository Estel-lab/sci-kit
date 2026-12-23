---
name: talk
description: Plan, build, or audit academic talks via research-talk-ppt (default Route A Typst + Touying; explicit Route B editable .pptx via /ppt-master).
disable-model-invocation: true
---

# `/science-pub:talk` — Research Talk Architecture & Dual-Route Rendering

Load and strictly follow [`skills/research-talk-ppt/SKILL.md`](../research-talk-ppt/SKILL.md) (also linked at `~/.agents/skills/research-talk-ppt/SKILL.md`) to handle the user's request (`$ARGUMENTS`).

## Execution Checklist

1. Read `../research-talk-ppt/SKILL.md` and select the matching preset from `../research-talk-ppt/references/scene-presets.md`.
2. Enforce One Slide One Claim, Ghost-Deck action-title test, fidelity-first anti-fabrication gates, and 300 DPI red-box literature cropping (`crop_pdf_evidence.py`) when citing external figures.
3. Choose the rendering route:
   - **Default Route A (`Typst + Touying`)**: Start from `templates/touying_talk.typ` (optionally invoking `/seaslides-typst-slides-skill` or `/tylina` for visual polish) and compile through `lint-talk-typ talk.typ --root . --strict --compile talk.pdf` (auto Tier-1 `audit-visual`, zero draft LLM vision; add `--qa-sheet qa_final/` + 1 `flash` read-only subagent sweep at final delivery).
   - **Explicit Route B (editable `.pptx` / OriginPro OLE only)**: Hand off to `/ppt-master`, audit with `audit_pptx_deck.py` + `audit-visual --profile slide --sheet`, and use `/science-pub:ole` for live Origin graphs.
