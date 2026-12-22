# Project notes
_Last updated: 2026-12-22_

## Status
`sci-kit` v1.0.0 is published publicly at `https://github.com/Estel-lab/sci-kit` (`main` @ `2f23cce`, MIT License, English + Simplified Chinese READMEs). It bundles 5 owned skills (`sci-kit` router, `physics-paper-craft`, `paper-figure-style`, `origin-ppt-ole`, `research-talk-ppt`) and 2 local CLIs (`bin/oa-prior-art`, `bin/lint-manuscript`), with `scripts/doctor.py --check-win` passing 31/31 checks.

## Decisions
- 2026-12-22: Dual-harness manifest (`plugin.json` for Antigravity + `.claude-plugin/plugin.json` for Claude Code `/sci-kit:<skill>`) plus `~/.agents/skills/` symlinks via `scripts/link_local.sh`, because Antigravity forbids `:` in `SKILL.md` names while Claude Code auto-namespaces plugin skills.
- 2026-12-22: Declare all 15 companion/third-party skills in `dependencies.json` instead of vendoring them, so upstream `npx skills` / `git pull` updates stay intact and low-frequency skills stay at zero persistent context load (`disable-model-invocation: true`).
- 2026-12-22: Split figure styling (`paper-figure-style`) from Windows COM OriginPro OLE (`origin-ppt-ole`) and keep native `.opju` rules in `origin-publication-figures`, avoiding monolithic cross-platform skill bloat.
- 2026-12-22: Enforce Two-Round HTML Funnel in `paper-figure-style` (Round-1 grayscale architecture with `>=2` heterogeneous chart-form combinations -> Round-2 palette seeded with `default_palettes.json`) and deterministic auditors (`audit_figure_layout.py`, `audit_physics_prose.py`, `audit_pptx_deck.py`, `oa-prior-art --verify-bib`).

## Gotchas
- Keep all tracked files free of hardcoded user paths (`/home/<user>`, `/mnt/c/Users/<user>`) and API tokens; use `SCI_WRITING_CRAFT_DIR`, `WIN_PYTHON`, `ADS_API_KEY`, or `~/.config/oa-prior-art/ads_token` (`chmod 600`).
- Matplotlib `ax.get_xticklabels()` / `get_yticklabels()` can return visible off-range ghost ticks; always filter ticks against active `xlim`/`ylim` in `audit_figure_layout.py`.
- OpenAlex rejects `filter=publication_year:>=YYYY`; use `from_publication_date:YYYY-01-01` in `bin/oa-prior-art`.
- On WSL, `origin-ppt-ole` COM automation must stage `.opju`/`.pptx` from `\\wsl.localhost\...` to local Windows Temp and launch OriginPro before PowerPoint COM to avoid clipboard lock contention.

## Next
- [ ] Run `python3 scripts/doctor.py` (or `--check-win` on WSL+Windows) before committing any skill, manifest, or CLI change.
- [ ] Optionally absorb a CSV R&R revision tracker + Creator!=Critic review gate into companion repo `sci-writing-craft`.
