# Research Talk — Revision Audit, Companion Readability & Engineering Gates

Load this reference when auditing or revising an existing research talk, companion handout, speaker script, or presentation figures. Complete every gate in order before marking a revision done.

---

## 1. Causal Narrative, Motivation & Verbatim Attribution

1. **Single escalating causal spine**: Chain every physical anomaly, tension, and test into one progressive cause-and-effect narrative rather than disconnected parallel bullets.
2. **Operational/physical stake for every anomaly**: Immediately after introducing an anomalous phenomenon, state in one sentence why physics or device engineering cares about—or seeks—that anomaly.
3. **Referee-targeted framing for bounds & criteria**: Open every mathematical bound or exclusion criterion by naming the exact referee objection it closes and the core claim it protects.
4. **Verbatim attribution & no strawman**: Anchor every claimed revision of prior consensus to a verified verbatim quote + DOI + page (or exact reference law). When local full text is unavailable, mark that gap explicitly—never fabricate quotes. When addressing a methodological or statistical pitfall rather than a published misclaim, label it explicitly as a methodological trap.

---

## 2. Self-Contained Readability, Symbols & Evolution Curves

1. **Immediate symbol definitions**: Define every symbol, subscript, operator, and distributional quantity—with its physical intuition—before or inside the table or equation where it first appears.
2. **Cross-page recap for dimensionless groups**: Whenever a key dimensionless quantity reappears on a later slide or handout page, recap its definition in 1–2 sentences at the top of that page.
3. **Vector schematics for mechanism transitions**: Show abstract physical transitions (e.g., how a mechanism reshapes a distribution tail or scaling) as pure-vector schematics rather than prose alone.
4. **Evolution curves for dynamic claims**: Whenever prose describes a quantity dropping, oscillating, or bifurcating across an interval, place the corresponding evolution curve on that same page (pair dynamic claims with continuous curves, never static bar charts alone).
5. **Embedded evidence in companion handouts**: Embed every key quantitative curve discussed in companion handout prose directly on that page.

---

## 3. Frozen-Data, Formula Precision & Visual–Verbal Parity

1. **Four-surface numeric parity**: Cross-check every key number across all four surfaces—on-slide text, companion handout prose, figure captions, and `#speaker-note` / standalone speaker script—against frozen CSVs and the manuscript to eliminate stale values.
2. **Mathematical & statistical precision**: Verify exact terminology and conditions—explicitly distinguish raw moments vs. central moments vs. cumulants, state scaling-law validity conditions, and mark approximation boundaries.
3. **Visual–Verbal Parity**: Verify every curve, line style, color, threshold, or panel referenced in `#speaker-note`, speaker script, or prose actually appears on that page's embedded figure.

---

## 4. Two-Stage Revision & Engineering Acceptance Gates

Execute revisions strictly in two stages:

1. **Stage 1 — Audit list & user sign-off**: Present the complete finding list and concrete edit plan first; wait for user confirmation before modifying any files.
2. **Stage 2 — Pre-edit backup**: Before editing, back up all target `.typ`, `.md`, `.pdf`, and plotting scripts into a timestamped `backups_pre_rev*/` directory.
3. **Pure-stdlib SVG hygiene**: Prefer pure Python stdlib SVG when creating or upgrading vector schematics and plots:
   - Place `Noto Sans CJK SC` first in `font-family` to prevent missing-glyph tofu boxes;
   - XML-escape all `<`, `>`, and `&` inside text nodes and attributes;
   - Read real quantitative curves directly from frozen CSV files (never hand-copy data points).
4. **Compile & zero-stale-leak verification**:
   - Compile with `lint-talk-typ <file>.typ --root . --strict --compile <file>.pdf` (or `typst compile --root .` when `lint-talk-typ` is unavailable), requiring **zero errors and zero font-fallback warnings**;
   - Extract PDF text via `pdftotext` and run a regex scan across both source files and compiled PDFs for every retired/stale number replaced in this revision; require **`TOTAL LEAKS: 0`** before reporting completion.
