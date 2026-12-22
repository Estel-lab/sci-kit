# OriginPro 2027 & PowerPoint COM OLE Pitfalls and Verified Fixes

Battle-tested across WSL2 (Ubuntu) + Windows OriginPro 2027 + Microsoft PowerPoint
(`win32com.client` / `pywin32` + `originpro`).

---

## 1. OLE Clipboard & PowerPoint COM Pitfalls

| Symptom | Root Cause | Verified Fix |
| :--- | :--- | :--- |
| `PasteSpecial(DataType=10)` fails with `Clipboard is empty` after `copy -p;` | LabTalk `copy -p` copies dataset/text, NOT an OLE Graph object (`Paste()` inserts a `Type=17` TextBox). | Use `originpro`'s `gr.method_int("copy", "OLE")` or `gr.copy_page("OLE")`. |
| `op.po.CopyPage(g.name)` succeeds, but `Paste()` produces `Type=13` static EMF (`oleObj=False`) | `Application.CopyPage()` only exports an EMF picture to the clipboard—no `Embed Source` OLE stream. | Always use `GPage.copy_page("OLE")` / `gr.method_int("copy", "OLE")`, which places `Embed Source` + `Origin Copy Page` + `EMF` on the clipboard. |
| `AddOLEObject(FileName="fig.opju", Link=False)` raises COM error `-2147467259` | Origin `.opju` project files are multi-page containers, not directly instantiable as single-graph OLE servers via `AddOLEObject`. | Open `.opju` in OriginPro, copy each target graph as OLE, and paste via `slide.Shapes.PasteSpecial(DataType=10)` (`ppPasteOLEObject`), yielding `Type=7`, `ProgID="Origin95.Graph"`. |
| First `PasteSpecial(10)` fails when PowerPoint launches before Origin | PowerPoint COM initializes clipboard monitors ahead of OriginPro, causing race contention. | Always call `op.open(local_opju)` **before** `win32com.client.DispatchEx("PowerPoint.Application")`. |
| One specific graph in an `.opju` persistently returns `gr.method_int("copy", "OLE") == 0` even after deleting layers | Stale internal window/page state flag stored in that specific graph page inside the `.opju`. | Run LabTalk `win -a <name>; win -d <dup>;` to duplicate into a fresh live window, copy OLE from `<dup>` (returns `1`), then close `<dup>` with `win -c <dup>;`. |
| `PasteSpecial(10)` intermittently fails on multi-layer graphs | Multi-layer OLE serialization takes >0.5 s; fixed `sleep(0.5)` fires before `Embed Source` lands on clipboard. | Empty clipboard with `win32clipboard.EmptyClipboard()`, then poll `EnumClipboardFormats` until `"Embed Source"` or `"Origin Copy Page"` is present (up to 6 s), then pause `0.4–0.6 s`. |
| `pres.Close()` raises `Presentation.Close : Failed.` (`-2147467259`) | PowerPoint is still flushing embedded OLE streams to disk right after `pres.Save()`. | Save after each slide (`pres.Save()`), sleep `0.6 s` after final save, and retry `pres.Close()` once after `0.8 s` on COM busy error. |
| Slow or locked saves on `\\wsl.localhost\...` paths | OriginPro and PowerPoint COM perform random-access temp locking poorly over WSL2 9p network mounts. | Copy input `.opju` and `.pptx` to `C:\Users\<user>\AppData\Local\Temp\...`, run all COM ops locally, then `shutil.copy2` the finished `.pptx` back to WSL. |
| Overlaid PowerPoint textboxes disappear behind pasted OLE object | Newly pasted OLE shape lands on top of the Z-order stack. | Pass `"zorder": "back"` (calls `ole_sh.ZOrder(1)` `msoSendToBack`) whenever the slide overlays native PPT textboxes on top of the figure. |

---

## 2. OriginPro 2027 LabTalk Styling Pitfalls

| Symptom | Root Cause | Verified Fix |
| :--- | :--- | :--- |
| Ticks point outward when setting `layer.x.ticks=2` | In OriginPro 2027 LabTalk, `0=None`, **`1=Inward`**, **`2=Outward`**, `3=Both`. | For 4-sided inward ticks: `layer.x.showAxes=3; layer.y.showAxes=3; layer.x.ticks=1; layer.y.ticks=1; layer.x.minorTicks=1; layer.y.minorTicks=1;`. |
| Bold labels containing parentheses like `(F=1.10)` get truncated or lose `)` | Origin LabTalk escape `\b(...)` terminates at the very first `)` character! | Never wrap text in `\b(...)`. Use `lab = l.add_label(rich(s))`, `lab.set_int("fontbold", 1)`, and `l.lt_exec(f"{lab.name}.bold=1;")`. |
| Right y-axis title (`label -yr "..."`) is invisible on dual-y overlay layers | `YR` label created via `label -yr` often stays hidden or clipped on `layer.y.showAxes=2` overlay layers. | Remove `YR` and add an explicit editable rotated Origin label: `yr = l.add_label(rich(title))`, `rotate=90`, positioned at `x1 = x1_r + (dx_ref / panel_width) * (x1_r - x0_r)` (`dx_ref ≈ 27` for 1-digit ticks, `33–37` for 4-digit ticks like `1.04`). |
| Compact inset bottom x-ticks collide with curves in main plot, or inward ticks hit inset text | Inward ticks on tiny inset boxes leave too little inner margin. | Keep insets opaque white (`layer.color=color(255,255,255)`), 4-sided closed box, **outward** major ticks (`ticks=2; minorTicks=0;`), and verify vertical clearance from main plot curves via Pairwise QA. |
| Multi-layer graph `page.width`/`page.height` resets to default `10.72 × 7.60 in` | `page.keepaspect` locks aspect ratio or template overrides dimensions. | Execute `page.unit=1; page.keepaspect=0; page.width=...; page.height=...;` AND always read back actual `g.get_float("width")/600.0` and `g.get_float("height")/600.0` to compute exact layer scale factors `sx, sy`. |

---

## 3. Verification Checklist (Definition of Done for Stage 5)

1. **ZIP Binary Audit**: Open every output `.pptx` with `zipfile.ZipFile` and
   assert `len(ole_bins) == expected_count` (`ppt/embeddings/oleObject*.bin`).
2. **Slide XML Audit**: Confirm every embedded shape has `Type == 7`
   (`msoEmbeddedOLEObject`) and `OLEFormat.ProgID` starts with `Origin`
   (typically `Origin95.Graph` or `Origin50.Graph`).
3. **Visual Slide Export QA**: Export modified slides via PowerPoint COM
   `slide.Export(path, "PNG", 1600, 900)` and inspect via a read-only subagent:
   - Real crisp vector plot preview (never a generic Origin icon);
   - Exact framing inside placeholder box (no stretched aspect ratio);
   - Zero collisions with slide titles, cards, borders, or captions.
