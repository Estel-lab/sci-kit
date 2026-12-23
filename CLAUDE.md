@NOTES.md

# `science-pub` Repo Conventions

- External or companion skills belong in `dependencies.json`; keep `skills/` limited to skills owned by this repository.
- Run `bash scripts/link_local.sh` after adding or renaming any owned skill or `bin/` CLI (also wires `.githooks/pre-commit`).
- Resolve optional machine-specific tooling via `SCI_WRITING_CRAFT_DIR`, `WIN_PYTHON`, and `ADS_API_KEY` / `~/.config/oa-prior-art/ads_token`.
