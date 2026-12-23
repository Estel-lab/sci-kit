---
name: doctor
description: Run full-stack sci-kit health check (manifests, symlinks, templates, CLIs, Python deps, and optional Windows COM) via scripts/doctor.py and agy plugin validate.
disable-model-invocation: true
---

# `/sci-kit:doctor` — Full-Stack `sci-kit` Health Check

Run the `sci-kit` verification suite for `$ARGUMENTS`:

1. **Default local check** (add `--check-win` if the user asks to verify Windows Miniconda / OriginPro COM, or `--repo-only` for CI/offline checks):
   ```bash
   python3 ~/.gemini/config/plugins/sci-kit/scripts/doctor.py
   ```
2. **Antigravity plugin manifest validation**:
   ```bash
   agy plugin validate ~/.gemini/config/plugins/sci-kit --strict
   ```
3. Report `PASS` / `WARN` / `FAIL` totals clearly and list concrete remediation commands for any `WARN` or `FAIL` item.
