---
name: figure
description: Design, restyle, or audit publication figures via paper-figure-style Two-Round HTML Funnel (Round-1 grayscale architecture -> Round-2 palette -> 600 DPI QA).
disable-model-invocation: true
---

# `/science-pub:figure` — Two-Round HTML Publication Figure Funnel

Load and strictly follow [`skills/paper-figure-style/SKILL.md`](../paper-figure-style/SKILL.md) (also linked at `~/.agents/skills/paper-figure-style/SKILL.md`) to handle the user's request (`$ARGUMENTS`).

## Execution Checklist

1. Read `../paper-figure-style/SKILL.md` before writing plot code or proposing palettes.
2. Follow the Two-Round HTML Funnel:
   - **Round 1 (Grayscale Architecture)**: Compare `>=2` heterogeneous chart-form / GridSpec layouts via `build_style_gallery.py --stage architecture`.
   - **Round 2 (Palette & CVD/Grayscale QA)**: Seed candidates with `default_palettes.json` / `extract_palette.py` and render `build_style_gallery.py --stage palette`.
3. Run deterministic layout QA (Round-1/2 candidates skip LLM vision; Stage 3 final delivery adds `--sheet qa_final/` + 1 `inherit` read-only subagent sweep):
   ```bash
   python3 ~/.agents/skills/paper-figure-style/scripts/audit_figure_layout.py --run-script <plot.py> --png <out.png> --min-font 7.0 [--sheet qa_final/]
   ```
4. Export final 600 DPI/vector assets and synchronize manuscript/caption color wording. Hand off native `.opju` rebuilds to `origin-publication-figures` or live PowerPoint OLE embedding to `/science-pub:ole`.
