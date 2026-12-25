---
name: research-talk-ppt
description: >-
  科研汇报、组会、开题/答辩与期刊创新性评审 PPT 架构与渲染工作流 (research talk,
  academic presentation, paper-to-slides, publishability defense). Enforces
  action titles, Ghost-Deck logic test, visual-first low-density exhibits
  (physical schematics + zoomed panels + original-paper red-box evidence crops),
  hidden backup slides, and source-traced speaker notes. Defaults to Route A
  (`Typst + Touying` + `lint-talk-typ` pre-check, optional Tylina polish) for
  fast drafts and PDF talks; hands off to Route B (`/ppt-master`, `pptx`,
  `origin-ppt-ole`) only when editable `.pptx` or live OriginPro OLE is
  explicitly requested.
---

# Research Talk PPT

Academic presentation **architecture, fidelity, and handoff layer**. Defaults to
**Route A (`Typst + Touying`)** for fast drafts and PDF talks; escalates to
**Route B (`/ppt-master` + `pptx` + `origin-ppt-ole`)** only when editable
`.pptx` or live OriginPro OLE is explicitly requested.

## Companion Boundaries & Reference Pointers

- **Scientific argument & terminology**: `physics-paper-craft` (causal Results logic, physics-native terms, criterion-based conclusions).
- **Talk presets & archetypes**: read [`references/scene-presets.md`](references/scene-presets.md) (`storyline-publishability`, `cross-disciplinary`, `outline-and-ole-pack`, `lab-meeting`, `journal-club`, `conference-defense`) and [`references/talk-patterns.md`](references/talk-patterns.md) when classifying a talk.
- **Route B (`.pptx`), aesthetic checklist & Codex briefs**: read [`references/route-b-and-codex.md`](references/route-b-and-codex.md) before entering `/ppt-master`, auditing Stargazer+Tufte visual discipline, or invoking `codex-critic` (`plan` / `evidence`).
- **Revision audit, companion readability & SVG/leak gates**: read [`references/revision-audit.md`](references/revision-audit.md) when auditing or revising an existing talk/handout (causal motivation, symbol & evolution-curve completeness, four-surface numeric/formula/visual–verbal parity, two-stage backup, stdlib SVG hygiene, and `pdftotext` stale-number zero-leak gate).
- **Original vector schematics (mechanism / architecture / pipeline SVGs)**: read `~/src/science-pub/references/vector-schematic-style-rules.md` and `~/src/science-pub/references/vector-schematic-workflow.md`, and run `~/src/science-pub/scripts/audit_svg_schematic.py` before embedding any original `.svg` into slides or companion handouts.
- **Low-level `.pptx` / figures / OLE**: `pptx`, `paper-figure-style`, `origin-publication-figures`, `origin-ppt-ole`, or manual `/gorden-ppt-skill` (fixed Chinese template shell).

---

## Step 0 — Brief the User (3–5 Lines Before Authoring)

State: (1) talk preset and render route (**Route A `Typst + Touying` default** vs. **Route B `/ppt-master`**); (2) visual exhibit plan (schematics, zoomed panels, verified literature crops); (3) verification gates — Ghost-Deck approval (+ `codex-critic plan` in `agy`), gated compile `lint-talk-typ talk.typ --root . --strict --compile talk.pdf` (auto `<0.5 s` Tier-1 `audit-visual --profile slide`, zero draft LLM vision), Tier-2 final `--qa-sheet` sweep via a **`flash` read-only subagent**, and `codex-critic evidence` before final handoff.

---

## Step 1 — Classify Talk & Calibrate Audience

Pick a preset from [`references/scene-presets.md`](references/scene-presets.md) and align two axes:
1. **Format**: Conference (5–15 min, ~1 slide/min), Lab Meeting (15–30 min, decision-driven), Journal Club (15–25 min, critical reading), or Thesis/Proposal Defense (30–45 min, full framing + prior-art contrast).
2. **Audience**: Domain specialists (standard notation, dense quantitative exhibits) vs. cross-disciplinary / undergraduate audiences (pure physical schematics first, plain-Chinese main labels with parenthetical symbols such as `超额噪声因子 (F)`, mechanism before exact law).

---

## Step 2 — Gather Verified Assets (Fidelity Gate)

Every number, error bar, curve, and citation must trace to a verified source:
1. **Original quantitative figures**: Use exact 600 DPI PNG, vector PDF/SVG, or `.opju` exports. Adapt dense 2-column journal figures deterministically (slide-sized crop or source re-render with larger labels) rather than shrinking illegible figures or redrawing data with image generators.
2. **Literature red-box evidence crops**: Extract authentic 300 DPI PDF excerpts with:
   ```bash
   python3 ~/.agents/skills/research-talk-ppt/scripts/crop_pdf_evidence.py \
       --pdf paper.pdf --page 3 --crop 0.08,0.12,0.92,0.55 \
       --red-box 0.12,0.28,0.88,0.46 --label "Author et al., APL 2024" \
       -o assets/prior_art_p3.png
   ```
3. **OriginPro OLE slots**: Insert the exact matched 600 DPI PNG placeholder and record slide index + `.opju` graph name in `ole_slots.json`.
4. **Original vector schematics (mandatory Nature-wireframe discipline)**: Before authoring any original `.svg` mechanism, architecture, or outline diagram, read `~/src/science-pub/references/vector-schematic-style-rules.md`. Draw on `#FFFFFF` with dark ink text, pale grey/outline for existing parts, **at most 1 primary accent for new components** (red only for errors/bottlenecks), concise labels (box name + at most 1 short line), real physical cross-sections/curves or cyclic agent loops instead of rounded multi-color SaaS cards or pill badges, and live `Noto Sans CJK SC` `<text>`. Pass `python3 ~/src/science-pub/scripts/audit_svg_schematic.py <schematic.svg>` before embedding.

---

## Step 3 — Blueprint, Ghost-Deck & One-Claim Gate

Draft `talk_blueprint.md` covering every main and backup slide, verifying all 5 completion criteria before writing slide code:
1. **Assertion-Evidence & Mayer Redundancy Discipline (`一页一事`)**: Every slide pairs **(a) One Falsifiable Action Title** carrying the *So What* (e.g., `Uniform-Field Control Rules Out Local Threshold Drift as the Cause of Low F`, never bare labels like `Results` or `Method`) with **(b) One Primary Visual Carrier** (1 figure, 1 comparison table, or 1 unified evidence wall) and minimal scannable labels. Split immediately if a title joins two claims with `;`/`；` or packs 2 unrelated tables/mechanisms. Strip internal production metadata (`P4 终稿`, `600 DPI`, `原创物理图`, `paper-fetch`) from on-slide leads and captions so dense prose never competes with visual exhibits (*Slideument*).
2. **Ghost-Deck ABT + QTCC Logic Test**: Read main-slide Action Titles alone from Slide 1 to the closing takeaway slide; they must form an unbroken `And (Context) → But (Gap/Tension) → Decisive Test & Causal Exclusion → Therefore (Physical Criterion)` chain with zero chronological or administrative detours.
3. **Backup Shielding Gate**: Move exhaustive multi-paper detail tables, manuscript section-map tables, internal multi-paper roadmaps, journal-tier/referee tables, and deep numerical convergence checks into hidden `Backup B1..BK` slides after `#show: appendix` (indexed quietly at the bottom of the closing slide) so the main deck stays pure science.
4. **Academic Register & Stargazer+Tufte Discipline**: Enforce restrained journal-grade prose for both internal and external decks, borderless `#FFFFFF` interior, Booktabs three-line tables, and native multi-weight CJK fonts (`Noto Sans CJK SC` on Linux, zero font-fallback warnings; full 7-rule visual checklist in [`references/route-b-and-codex.md`](references/route-b-and-codex.md)).
5. **Slide ≠ Handout — Verbal Bridges in Speaker Notes + `codex-critic plan`**: Keep cross-slide transitions off-screen; structure every slide's `#speaker-note[...]` as `承上过渡` → `核心口播 (So What)` → `启下钩子` → `Source` provenance (and export a synchronized standalone `*_Speaker_Script.md` or separate companion handout when detailed self-study text is needed). In `agy`, run `codex-critic plan` on the frozen blueprint (template in [`references/route-b-and-codex.md`](references/route-b-and-codex.md)) and resolve blocking findings before Step 4.

---

## Step 4 — Render & Verify

### Route A — Default First: `Typst + Touying` (+ optional Tylina polish)

Start from `~/src/science-pub/templates/touying_talk.typ` (`@preview/touying:0.6.1`, logo-free `themes.stargazer`, Tufte interior helpers, `backup-slide` after `#show: appendix`). Load companion skills on demand: `/seaslides-typst-slides-skill`, `/typst-science`, `/tylina`.

1. **Two-Tier Gated Compile** (`lint-talk-typ` enforces `academic_tone_rules.json`, `TYP-LATEX-IN-MATH`, `TYP-MULTI-TABLE`, `TYP-COMPOUND-TITLE`, stderr font-warning blocking under `--strict`, and auto Tier-1 `audit-visual --profile slide`):
   ```bash
   # Tier 1 — Draft iterations (<0.5 s total, zero LLM visual QA):
   lint-talk-typ talk.typ --root . --strict --compile talk.pdf

   # Tier 2 — Final delivery (cleans stale sheets, .qa_cache/ diff, 2x2 contact sheet + red-box suspects):
   lint-talk-typ talk.typ --root . --strict --compile talk.pdf --qa-sheet qa_final/
   ```
   - **Unavailable-gate rule**: If `lint-talk-typ` is missing or broken (e.g., unmounted symlink inside a sandbox), report the missing gate explicitly and run any repo-local presentation guardrail (`scripts/check_presentation.py` if present) rather than skipping silently.
   - **Strict post-compile QA ordering**: Dispatch the **1 `flash` read-only subagent** strictly **after** all `.svg`/`.typ` edits and the final `typst compile` complete (never concurrently with pending figure rebuilds); sweep `qa_final/contact_sheet_*.png` (or compiled pages) and zoom into `qa_final/suspects/*.png` if any, verifying both geometric layout and vector-schematic visual discipline (white-canvas wireframe, single accent, no SaaS card/pill-badge clutter), while keeping full-deck page PNGs out of main context.
2. **Codex Evidence Audit (`agy`-only)**: Before final handoff of major review/defense decks, run `codex-critic evidence` using the template in [`references/route-b-and-codex.md`](references/route-b-and-codex.md), report the report path and verdict verbatim, and reconcile each finding with evidence.
3. **Stop here for PDF projection**. If editable `.pptx` / Origin OLE is required later, freeze the validated storyline and hand off once to **Route B** (never rely on `typ2pptx` for complex display equations).

### Route B — Explicit Editable `.pptx` Handoff

Triggered **only** when editable `.pptx`, PowerPoint animations, live `Origin95.Graph` OLE, or `/ppt-master` is explicitly requested. Follow the full handoff checklist and `audit_pptx_deck.py` + Tier-2 `audit-visual` completion gate in [`references/route-b-and-codex.md`](references/route-b-and-codex.md).
