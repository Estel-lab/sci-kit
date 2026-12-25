# Research Talk — Route B (`.pptx`), Academic Aesthetic Standards & Codex Review Briefs

Load this reference when:
- Executing **Route B** (explicit editable `.pptx`, PowerPoint animations, or live `Origin95.Graph` OLE via `/ppt-master`);
- Auditing slide visual aesthetics (**Stargazer Beamer Frame + Tufte Interior**);
- Running **Codex Independent Stage Reviews** (`codex-critic plan` / `evidence`) in Antigravity (`agy`).

---

## 1. Academic Aesthetic Standard (Stargazer Beamer Frame + Tufte Interior)

Academic physics and engineering decks must read like a senior physicist's university Beamer seminar (**logo-free `themes.stargazer`** outer navigation/title chrome + **Tufte / Assertion-Evidence** borderless `#FFFFFF` interior; or `themes.simple` for pure-white zero-banner canvases):

1. **Borderless `#FFFFFF` prose columns**: Place prose directly on `#FFFFFF` and separate columns with generous whitespace or a single `0.6 pt` hairline (`#D8DDE3`), instead of SaaS rounded cards, shaded containers, colored left-border stripes, or nested `_tblock` boxes.
2. **Clean academic cover**: Use Stargazer's `#title-slide()` with `header-right: none` (unless the user provides an institution logo), keeping the cover free of KPI stat tiles and decorative pills.
3. **Borderless scientific figures**: Place plots directly on `#FFFFFF` with a quiet `8.4–9 pt` muted caption underneath (plots already carry crisp axes and margins).
4. **Top-bar navigation only**: Let Stargazer's top section bar (`= Section`) and Action Title banner (`== Title`) handle navigation without inline pill badges or middle-dot breadcrumbs.
5. **Booktabs three-line tables**: Use `1.1 pt` top/bottom rules + `0.5 pt` header midrule, bold header text, and at most one ultra-light row tint (`#F4F8FD`) on the focal comparison row (no solid colored header fills or zebra striping).
6. **Single accent color + ink restraint**: Inherit the paper's locked primary blue for `primary`, keep interior chrome to pure ink (`#111111`), muted gray (`#5A626A`), and hairline gray (`#D8DDE3`), and reserve red strictly for key anomalies/warnings.
7. **Breathing rhythm & appendix offload**: Keep strictly one claim per slide, use progressive outlines (`= Section`) between major parts, and place Q&A defenses and algebraic details on **Hidden Backup Slides** (`Backup B1..BK`) after `#show: appendix`.

---

## 2. Codex Independent Stage Review Templates (`codex-critic`, agy-only)

Invoke read-only Codex review only when running in Antigravity (`agy`) with `CODEX_THREAD_ID` and `CRITIC_RUNNING` unset. Always pass exact absolute paths (including `.gitignore`d directories such as `results/`), report the Codex report path and original verdict (`通过 / 需修改 / 阻断 / 证据不足`) verbatim, and state adopt/rebut per finding with evidence.

### Milestone 1 — `plan` (on frozen `talk_blueprint.md` / Ghost-Deck before coding slides)
```bash
bash "$HOME/.gemini/config/skills/codex-critic/scripts/review.sh" plan <<'BRIEF'
<Deck goal, audience, target journal, and exact absolute paths to talk_blueprint.md + source data/manuscript>
Verify strictly: (1) One Slide, One Claim (flag any compound titles, dual tables, or dual mechanisms);
(2) Causal storyline gaps, overclaimed causality, or strongest referee counter-example;
(3) Restrained journal-grade academic register (same standard for internal & external talks).
BRIEF
```

### Milestone 2 — `evidence` (before final delivery of major review/defense/publishability decks)
```bash
bash "$HOME/.gemini/config/skills/codex-critic/scripts/review.sh" evidence <<'BRIEF'
<Exact absolute paths to rendered .typ, frozen data manifests/CSVs, manuscript/DOIs, and QA summary>
Cross-check: (1) every numerical claim, denominator, and citation/DOI;
(2) academic register compliance and causal claim calibration;
(3) scope boundaries and One-Slide-One-Claim compliance.
BRIEF
```

### Judgement-Based Content Review Checklist (Reviewer Gate)

Apply the full checklist in [`revision-audit.md`](revision-audit.md) alongside mechanical linters for both main decks and companion handouts (covering causal motivation, verbatim attribution & no strawman, self-contained symbols/evolution curves, four-surface numeric/formula precision, visual–verbal parity, and two-stage engineering gates).

---

## 3. Route B — Editable `.pptx` Final (`/ppt-master` v8, explicit handoff only)

Enter Route B only when the user explicitly requests editable `.pptx`, live `Origin95.Graph` OLE, or `/ppt-master`. Load `~/.agents/skills/ppt-master/SKILL.md` (following its Mandatory Load Order and `attribution_guard.py`) and pass `talk_blueprint.md` (matching [`scene-presets.md`](scene-presets.md)) + verified `assets/`:

- **Mode**: Default to `ppt-master` **Guided Mode** (keep the web style/constraint confirmation UI); switch to **Quick Mode** only for fast lab meetings or when the user asks to skip confirmation.
- **Constraints passed to `ppt-master`**:
  - Inherit the paper's locked color palette (`origin_arch_a`, `lab_classic_quartet`, or paper palette) on `#FFFFFF`; mark `BACKUP SLIDE`s with an amber/ochre accent header.
  - Render all equations as **native editable Office Math (OMML)** and inline symbols as native PowerPoint superscripts/subscripts (`F`, `M`, `γ₂`, `10¹⁶ cm⁻³`).
  - Place verified quantitative figures and red-box literature crops verbatim (aspect-ratio locked, zero generative redrawing); for paywalled papers without local PDFs, use an official-abstract quote card with DOI.
  - Populate every slide's Speaker Notes from the blueprint provenance block; place backup slides after the closing takeaway slide.
- **Post-render completion gate**:
  1. Run deterministic deck audit (and optionally hide backups `show="0"`):
     ```bash
     python3 ~/.agents/skills/research-talk-ppt/scripts/audit_pptx_deck.py deck.pptx
     python3 ~/.agents/skills/research-talk-ppt/scripts/audit_pptx_deck.py deck.pptx --hide-backups-from 16 -o deck_final.pptx
     ```
  2. Verify Ghost-Deck action titles, verbatim quantitative figures, 0 `ASCII-MATH-LEAK` warnings, and complete speaker-note provenance.
  3. Run Tier-2 visual QA via `audit-visual deck.pdf --profile slide --sheet --out-dir qa_final/` + **1 `flash` read-only subagent** sweep on `contact_sheet_*.png` and `suspects/*.png`.
  4. If `ole_slots.json` exists, report the exact handoff command for `origin-ppt-ole`.
