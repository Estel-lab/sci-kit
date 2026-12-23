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

Academic presentation **architecture, fidelity, and handoff layer**. This skill
controls *what goes on every slide, why it is there, and how evidence is
verified* — defaulting to **Route A (`Typst + Touying`)** for fast drafts and
PDF talks, and delegating to **Route B (`/ppt-master` + `pptx` +
`origin-ppt-ole`)** only when editable `.pptx` or live OriginPro OLE is needed.

## Boundary With Companion Skills

| Layer | Owning Skill | Role |
| :--- | :--- | :--- |
| **Scientific argument & terminology** | `physics-paper-craft` | Causal Results logic, intuition-first concepts, physics-native terms, zero coinages, criterion-based conclusions |
| **Talk architecture & evidence gate** | **`research-talk-ppt` (this skill)** | Talk pacing, action titles, Ghost-Deck test, PDF red-box evidence crops, low-density exhibit layout, hidden backup slides, traceable speaker notes |
| **Fast draft / PDF talk (Default First)** | **Typst + Touying (+ Tylina)** | **Default route** for any talk/PPT unless editable `.pptx` or Origin OLE is explicitly requested: millisecond compilation, lowest token cost, publication-grade math (`~/src/science-pub/templates/touying_talk.typ`) |
| **Visual authoring & native OMML PPTX** | `/ppt-master` (manual / Route B handoff) | Native DrawingML layout, clean SVG-to-PPTX compilation, native editable Office Math (LaTeX/`mhchem`), themes, animations — invoked only on explicit editable `.pptx` / Origin OLE / `/ppt-master` requests |
| **Low-level inspect / surgical edit** | `pptx` | Text extraction, OOXML patching, schema `validate.py`, post-edit visual QA |
| **Figure palette & live Origin OLE** | `paper-figure-style` / `origin-publication-figures` / `origin-ppt-ole` | Publication figure restyling, `.opju` rebuild, live double-clickable `Origin95.Graph` OLE embedding |
| **Chinese template shell** | `/gorden-ppt-skill` (manual only) | Filling 21 built-in Chinese decks or an institution's fixed `.pptx` template without touching layout |

---

## Step 0 — Brief the User on Path & Rationale (Before Designing Slides)

Before generating assets or writing slides, give the user a concise **3–5 line execution roadmap**:
1. **Preset & render route**: talk preset (`scene-presets.md`) and Route A (`Typst + Touying` default) vs. Route B (`/ppt-master` editable `.pptx` / `origin-ppt-ole`).
2. **Visual & persuasion design**: how the deck balances physical schematics, zoomed data panels, and authentic literature/benchmark crops (low-text visual-first discipline).
3. **Gates & checkpoints**: Ghost-Deck title approval (**+ Codex independent `plan` review** when running in `agy`), gated compile **`lint-talk-typ talk.typ --root . --strict --compile talk.pdf`** (enforcing shared `references/academic_tone_rules.json` regex tone families, `TYP-MULTI-TABLE`, `TYP-COMPOUND-TITLE`, plus automatic `<0.5 s` Tier-1 `audit-visual --profile slide` with **zero LLM visual QA during drafts**), Tier-2 final contact-sheet sweep (`--qa-sheet qa_final/` via **`flash` read-only subagent**), and **Codex independent `evidence` review** before final handoff.

---

## Step 1 — Classify the Talk & Audience

Before writing any slide content, select a concrete preset from
[`references/scene-presets.md`](references/scene-presets.md) (`storyline-publishability`,
`cross-disciplinary`, `outline-and-ole-pack`, `lab-meeting`, `journal-club`, or
`conference-defense`) and consult [`references/talk-patterns.md`](references/talk-patterns.md)
for archetype details. Identify two axes:

1. **Talk Type**:
   - **Conference Talk** (5–15 min, ~1 slide/min, razor-sharp spine)
   - **Lab / Group Meeting** (15–30 min, decision/progress-driven, fast iteration)
   - **Journal Club** (15–25 min, critical reading: problem → method → decisive figure → limits)
   - **Thesis / Proposal Defense** (30–45 min, full framing + prior-art contrast + milestones)
2. **Audience Calibration**:
   - **Domain specialists**: standard field notation, fast entry to open physical question, denser quantitative exhibits allowed.
   - **Cross-disciplinary / undergraduate / broad physics audience** (dual-layer progressive mode):
     - Build intuition with **pure physical schematics** (energy bands, distributions, limiting cases) — never forced everyday-life analogies.
     - Use **plain-Chinese physical main labels with concise parenthetical symbols** (e.g., `超额噪声因子 (F)`), keeping native PowerPoint superscripts/subscripts or native OMML equations.
     - Introduce a mechanism visually first, then anchor the exact quantitative law.

---

## Step 2 — Gather Verified Assets (Fidelity-First Gate)

Never fabricate a number, citation, error bar, or curve. Collect and verify all
slide evidence before authoring:

1. **Original quantitative figures only (medium-adapted when needed)**: Locate
   the exact 600 DPI PNG, vector PDF/SVG, or `.opju` source figure. Never ask an
   image generator to redraw quantitative axes, data points, or experimental
   curves. If a dense multi-panel 2-column journal figure is unreadable at
   projection distance, **adapt the medium deterministically** (export a
   slide-sized panel crop or re-render from source data with larger labels —
   Rougier Rule 3) rather than shrinking a tiny figure onto a slide.
2. **Literature red-box evidence crops** (to prove prior art or novelty): Crop
   authentic excerpts/figures from source PDFs at 300 DPI with crisp red
   highlight boxes using the bundled script:
   ```bash
   python3 ~/.agents/skills/research-talk-ppt/scripts/crop_pdf_evidence.py \
       --pdf paper.pdf --page 3 --crop 0.08,0.12,0.92,0.55 \
       --red-box 0.12,0.28,0.88,0.46 --label "Author et al., APL 2024" \
       -o assets/prior_art_p3.png
   ```
   (Inspect rendered page images when quoting equations from external PDFs so
   Symbol-font glyphs such as $\gamma$ are never misread.)
3. **OriginPro OLE slots**: If specific figures will later be replaced with
   live double-clickable `Origin95.Graph` OLE objects, insert the exact matched
   600 DPI PNG as a geometry placeholder and list its slide index + target
   `.opju` graph name in `ole_slots.json` for post-processing.

---

## Step 3 — Draft the Talk Blueprint & Run the Ghost-Deck Test

Produce a compact `talk_blueprint.md` covering every main slide and backup
slide:

1. **One Slide, One Claim (Golden Rule #1 — 一页一事 / 一页一结论)**:
   - Every slide proves **one** falsifiable claim or performs **one** job. If a
     slide carries two independent takeaways (e.g., fabrication setup + high-field
     anomaly), **split it into two slides immediately** rather than cramming.
   - Multi-tile evidence (e.g., a 4–5 paper red-box evidence wall or comparison
     table) is valid **only when every tile converges on the single claim stated
     in that slide's title**. (`outline-and-ole-pack` and `BACKUP SLIDE` may hold
     denser reference metadata, still strictly 1 figure or 1 Q&A topic per slide.)
2. **Action Titles (mandatory on every content slide)**:
   - State the physical takeaway, causal exclusion, or decision — never a bare
     topic label (`结果`, `Method`, `Performance`).
   - *Weak*: `Gain Distribution Results`
   - *Strong*: `Uniform-Field Control Rules Out Local Threshold Drift as the Cause of Low F`
3. **Ghost-Deck Logic Test + Mandatory One-Claim Blueprint Audit (blocking gate)**:
   - Every blueprint entry MUST state **(a) Single Core Claim** and **(b) Single Primary Visual Carrier** (1 figure, 1 comparison table, or 1 unified evidence wall). Reject immediately if a slide's title uses a semicolon (`；`/`;`) joining two independent claims, or packs 2 unrelated tables/mechanisms.
   - Read **only** the ordered list of main-slide titles from Slide 1 to the
     final takeaway slide, hiding all body text and figures.
   - If a listener cannot reconstruct the full logical arc (Motivation → Gap →
     Decisive Test → Mechanism → Criterion), rewrite the titles before
     rendering a single slide.
   - **Codex Independent Stage Review (`codex-critic` — Milestone 1: `plan`, agy-only)**:
     When running in Antigravity (`agy`) — never recursively inside Codex (`CODEX_THREAD_ID` / `CRITIC_RUNNING` must be unset) — run a read-only Codex review on the frozen `talk_blueprint.md` / Ghost-Deck **before writing any slide code**:
     ```bash
     bash "$HOME/.gemini/config/skills/codex-critic/scripts/review.sh" plan <<'BRIEF'
     <Deck goal, audience, target journal, and exact absolute paths to talk_blueprint.md + source data/manuscript>
     Verify strictly: (1) One Slide, One Claim (flag any compound titles, dual tables, or dual mechanisms);
     (2) Causal storyline gaps, overclaimed causality, or strongest referee counter-example;
     (3) Zero informal/colloquial/marketing wording (same restrained academic register for internal & external talks).
     BRIEF
     ```
     Present the Codex report path and original verdict (`通过 / 需修改 / 阻断 / 证据不足`) to the user and resolve blocking items before moving to Step 4.
4. **Anti-AI-Slop Academic Discipline (`Stargazer` Beamer Frame + Tufte Interior — Hard Aesthetic Gate)**:
   Academic physics/engineering talks must look like a senior physicist's university
   Beamer / invited seminar talk (**logo-free `themes.stargazer`** outer navigation &
   title frame + **Tufte / Assertion-Evidence** borderless white interior; or
   `themes.simple` when a pure-white zero-banner canvas is requested), **never** a
   generated SaaS web dashboard. Enforce these 7 hard bans & defaults:
   - **Ban SaaS rounded cards & colored left-border stripes**: Never wrap routine text
     or bullets in `radius` + shaded background + `3–4 pt` colored left accent bars,
     and never stack card-in-card containers (do not abuse `stargazer`'s `_tblock`
     box for ordinary prose). Place prose directly on `#FFFFFF` and separate columns
     with **whitespace** or a single **`0.6 pt` hairline rule** (`#D8DDE3`).
   - **Ban 4-up KPI stat boxes & marketing cover chrome**: Use Stargazer's clean
     university `#title-slide()` (or minimalist typographic cover) with zero KPI
     dashboard tiles, zero decorative pills, and zero hardcoded third-party logos
     (`header-right: none` unless the user specifies their own institution logo).
   - **Ban image outer frames (`fig-box` chrome)**: Scientific plots already have axes
     and crisp white margins; place them borderless directly on `#FFFFFF` with a quiet
     `8.4–9 pt` muted caption underneath.
   - **Ban pill badges & middle-dot breadcrumbs**: Never stamp filled `[PART 1 · ...]`
     pills or `A · B · C` metadata strings inside slide bodies. Let Stargazer's top
     section bar (`= Section`) and Action Title banner (`== Title`) handle navigation
     cleanly.
   - **Booktabs three-line tables only**: Never use solid dark/colored table header
     fills or alternating zebra shading. Use `1.1 pt` top/bottom rules + `0.5 pt`
     header midrule, bold header text, and at most one ultra-light tint (`#F4F8FD`)
     on our paper's comparison row.
   - **Single accent color + ink restraint**: Inherit the paper's locked primary blue
     for Stargazer's `primary` accent and keep interior chrome to pure ink (`#111111`),
     muted gray (`#5A626A`), and hairline gray (`#D8DDE3`), reserving red strictly for
     key anomalies/warnings. Let the data figures carry the color.
   - **Strict One-Slide-One-Claim & breathing rhythm**: Never pack two independent
     tables (e.g., Weaknesses + Journal Tiers), two separate mechanisms, or an
     executive brief + duplicate figure roadmap onto one slide — **split into two
     crisp single-claim slides**. Use Stargazer's auto progressive outline
     (`= Section`) between major parts and offload Q&A defenses / algebraic details
     to **Hidden Backup Slides** (`Backup B1..BK`) after `#show: appendix`.
5. **Traceable Speaker Notes**:
   - Every visible number, threshold, or cited claim on a slide must list its
     exact provenance in that slide's Speaker Notes (e.g., `Source: Fig. 3b,
     results/summary.csv; Ref: Smith et al., IEEE TED 2023`).
6. **Criterion-Based Closing Slide**:
   - End on a substantive **Key Takeaways / Physical Criteria** slide (stays on
     screen during Q&A), never an empty `Thank You` slide.

---

## Step 4 — Render (`Typst + Touying` Default First OR `ppt-master` Final PPTX) & Verify

**Default-Route Rule (Route A First)**: Whenever the user asks to make a talk /
presentation / PPT without explicitly requiring an editable `.pptx`, PowerPoint
animations, or live `Origin95.Graph` OLE, **always default to Route A
(`Typst + Touying`) first** to produce a fast, crisp PDF draft at ~70% lower
token cost. Only escalate to **Route B (`/ppt-master`)** when the user
explicitly requests an editable `.pptx`, Origin OLE embedding, or confirms a
frozen Route A draft for final `.pptx` rendering.

### Route A — Default First: Fast Draft & PDF Talk (`Typst + Touying` + optional Tylina polish)

Default route for **general research talks, lab/group meetings, derivation-heavy
seminars, and rapid storyline drafts** (saves ~70% tokens vs SVG-to-PPTX and
compiles in ~0.2 s):

1. Start from `~/src/science-pub/templates/touying_talk.typ` (`@preview/touying:0.6.1`,
   logo-free `themes.stargazer` HKUST-GZ/Beamer academic frame with top section nav,
   gradient Action Title bar, auto progressive outlines, 4-cell footer + progress bar,
   and Tufte borderless anti-AI-slop interior: `exhibit`, `note-col`, `top-rule-col`,
   `lit-item`, Booktabs tables, `speaker-note`, and `backup-slide` after `#show: appendix`). For multi-slide
   generation or advanced Touying layouts, load companion skills on demand:
   `/seaslides-typst-slides-skill` (Quick Mode on existing theme, or Full Mode),
   `/typst-science` (source-faithful physics notation & units), and `/tylina`
   (when coediting/previewing inside the Tylina desktop/web editor).
2. **Zero Informal Register Exemption (对内对外同文风) + Two-Tier Gated Compile**: Both external talks and internal advisor/group review decks MUST use restrained journal-grade academic prose (no business slang, marketing hype, or colloquial metaphors — enforced automatically by `~/src/science-pub/references/academic_tone_rules.json`). Always compile through the hard gate:
   ```bash
   # Tier 1 (Draft iterations — <0.5 s total, ZERO LLM visual QA):
   lint-talk-typ talk.typ --root . --strict --compile talk.pdf

   # Tier 2 (Final delivery — incremental .qa_cache/ diff + 2x2 contact sheet + suspect crops):
   lint-talk-typ talk.typ --root . --strict --compile talk.pdf --qa-sheet qa_final/
   ```
   (`--compile` refuses to emit PDF on lint `FAIL`/`--strict` `WARN`, then automatically runs Tier-1 `audit-visual --profile slide` catching tofu, clipping, blank slides, aspect distortion, and severe text overlap while tagging heuristic suspects. **Never** load individual full-deck slide PNGs into main context: on Tier-2 final delivery, dispatch **1 `flash` read-only subagent** to sweep `qa_final/contact_sheet_*.png` — even when scripts are all-green — and zoom in ONLY on `qa_final/suspects/*.png` if any.) Optionally refine visuals interactively in **Tylina**.
3. **Codex Independent Stage Review (`codex-critic` — Milestone 2: `evidence`, agy-only)**:
   Before final handoff of any major review/defense/publishability deck in `agy`
   (never recursively inside Codex), invoke read-only Codex `evidence` review
   passing **exact absolute paths** (including `.gitignore`d `results/` files so
   Codex reads directly by path without relying on `rg`):
   ```bash
   bash "$HOME/.gemini/config/skills/codex-critic/scripts/review.sh" evidence <<'BRIEF'
   <Exact absolute paths to rendered .typ, frozen data manifests/CSVs, manuscript/DOIs, and QA summary>
   Cross-check: (1) every numerical claim, denominator, and citation/DOI;
   (2) non-academic/colloquial/marketing wording and overclaimed causal assertions;
   (3) scope boundaries and One-Slide-One-Claim compliance.
   BRIEF
   ```
   Report the Codex report path and original verdict verbatim to the user, state
   adopt/rebut per finding with evidence, and never fabricate Codex conclusions
   if the call fails.
4. If the final deliverable only needs PDF projection, **stop here**. If the
   advisor or venue later requires an editable `.pptx` (native Word/PowerPoint
   OMML or live `Origin95.Graph` OLE), freeze the validated storyline from the
   Touying draft and hand it off once to **Route B (`ppt-master`)** — do not
   rely on `typ2pptx` for complex display equations (they fall back to non-editable
   vector glyph outlines).

### Route B — Editable `.pptx` Final (`/ppt-master` v8, explicit handoff only)

Because `ppt-master` has `disable-model-invocation: true` so it never hijacks
routine talk requests, enter Route B **only** when the user explicitly requests
editable `.pptx` / live Origin OLE / `/ppt-master`. Load
`~/.agents/skills/ppt-master/SKILL.md` (following its Mandatory Load Order and
`attribution_guard.py`) and hand `talk_blueprint.md` (following the standardized
handoff template in [`references/scene-presets.md`](references/scene-presets.md))
+ verified `assets/` to `ppt-master`:

- **Default route**: `ppt-master` **Guided Mode** (preserving the web style/constraint
  confirmation UI — do not skip confirmation even when the user names a rough
  style); switch to **Quick Mode** only for fast lab meetings or when the user
  explicitly requests skip-confirmation.
- **Explicit constraints to pass into `ppt-master`**:
  - Inherit the paper's locked color palette (`origin_arch_a`,
    `lab_classic_quartet`, or target paper palette) on a clean `#FFFFFF` canvas;
    mark `BACKUP SLIDE`s with an amber/ochre accent header.
  - Use **native editable Office Math (OMML)** for all equations and native
    PowerPoint superscripts/subscripts for inline symbols (`F`, `M`, `γ₂`,
    `10¹⁶ cm⁻³`).
  - Place supplied quantitative figures and red-box literature crops verbatim
    (aspect-ratio locked, zero generative redrawing); for paywalled papers
    without local PDFs, use an honest official-abstract quote card with DOI.
  - Mark backup slides clearly at the end of the deck (set PowerPoint slide
    `show="0"` via `pptx` post-pass if hidden backup slides are requested).
  - Populate every slide's Speaker Notes from the blueprint's provenance block.
- **Post-render completion check**:
  1. Run the deterministic deck auditor (and optionally hide backup slides `show="0"`):
     ```bash
     python3 ~/.agents/skills/research-talk-ppt/scripts/audit_pptx_deck.py deck.pptx
     python3 ~/.agents/skills/research-talk-ppt/scripts/audit_pptx_deck.py deck.pptx --hide-backups-from 16 -o deck_final.pptx
     ```
  2. Ghost-Deck title sequence intact and free of topic-only titles.
  3. Tier-2 visual QA via `audit-visual deck.pdf --profile slide --sheet --out-dir qa_final/` + **1 `flash` read-only subagent** sweep on `contact_sheet_*.png` and any `suspects/` crops (zero text overlap, clipping, or margin violations).
  4. Every quantitative figure matches its verified source asset with zero
     AI-redrawn curves.
  5. All formulas/subscripts render cleanly as native editable PowerPoint
     math/text (0 `ASCII-MATH-LEAK` warnings).
  6. Speaker notes trace every on-slide number and citation; backup slides sit
     after the closing takeaway slide.
  7. If `ole_slots.json` is present, note the exact handoff command for
     `origin-ppt-ole`.
