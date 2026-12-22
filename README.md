# `sci-kit` — Personal Academic Research Skill Bundle

Dual-harness plugin repository compatible with **Antigravity** (`plugin.json`) and **Claude Code** (`.claude-plugin/plugin.json`, enabling `/sci-kit:<skill>`), plus shared `~/.agents/skills/` symlinks for Codex/Pi.

## Owned Skills (`skills/`)
- **`sci-kit`** *(manual router `/sci-kit`)* — Single-entry index across owned skills, local CLIs, and referenced third-party skills (zero persistent context load).
- **`physics-paper-craft`** — 5 non-negotiable physics/semiconductor writing rules & 50-point audit gate.
- **`paper-figure-style`** — Two-round HTML-gated figure workflow (Round-1 grayscale architecture HTML → Round-2 palette HTML with `default_palettes.json` → `audit_figure_layout.py` → 600 DPI export & manuscript sync).
- **`origin-ppt-ole`** — Windows COM batch live `Origin95.Graph` OLE embedding into `.pptx` with ZIP ProgID check & 3-way QA.
- **`research-talk-ppt`** — One Slide One Claim, Ghost-Deck gate, 6 talk presets (`scene-presets.md`), 300 DPI red-box literature cropper (`crop_pdf_evidence.py`), and `ppt-master` handoff.

## Owned CLIs (`bin/`)
- **`oa-prior-art`** — Pure-stdlib 4-source prior-art search & `--verify-bib` verifier (OpenAlex + Crossref + arXiv + NASA ADS).
- **`lint-manuscript`** — Unified manuscript linter backed by `sci-writing-craft` (`prose_audit` + placeholder gate + Vale + ChkTeX).

## Referenced External Skills
Listed in [`dependencies.json`](dependencies.json) without copying upstream code so `npx skills` / `git pull` updates stay clean.

## Local Setup & Health Check
```bash
bash scripts/link_local.sh
python3 scripts/doctor.py --check-win
```
