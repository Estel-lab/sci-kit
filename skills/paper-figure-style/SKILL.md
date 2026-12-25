---
name: paper-figure-style
description: >-
  科研数据图设计、构图重构、配色选型与终图审计主工作流 (scientific paper figures,
  architecture, palette, 600 DPI export). Enforces a mandatory two-round HTML
  funnel—never skip straight to final figures: (1) Round-1 grayscale
  architecture HTML (SPEC-first chart-form diversity, panel pruning, Rougier
  GridSpec); (2) Round-2 palette HTML on the locked architecture (hex
  extraction + CVD/grayscale/semantic audit); (3) 600 DPI/vector exports +
  `audit_figure_layout.py` + manuscript/caption color sync. Hands off native
  `.opju` rebuild to `origin-publication-figures` and live PowerPoint Origin OLE
  to `origin-ppt-ole`.
---

# Paper Figure Architecture, Styling & Manuscript Sync

End-to-end, **two-round HTML-gated pipeline** for publication-grade scientific
data figures. **Architecture always precedes color**: lock the panel structure,
chart form, and reading order in neutral grayscale first (**Round-1 HTML**),
then iterate palettes on that locked architecture (**Round-2 HTML**), then
export print-ready finals and synchronize manuscript wording.

Every stage can be entered standalone when an earlier gate is already locked
(e.g., jump straight to Stage 2 if panel architecture is frozen). Before
writing code or rendering any gallery, briefly state the **3–5 line `science-pub`
execution path & rationale** (entry stage, Round-1/Round-2 gates, WSL Python
runtime, and user sign-off checkpoints).

---

## Entry Routing

| User Intent | Start At | Key Script / Reference |
| :--- | :--- | :--- |
| "帮我重新设计这几张图 / 构图太乱 / 面板怎么删并排布" | **Stage 1 (Round-1 HTML)** | `references/advanced-layout-rougier.md`, `scripts/build_style_gallery.py --stage architecture` |
| "按这几篇论文风格改配色 / 用截图三主色配互补色" | **Stage 2 (Round-2 HTML)** | `scripts/extract_palette.py`, `scripts/build_style_gallery.py --stage palette` |
| "整篇文章的 Fig 配色有点乱，帮我梳理合理性" | **Stage 2b** | `references/style-presets-and-semantics.md` (Orthogonal Semantic Audit) |
| "接受架构 X + 配色 Y，更新终稿图、Word 和图注" | **Stage 3** | 600 DPI + PDF/SVG export → `lint-manuscript --forbid-colors` → `.docx` rebuild |
| "画机制图 / 架构图 / 流程图 / 原创矢量示意图 (SVG)" | **Vector Schematic Route** | `~/src/science-pub/references/vector-schematic-workflow.md`, `vector-schematic-style-rules.md`, `~/src/science-pub/scripts/audit_svg_schematic.py` |

## Deep Companion References (On-Demand Lookup)

Core rules from both companion skills are already baked into Stage 1–2 below;
open their deeper reference libraries only when a figure needs them:
- **Chart-form selection & per-sample evidence**:
  `~/.agents/skills/academic-figure-patterns/docs/CLAIM_TO_PATTERN.md`,
  `docs/FORM_LADDER.md`, `docs/ANTI_PATTERNS.md`, and `patterns/`.
- **PRL multi-panel evidence roles (`D→T→R→M→B`)**:
  `~/.agents/skills/prl-paper-style/references/figure-atlas.md`.
- **Complex multi-panel pruning & anti-template layout**:
  `~/.agents/skills/scientific-figure-editor/references/composition.md` and
  `references/handoff.md`.
- **Advanced Matplotlib layout & typography (Rougier)**:
  [`references/advanced-layout-rougier.md`](references/advanced-layout-rougier.md).

## WSL ↔ Windows Python Runtime Pointer

- **Pure-stdlib scripts** (`extract_palette.py`, `build_style_gallery.py`, `lint-manuscript`, `lint-talk-typ`): run with WSL `python3`.
- **Plotting, PIL cropping, figure layout auditing & `.docx` generation** (`matplotlib`, `numpy`, `PIL`, `python-docx`, `audit_figure_layout.py`): run directly with WSL `~/miniconda3/bin/python3` (faster, native Linux paths/symlinks, zero UNC translation). Note: in restricted sandboxes `~/miniconda3` and `~/.agents/skills/` may be hidden from shell `ls` even though `read_file` sees them—invoke `~/miniconda3/bin/python3` directly outside the sandbox instead of falling back to Windows `python.exe`.
- **Windows Python (`winpy` / `python.exe`)**: reserve strictly for Windows COM automation (`origin-ppt-ole`, `origin-publication-figures`, `word2pdf`).

---

## Mandatory Rule Precedence (Applied Across All Stages)

1. **Tier 1 — Scientific Integrity (never violate)**:
   - Bars start at 0 (use dot+interval or difference plots for narrow ranges).
   - Define every uncertainty band/error bar (`SD` / `SEM` / `95% CI`, sample size `N`).
   - Compute every annotation directly from plotted data — zero hand-typed numbers, zero fabricated curves, zero guessing values from a PDF.
   - Preserve failure cases, negative results, and essential controls (compress degenerate controls into narrow strips instead of hiding them or giving them equal giant panels).
2. **Tier 2 — Design Defaults**:
   - Design at final journal physical width from line 1 (`85–89 mm` single-col, `170–183 mm` double-col; printed text `≥ 6 pt`, APS `≥ 7.5 pt`).
   - Zero `plt.title()` inside print figures; no explanatory sentences inside panels (`≤ 6` words, no verbs); zero decorative cards, shadows, gradients, badges, or 3D effects.
3. **Tier 3 — Taste / House Style**: apply only after Tiers 1–2 pass.

---

## Stage 1 — Architecture & Form Design → Round-1 HTML Comparison

### 1a. Read Prose & Data First (SPEC-First + Panel Pruning)
1. **Verify manuscript–figure alignment**: Map each figure to its Results
   paragraphs and caption. Verify every panel's letter, axes, units,
   normalization denominator, and condition before proposing cuts.
2. **Write the 4-question SPEC per panel** (absorbed from `academic-figure-patterns`):
   - **Claim**: What one falsifiable takeaway should the reader get with the caption covered?
   - **Comparison**: What against what? (No comparison object → cut or merge.)
   - **Encoding**: Simplest honest chart form (consult `academic-figure-patterns/docs/CLAIM_TO_PATTERN.md` & `FORM_LADDER.md` if per-sample/complex).
   - **Counterfactual**: What would the panel look like if the claim were false?
3. **Anti-monotony & form-diversity gate (clarity over gimmicks)**:
   - **Per-sample / 2D data first**: When raw per-sample arrays, distributions,
     or 2D field grids exist, evaluate a higher information layer before
     defaulting to summary-only mean lines (`FORM_LADDER.md`) — but enforce the
     numerical load-bearing & counterfactual test (keep a crisp 1D line plot
     whenever continuous 1D physics like $M(V)$ or $F(M)$ is the clearest
     encoding; never add showy radar charts or decorative contours).
   - **Heterogeneous panel roles (`D → T → R → M → B`)**: Assign each panel an
     explicit evidence role (`figure-atlas.md`) so adjacent panels with
     different jobs naturally use distinct forms rather than repeating plain
     line plots:
     - *Regime / phase boundary* → 2D phase map / `pcolormesh` + contour (`TwoSlopeNorm`)
     - *Non-Gaussian / tail suppression* → log-y ECDF / exceedance curve + ridge/violin distribution
     - *Counterfactual / surrogate test* → difference plot against zero line or paired diagonal cloud
     - *Mechanism / factor breakdown* → waterfall, dumbbell, or stacked budget bar
     - *Multi-metric trade-off* → Pareto frontier scatter + direction arrow
     - *Summary / degenerate control* → compressed narrow strip or compact last panel
4. **Prune & organize reading order** (absorbed from `scientific-figure-editor`):
   - Ask per panel: *"Which inference step breaks if we remove it?"* Classify each
     panel as `Keep` / `Merge` / `Compress` / `Move to SI` / `Drop from candidate`.
   - Define the reading hierarchy (1st glance primary contrast → 2nd step
     mechanism/verification → boundary/limit) and allocate unequal area
     proportionally (equal area only for equal-weight comparisons).
   - Apply `references/advanced-layout-rougier.md` (`GridSpec` explicit spacer
     tracks, flush `aspect=1` ratios, `ConnectionPatch` side-strip zooms,
     white-halo direct callouts, crossing-curve white overpasses).

### 1b. Render 2–3 Distinct Architectures & Present Round-1 HTML
- Build **2–3 genuinely distinct architecture candidates** on the same paper
  width and same real dataset — each must change at least one reasoning path
  **and at least 2 candidates must differ in chart-form / information-layer
  combination** (never 3 horizontal/vertical rearrangements of the same line
  plots; e.g., *Candidate A: clean 1D baseline* vs *Candidate B: 2D phase map +
  distribution/difference heterogeneous mix* vs *Candidate C: mechanism
  schematic + paired cloud + compressed control strip*).
- **Render Round-1 candidates in neutral monochrome/grayscale placeholder ink**
  (e.g., `#111111`, `#555555`, `#999999`, plus distinct linestyles/markers) so
  color never biases layout evaluation.
- Render into an isolated preview folder (`candidates_arch/`) and build the
  **Round-1 Architecture HTML Gallery** with `reading_path`, `area_allocation`,
  `pros`, and `cons` per candidate:
  ```bash
  python3 ~/.agents/skills/paper-figure-style/scripts/build_style_gallery.py \
      --stage architecture --config arch_gallery.json --out candidates_arch/index.html
  ```
- Deliver a clickable **`file://wsl.localhost/<Distro>/...`** link and name
  your recommendation + trade-offs.
- **Tier-1 QA rule (Zero intermediate LLM vision)**: Run `audit_figure_layout.py`
  on Round-1 candidate scripts/PNGs to block font/clipping/glyph bugs
  mechanically, then let the user visually compare candidates directly in the
  browser HTML gallery (do **not** spend LLM vision turns inspecting every
  intermediate Round-1 PNG unless the script flags `FAIL`).
- **⛔ BLOCKING GATE 1**: Wait for the user to approve or revise the locked
  architecture before moving to Stage 2 palette exploration.

---

## Stage 2 — Palette Extraction, Semantic Audit → Round-2 HTML Comparison

### 2a. Extract Exact Palettes & Run Mechanical CVD/Grayscale Audit
- From reference PDFs: delegate bulk PDF visual inspection to a read-only
  subagent to extract a **Shared House Style** (palette, frame/ticks, labels,
  curve weights).
- From a reference plot screenshot: **never eyeball hex codes** — extract exact
  stroke RGBs and mechanically audit every candidate palette for **CIELAB ΔE**,
  **Protanopia/Deuteranopia/Tritanopia (CVD)**, **grayscale `|ΔL*|`**, and
  **WCAG contrast vs white**:
  ```bash
  python3 ~/.agents/skills/paper-figure-style/scripts/extract_palette.py --image ref.png --top 8
  python3 ~/.agents/skills/paper-figure-style/scripts/extract_palette.py --audit "#606060,#1B83FE,#FB4E48,#8B46C8"
  ```

### 2b. Whole-Paper Orthogonal Semantic Audit & Round-2 Palette HTML
- Enforce one paper-wide encoding table (`references/style-presets-and-semantics.md`):
  core primaries lead every 2–3 curve panel; never reuse one color for both a
  *device/condition category* and an *anomaly/threshold highlight* in the same
  figure; in multi-row × multi-column matrices, color by column so columns match
  summary panels 1-to-1.
- **Always seed Round-2 with the 2 built-in default candidates** from
  [`references/default_palettes.json`](references/default_palettes.json)
  (unless the user explicitly excludes them):
  1. **`origin_arch_a`** — `#606060`, `#1B83FE`, `#FB4E48`, `#8B46C8` (vivid Origin 3-primary + Architecture A);
  2. **`lab_classic_quartet`** — `#262626`, `#386CB0`, `#C83232`, `#2D8A68`, `#8A6B9E` (muted OL/IPT/TED print classic);
  plus 1–2 paper-specific or reference-extracted candidate variants as needed.
- Apply **3–4 palette candidates onto the exact Stage-1 locked architecture**
  (geometry frozen; only color/linestyle/marker hierarchy varies) into
  `candidates_palette/`, then build the **Round-2 Palette HTML Gallery** (with
  click-to-copy hex swatches + 1-click Grayscale Print Preview):
  ```bash
  python3 ~/.agents/skills/paper-figure-style/scripts/build_style_gallery.py \
      --stage palette --config palette_gallery.json --out candidates_palette/index.html
  ```
- Deliver a clickable **`file://wsl.localhost/<Distro>/...`** link (same Tier-1
  rule: rely on `extract_palette.py --audit` + `audit_figure_layout.py` + user
  browser review; skip LLM vision on intermediate Round-2 candidates unless a
  script reports `FAIL`).
- **⛔ BLOCKING GATE 2**: Wait for the user to lock the final palette before
  overwriting production figures or manuscripts.

---

## Stage 3 — Final Publication Exports & Manuscript Synchronization

1. **Back up first**: Copy previous `final/` figures and `.md`/`.docx`
   manuscripts into `backups_pre_<tag>/`.
2. **Export finals at exact print width**: Save 600 DPI PNG + vector PDF
   (`pdf.fonttype=42`) + vector SVG (`svg.fonttype="none"`) + combined PDF proof.
3. **Zero-stale-color & venue-aware manuscript sync**:
   - Run deterministic color-wording lint across every `.md` manuscript and
     caption file (0 errors required before rebuilding `.docx`):
     ```bash
     lint-manuscript <manuscript.md> --forbid-colors "orange,purple,teal,dash-dot,橙,青,紫,灰虚线" --fail-on-error
     ```
   - Match caption style to venue: Physics/Device journals (SST, JEM, IEEE TED,
     PRL, APL, IPT) describe plotted content and define symbols concisely; ML
     venues lead with a 1-sentence takeaway.
   - Update color wording verbatim without altering any number or citation;
     rebuild `.docx` and verify XML integrity.
4. **Mechanical Layout, Alignment & PDF Geometry Gates + Tier-2 Visual QA**:
   - Run the object-level/raster layout gate, multi-panel `1.5 pt` alignment check (`require_matplotlib_panel_alignment()` / manifest CLI), vector PDF collision & effective text-size gates (catches sub/superscript size drops, stroked-line crossings, and non-selectable text), and generate the Tier-2 incremental contact sheet:
     ```bash
     ~/miniconda3/bin/python3 ~/.agents/skills/paper-figure-style/scripts/audit_figure_layout.py --run-script plot_fig1.py --venue aps
     ~/miniconda3/bin/python3 ~/.agents/skills/paper-figure-style/scripts/audit_figure_layout.py --png final/Fig*.png --expected-dpi 600 --sheet qa_final/
     ~/miniconda3/bin/python3 ~/src/science-pub/scripts/audit_panel_alignment.py <alignment_manifest.json>
     ~/miniconda3/bin/python3 ~/src/science-pub/scripts/audit_figure_collisions.py final/Fig1.pdf --json-out qa_final/Fig1.collisions.json
     ~/miniconda3/bin/python3 ~/src/science-pub/scripts/audit_pdf_text.py final/Fig1.pdf
     # For any hand-built SVG schematic panel:
     python3 ~/src/science-pub/scripts/audit_svg_schematic.py final/schematic.svg
     ```
   - Then dispatch **1 `inherit` read-only subagent** to sweep
     `qa_final/contact_sheet_*.png` (1 fast pass even when scripts are green)
     and zoom in ONLY on `qa_final/suspects/*.png` for Unicode glyphs,
     curve-to-legend occlusion, dual-y alignment, and tight crops.

---

## Stage 4 — Downstream Handoffs

- **To `origin-publication-figures`** (native OriginPro `.opju` rebuild): emit
  the 5-item handoff contract per figure — (1) Claim & scope, (2) Data source,
  units & uncertainty definitions, (3) Final physical size & relative panel
  areas, (4) Old→new panel mapping & caption changes, (5) Grayscale/print
  acceptance criteria.
- **To `origin-ppt-ole`**: once `.opju` passes pairwise QA, hand off for live
  double-clickable `Origin95.Graph` OLE embedding into `.pptx`.

---

## Bundled Files

- `scripts/audit_figure_layout.py` — Object-level Matplotlib (`--run-script`)
  and raster PNG (`--png`) mechanical layout gate (font floor, canvas/edge
  clipping, text/legend overlap, bar zero-origin).
- `scripts/extract_palette.py` — Pure-stdlib PNG exact hex extractor + HSL
  complement generator + `--audit` CVD/grayscale/WCAG check.
- `scripts/build_style_gallery.py` — Offline zero-CDN 3-mode interactive HTML
  gallery supporting **Round-1 Architecture (`--stage architecture`)**,
  **Round-2 Palette (`--stage palette`)**, zero-JSON `--from-dir <candidates/>`
  auto-discovery (auto-attaching `default_palettes.json` swatches), and 1-click
  Grayscale Print Preview.
- `references/lab_house_c.mplstyle` — Ready-to-use Matplotlib stylesheet for
  Candidate C (4-sided inward ticks, zero gridlines, Arial, editable vector
  fonts, `origin_arch_a` cycle).
- `references/advanced-layout-rougier.md` — Millimeter sizing, asymmetric
  `GridSpec`, `ScaledTranslation` panel tags, `TwoSlopeNorm`, Monte Carlo
  `rasterized=True` / `LineCollection`, `symlog`/`logit`, white-halo callouts,
  and local `rougier-2021` `book_lookup.py` pointers.
- `references/default_palettes.json` — Machine-readable JSON for the 2 default
  Round-2 palette candidates (`origin_arch_a` and `lab_classic_quartet`) +
  Candidate C frame chrome spec.
- `references/style-presets-and-semantics.md` — Lab House Style preset,
  Architecture A semantic color matrix, and academic colorblind-safe palettes.
- `references/ecosystem-and-absorbed-rules.md` — Mapping of absorbed rules and
  curated GitHub figure QA tooling.
- Shared `~/src/science-pub/` schematic & PDF QA suite (shared with `research-talk-ppt`):
  `references/vector-schematic-style-rules.md`, `references/vector-schematic-workflow.md`,
  `scripts/audit_svg_schematic.py`, `scripts/audit_panel_alignment.py`,
  `scripts/audit_figure_collisions.py`, `scripts/audit_pdf_text.py`.
