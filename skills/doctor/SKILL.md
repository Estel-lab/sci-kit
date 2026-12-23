---
name: doctor
description: Run full-stack science-pub health check (manifests, symlinks, templates, CLIs, Python deps, and optional Windows COM) via scripts/doctor.py and agy plugin validate.
disable-model-invocation: true
---

# `/science-pub:doctor` — Full-Stack `science-pub` Health Check

Run the `science-pub` verification suite for `$ARGUMENTS`:

1. **Default local check** (add `--check-win` if the user asks to verify Windows Miniconda / OriginPro COM, or `--repo-only` for CI/offline checks):
   ```bash
   python3 ~/.gemini/config/plugins/science-pub/scripts/doctor.py
   ```
2. **Antigravity plugin manifest validation**:
   ```bash
   agy plugin validate ~/.gemini/config/plugins/science-pub --strict
   ```
3. Report `PASS` / `WARN` / `FAIL` totals clearly and list concrete remediation commands for any `WARN` or `FAIL` item.
