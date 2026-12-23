---
name: ole
description: Batch-embed live double-clickable OriginPro (Origin95.Graph) OLE objects from .opju into .pptx on Windows/WSL via origin-ppt-ole.
disable-model-invocation: true
---

# `/science-pub:ole` — Live OriginPro OLE Embedding for PowerPoint

Load and strictly follow [`skills/origin-ppt-ole/SKILL.md`](../origin-ppt-ole/SKILL.md) (also linked at `~/.agents/skills/origin-ppt-ole/SKILL.md`) to handle the user's request (`$ARGUMENTS`).

## Execution Checklist

1. Read `../origin-ppt-ole/SKILL.md` before running Windows COM automation.
2. Validate the job manifest first (WSL/Linux safe):
   ```bash
   python3 ~/.agents/skills/origin-ppt-ole/scripts/embed_origin_ole.py --validate-only --config <ole_embed_jobs.json>
   ```
3. Run live Windows COM embedding via `winpy` (stages `.opju`/`.pptx` to Windows Temp, launches OriginPro before PowerPoint, polls clipboard, handles `win -d` recovery).
4. Audit the resulting `.pptx` for intact `Origin95.Graph` ProgIDs and run scripted OLE visual triage (`audit-visual --profile ole --sheet` + 1 `inherit` read-only subagent sweep):
   ```bash
   python3 ~/.agents/skills/origin-ppt-ole/scripts/embed_origin_ole.py --audit-pptx <deck.pptx>
   python3 ~/.agents/skills/origin-ppt-ole/scripts/embed_origin_ole.py --audit-qa-dir <qa_dir> [--ref <ref_pngs>]
   ```
