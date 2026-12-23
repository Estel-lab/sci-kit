# Project notes
_Last updated: 2026-12-23_

## Status
`sci-kit` (`main`) bundles 5 core owned skills (`sci-kit` router, `physics-paper-craft`, `paper-figure-style`, `origin-ppt-ole`, `research-talk-ppt`), 10 zero-context-load plugin slash subcommands (`/sci-kit:paper`, `figure`, `ole`, `talk`, `doc`, `prior-art`, `lint`, `review`, `rebuttal`, `doctor`), 9 local CLIs (`bin/oa-prior-art`, `bin/lint-manuscript`, `bin/lint-talk-typ`, `bin/sync-metrics`, `bin/rev-diff`, `bin/pan-docx`, `bin/audit-docx-omml`, `bin/word2pdf`, `bin/audit-submission`), and 6 templates (`templates/ucas_reference.docx`, `templates/academic_reference.docx`, `templates/ucas_article.tex`, `templates/revtex_prl_4page.tex`, `templates/ucas_note.typ`, `templates/touying_talk.typ`), with `scripts/doctor.py` and `tests/test_sci_kit.py` passing cleanly.

## Decisions
- 2026-12-22: Dual-harness manifest (`plugin.json` for Antigravity + `.claude-plugin/plugin.json` for Claude Code `/sci-kit:<skill>`) plus `~/.agents/skills/` symlinks via `scripts/link_local.sh`, because Antigravity forbids `:` in `SKILL.md` names while Claude Code auto-namespaces plugin skills.
- 2026-12-22: Declare all 18 companion/third-party skills in `dependencies.json` instead of vendoring them, so upstream `npx skills` / `git pull` updates stay intact and low-frequency skills stay at zero persistent context load (`disable-model-invocation: true`).
- 2026-12-22: Split figure styling (`paper-figure-style`) from Windows COM OriginPro OLE (`origin-ppt-ole`) and keep native `.opju` rules in `origin-publication-figures`, avoiding monolithic cross-platform skill bloat.
- 2026-12-22: Enforce Two-Round HTML Funnel in `paper-figure-style` (Round-1 grayscale architecture with `>=2` heterogeneous chart-form combinations -> Round-2 palette seeded with `default_palettes.json`) and deterministic auditors (`audit_figure_layout.py`, `audit_physics_prose.py`, `audit_pptx_deck.py`, `audit_docx_omml.py`, `oa-prior-art --verify-bib`).
- 2026-12-22: Adopt 3-track single-source document pipeline (never `PDF -> DOCX`): `.tex` for journal/SM (`pan-docx --pdf` with WSL `latexmk` / Windows TeX Live fallback), `.typ` (`typst` + `templates/ucas_note.typ`) for fast PDF-only notes, and `.md` + `pan-docx --preset ucas` for editable Word review; inject `STIX Two Math` via post-processing because Pandoc 3.x strips `<m:mathPr>` from `--reference-doc`.
- 2026-12-22: Adopt Route-A-first dual-route talk authoring in `research-talk-ppt`: default to `Typst + Touying` (`templates/touying_talk.typ`, optional Tylina visual polish) for talks/drafts/PDFs; set `ppt-master` to `disable-model-invocation: true` so Route B (`ppt-master` v8 -> `audit_pptx_deck.py` -> `origin-ppt-ole`) triggers only on explicit `.pptx` / Origin OLE / `/ppt-master` requests.
- 2026-12-22: Add 10 plugin-only `disable-model-invocation: true` slash subcommands (`paper`, `figure`, `ole`, `talk`, `doc`, `prior-art`, `lint`, `review`, `rebuttal`, `doctor`) excluded from `~/.agents/skills/` symlinks so Antigravity CLI and Claude Code autocomplete `/sci-kit:<cmd>` without losing Codex/Pi shared skill compatibility.
- 2026-12-23: Absorb high-ROI deterministic gates & workflows inspired by ARS without heavy YAML state machines: retraction & arXiv-to-published-DOI checks in `bin/oa-prior-art`, cross-file `bin/audit-submission`, opt-in `--check-uncited` in `audit_physics_prose.py`, CSV R&R tracker + `audit_rebuttal.py` (`/sci-kit:rebuttal`), multi-perspective + `codex-critic` `/sci-kit:review`, and `3W` scan + L3 claim-to-source faithfulness check in `/sci-kit:prior-art`.

## Gotchas
- Keep all tracked files free of hardcoded user paths (`/home/<user>`, `/mnt/c/Users/<user>`) and API tokens; use `SCI_WRITING_CRAFT_DIR`, `WIN_PYTHON`, `ADS_API_KEY`, or `~/.config/oa-prior-art/ads_token` (`chmod 600`).
- Matplotlib `ax.get_xticklabels()` / `get_yticklabels()` can return visible off-range ghost ticks; always filter ticks against active `xlim`/`ylim` in `audit_figure_layout.py`.
- OpenAlex rejects `filter=publication_year:>=YYYY`; use `from_publication_date:YYYY-01-01` in `bin/oa-prior-art`.
- On WSL, `origin-ppt-ole` COM automation must stage `.opju`/`.pptx` from `\\wsl.localhost\...` to local Windows Temp and launch OriginPro before PowerPoint COM to avoid clipboard lock contention.
- Pandoc 3.x drops `<m:mathPr>` from `--reference-doc` when writing `word/settings.xml`; `bin/pan-docx` re-injects `<m:mathFont m:val="STIX Two Math"/>` in post-processing.
- When building `.docx` via `latex2mathml + MML2OMML.XSL`, always import `skills/physics-paper-craft/scripts/omml_helper.py` (guards `\\ ` in `cases`, blocks `\underbrace`, rewrites nested `(...(...))^{-1}` -> `\left[...\right]^{-1}`).
- Antigravity deduplicates skills by realpath with `~/.agents/skills/` taking precedence over `~/.gemini/config/plugins/`; never symlink `/sci-kit:<cmd>` subcommands into `~/.agents/skills/` or their `sci-kit:` namespace disappears (enforced by `scripts/link_local.sh` and `scripts/doctor.py`).
- Standard 300 DPI PNG `pHYs` chunks round to `11811 px/m` (`299.9994 DPI`); `bin/audit-submission` compares against `min_dpi - 0.5` to avoid false-positive `FIG-LOW-DPI` warnings.
- Non-COM plotting, PIL cropping, and figure/prose audits (`audit_figure_layout.py`, `extract_palette.py`, Matplotlib) should run with WSL `~/miniconda3/bin/python3` rather than Windows `python.exe` (Windows UNC paths do not traverse Linux symlinks under `~/.agents/skills/`); reserve Windows `python.exe` strictly for COM automation (`origin-ppt-ole`, `origin-publication-figures`, `word2pdf`).
- Before compiling Typst/Touying slides, run `bin/lint-talk-typ <talk.typ> [--root .] [--check-crops ...]` to catch Markdown `**bold**`, math `\ ` linebreaks, bare ASCII subscripts, missing images, and crop edge-bleed in `<0.1 s`.

## Next
- [ ] Run `python3 scripts/doctor.py` (or `--check-win` on WSL+Windows) before committing any skill, manifest, or CLI change.
- [ ] Restart/open a new `agy` session (or `agy server restart`) to verify `/sci-kit` autocompletes all 10 `/sci-kit:<cmd>` entries cleanly without `/academic-research-skills:*`.
