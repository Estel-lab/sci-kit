---
name: origin-ppt-ole
description: >-
  Batch-embed live double-clickable OriginPro (`Origin95.Graph`) OLE objects
  from `.opju` projects into PowerPoint (`.pptx`) decks on Windows/WSL via COM,
  with clipboard polling, `win -d` recovery, ZIP ProgID verification, and 3-way
  visual QA. Use when inserting or auditing editable Origin OLE figures inside
  PowerPoint slides. For building `.opju` figures use
  `origin-publication-figures`; for general slide creation use `ppt-master`.
---

# Live OriginPro OLE Embedding for PowerPoint

Turnkey Windows COM workflow for embedding **live, double-clickable
`Origin95.Graph` OLE objects** from OriginPro (`.opju`) into PowerPoint
(`.pptx`) slides, plus ZIP-level ProgID verification and PowerPoint slide PNG
export for 3-way visual QA (`Python/Reference ↔ Native Origin ↔ PowerPoint OLE`).

## Primary Command

- **Validate config, audit an existing `.pptx`, or run scripted OLE visual triage (pure WSL `python3`, no COM)**:
  ```bash
  python3 ~/.agents/skills/origin-ppt-ole/scripts/embed_origin_ole.py --validate-only --config ole_embed_jobs.json
  python3 ~/.agents/skills/origin-ppt-ole/scripts/embed_origin_ole.py --audit-pptx deck.pptx
  python3 ~/.agents/skills/origin-ppt-ole/scripts/embed_origin_ole.py --audit-qa-dir qa_ole/ [--ref ref/Fig*.png]
  ```
- **Run live Windows OriginPro → PowerPoint COM embedding (via `winpy`)**:
  ```bash
  winpy ~/.agents/skills/origin-ppt-ole/scripts/embed_origin_ole.py --config ole_embed_jobs.json
  ```
  *(Equivalent raw Windows command: `/mnt/c/Users/<user>/miniconda3/python.exe '\\wsl.localhost\<Distro>\home\<user>\.agents\skills\origin-ppt-ole\scripts\embed_origin_ole.py' --config ole_embed_jobs.json < /dev/null`.)*

## Mandatory Reliability Rules (Baked Into `embed_origin_ole.py`)

Consult [`references/ole-pitfalls-and-fixes.md`](references/ole-pitfalls-and-fixes.md)
before debugging any COM, clipboard, or Origin window failure:

1. **Stage locally on Windows Temp**: Copy `.opju` and `.pptx` from WSL
   (`\\wsl.localhost\...`) into `C:\Users\<user>\AppData\Local\Temp\...`
   before opening in OriginPro / PowerPoint COM, then copy finished `.pptx` back.
2. **Open Origin BEFORE PowerPoint COM**: Prevents Windows clipboard lock
   contention on the first `PasteSpecial`.
3. **True OLE copy, never static EMF**: Use `gr.method_int("copy", "OLE")` (or
   `gr.copy_page("OLE")`), never `copy -p` or `op.po.CopyPage()` (which only
   copies a static EMF image).
4. **Clear + poll Windows clipboard**: Empty clipboard via `win32clipboard`,
   then poll until `"Embed Source"` or `"Origin Copy Page"` appears before
   calling `slide.Shapes.PasteSpecial(DataType=10)` (`ppPasteOLEObject`).
5. **Automatic `win -d` duplicate-window fallback**: If a graph returns
   `ret == 0` on `copy("OLE")` due to stale internal page state, automatically
   run `win -a <name>; win -d <dup>;`, copy OLE from `<dup>`, and close `<dup>`.
6. **Flush & verify**: Call `pres.Save()` after each slide and pause `0.6 s`
   before `pres.Close()`.

## Acceptance Gate (Required Before Declaring Done)

1. **Back up** original `.pptx` before replacing static figure placeholders.
2. **ZIP ProgID audit** (`--audit-pptx`): Confirm exact expected count of
   `ppt/embeddings/oleObject*.bin` files and `progId="Origin95.Graph"` (or
   `Origin50.Graph`) — zero fallback static pictures.
3. **Tier-2 Scripted OLE Triage + Contact-Sheet Visual QA** (`--export-qa-dir` → `--audit-qa-dir`):
   Export PowerPoint slide PNGs once at final delivery, then run
   `embed_origin_ole.py --audit-qa-dir <dir> [--ref <ref_pngs>]` (calls
   `audit-visual --profile ole --sheet` to mechanically detect empty frames,
   generic Origin placeholder icons, low resolution, and 3-way similarity diff,
   generating side-by-side contact sheets with `.qa_cache/` incremental diff).
   Dispatch **1 `inherit` read-only subagent** to sweep `contact_sheet_*.png`
   and zoom into `suspects/` only if flagged.

## Bundled Files

- `scripts/embed_origin_ole.py` — Multi-OPJU → multi-PPTX live Origin OLE
  embedder with `--validate-only`, `--audit-pptx`, and `--export-qa-dir`.
- `references/ole-pitfalls-and-fixes.md` — Verified OriginPro 2027 & PowerPoint
  COM OLE troubleshooting playbook.
