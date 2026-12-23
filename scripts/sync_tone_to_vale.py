#!/usr/bin/env python3
"""Sync Chinese academic tone rules from science-pub JSON into Vale PhysicsTerminologyZH.yml.

Keeps `references/academic_tone_rules.json` as the single source of truth so
`lint-talk-typ`, `audit_physics_prose.py`, `audit_rebuttal.py`, and Vale
(`lint-manuscript`) enforce the exact same Chinese academic tone rules without drift.

Usage:
  python3 scripts/sync_tone_to_vale.py [--out <path/to/PhysicsTerminologyZH.yml>] [--check]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RULES = REPO_ROOT / "references" / "academic_tone_rules.json"


def default_vale_target() -> Path:
    swc = Path(os.environ.get("SCI_WRITING_CRAFT_DIR", str(Path.home() / "src" / "sci-writing-craft")))
    return swc / "styles" / "SciWritingCraft" / "PhysicsTerminologyZH.yml"


def render_vale_zh_yaml(rules_path: Path = DEFAULT_RULES) -> str:
    data = json.loads(rules_path.read_text(encoding="utf-8"))
    zh_fams = [f for f in data.get("families", []) if f.get("lang") == "zh"]
    lines = [
        "# AUTO-GENERATED from science-pub/references/academic_tone_rules.json",
        "# Do not edit manually; run `python3 ~/src/science-pub/scripts/sync_tone_to_vale.py` to update.",
        "# nonword: true is required so Vale matches CJK substrings cleanly without ASCII \\b boundaries.",
        "extends: existence",
        "message: \"非学术/口语/营销或生造词 '%s'：请改为克制的物理/统计书面表述。\"",
        "level: warning",
        "nonword: true",
        "tokens:",
    ]
    for fam in zh_fams:
        lines.append(f"  # [{fam['id']}] {fam.get('label', '')}")
        # Vale compiles each token as a Go regexp; strip outer non-capturing group if present for readability
        pat = fam["pattern"]
        lines.append(f"  - '{pat}'")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sync science-pub academic_tone_rules.json to Vale PhysicsTerminologyZH.yml.")
    ap.add_argument("--rules", type=Path, default=DEFAULT_RULES, help="Path to academic_tone_rules.json")
    ap.add_argument("--out", type=Path, default=None, help="Target Vale YAML path (default: $SCI_WRITING_CRAFT_DIR/styles/SciWritingCraft/PhysicsTerminologyZH.yml)")
    ap.add_argument("--check", action="store_true", help="Exit non-zero if target differs from generated YAML without writing")
    args = ap.parse_args(argv)

    target = args.out if args.out is not None else default_vale_target()
    rendered = render_vale_zh_yaml(args.rules)

    if args.check:
        if not target.is_file() or target.read_text(encoding="utf-8") != rendered:
            print(f"[OUT-OF-SYNC] {target} differs from {args.rules}", file=sys.stderr)
            return 1
        print(f"[IN-SYNC] {target}")
        return 0

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(rendered, encoding="utf-8")
    print(f"[SYNCED] {args.rules} -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
