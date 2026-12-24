---
name: physics-paper-craft
description: >-
  Draft, structure, and audit physics, semiconductor, device, and computational
  materials manuscripts, outlines, and research presentations (SST, JEM, APL,
  JAP, PRApplied, PRL, etc.). Enforces physics-question-driven causal analysis
  (never figure-by-figure recital), intuition-first concept explanations with
  limit anchors, zero figure-number redundancy in prose, verified literature
  grounding for all non-novel premises, zero coined or non-physics terminology,
  clean main-text focus (bulky algebraic expansions offloaded to Appendices;
  zero over-defensiveness), and strong criterion-based conclusions. Use when outlining, drafting, or
  critiquing physics/device papers and talk decks where analytical depth and
  conceptual clarity matter. Pair with prl-paper-style for strict PRL Letter
  formatting and academic-humanizer for final English voice polish.
---

# Physics Paper Craft

A discipline-specific drafting and auditing runbook — and the **single source of
truth** for the user's five non-negotiable academic writing rules across all
academic formats (**Word / PPT / Markdown / LaTeX**, in both Chinese and
English). It synthesizes five core practices drawn from high-impact physics
argument craft (`prl-paper-style`), intuition-first formula decoding
(`formula-decoder-skill`), anti-slop label hygiene (`avoid-ai-writing`,
`stop-slop`), and strict figure–text division of labor.

## Boundary With Adjacent Skills

- **Use this skill** to design paper arguments, outlines, Results logic,
  concept explanations, and Conclusions across any physics/device venue
  (SST, JEM, APL, JAP, PRApplied, PRB, PRL).
- **Also load `prl-paper-style`** when targeting PRL-specific Letter length,
  title/abstract statistics, or APS constraints.
- **Also load `academic-humanizer`** on the final English prose pass to remove
  surface AI tells while keeping calibrated scientific hedging. If the project
  includes an `author_voice.md` profile (built from 2–3 prior published papers
  using [`references/author-voice-template.md`](references/author-voice-template.md)),
  align sentence rhythm, hedging, and caption phrasing to it.
- **Do NOT** apply general-blog `stop-slop` bans on passive voice or
  evidence-tied hedging ("suggests", "is consistent with") to scientific prose.

---

## Step 0 — Brief the User on Path & Rationale (Before Drafting)

Before writing or restructuring a manuscript, outline, or rebuttal, give the user a concise **3–5 line execution roadmap**:
1. **Route & format**: target venue constraints + single-source track (`.tex` + `pan-docx --pdf`, `.md` + `pan-docx --preset ucas`, or Typst note) and whether companion skills (`sci-writing-craft`, `/prl-paper-style`, `academic-humanizer`) will join.
2. **Argument design**: core physics question, causal section flow, and what stays in main text vs. Supplemental Material / Appendices.
3. **Gates & checkpoints**: which deterministic checks (`audit_physics_prose.py`, `oa-prior-art --verify-bib`, `audit-submission`, 50-point scorecard), **Codex independent `plan` review** (before locking an outline/argument spine in `agy`), and `/science-pub:review` (`evidence` before submission) will run and where user sign-off is needed.

---

## Five Non-Negotiable Craft Protocols

### 1. Question-Driven Causal Results (Never Curve-Recital)

Never organize `Results` as a mechanical tour of figures ("Fig. 2a shows X goes
up; Fig. 2b shows Y goes down"). Every subsection must execute a four-step
physics loop:

1. **Physical Question / Hypothesis**: State the competing intuition or open
   question being tested (e.g., *Does pushing $F \to 1.1$ Gaussianize the gain
   distribution?*).
2. **Decisive Test & Evidence Pointer**: Point to the figure/panel that tests
   it without re-reading every coordinate from the plot.
3. **Causal Exclusion / Mechanism**: Explicitly separate the proposed mechanism
   from competing explanations (e.g., counterfactual control comparing zero-field-gradient
   uniform fields against steep and graded junctions).
4. **Takeaway Criterion**: Close the subsection with a physical rule, regime
   boundary, or diagnostic judgment that did not exist before the evidence.

**Paragraph Gate**: Every body paragraph must pass at least one test —
`Hypothesis/Test`, `Validation/Trust`, `Causal Exclusion/Mechanism`,
`Diagnostic/Design Criterion`, or `Honest Boundary`. If a paragraph merely
describes curve coordinates, rewrite it around what the curve rules out or proves.

**Macro Spine & Cross-Step Cohesion (Outer ABT + Gopen & Swan Topic→Stress)**:
- **Outer ABT Spine**: Frame the full narrative and each major stage via **And**
  (anchored physical/device context) → **But** (unresolved tension or broken
  intuition) → **Therefore** (decisive test and physical/engineering implication),
  replacing chronological ("And, And, And") recital.
- **Topic → Stress Cohesion**: Open every subsection or companion-note unit in
  the **Topic** position by catching the unresolved tension from the preceding
  unit, execute the 4-step **QTCC** loop inside, and close in the **Stress**
  position with explicit **So What** (physical meaning + bounded device/engineering
  implication, explicitly marking extrapolation boundaries) plus a **Forward Link**
  that poses the exact question opened by the next unit.
- **Companion-Note / Handout Gate**: When authoring standalone reading notes or
  study handouts paired with slides, bind every primer/tool section to the exact
  downstream problem it unlocks, and enforce the 3-part card structure
  (`承接与目标` → `QTCC Evidence & Exclusion` → `So What + Boundary + Next Question`)
  so zero entries stop at raw figure translation.

### 2. Intuition-First Concept Framing (Formula Decoding for Papers)

Whenever introducing a physical, statistical, or mathematical quantity that is
not daily currency for the target journal's readers (e.g., $\gamma_1, \gamma_2,
C_r$, negative excess kurtosis, cumulant factorization), do **not** drop a bare
equation. Complete this 4-point intuition block in concise scholarly prose:

1. **Failure of the Standard Metric**: One sentence showing what the familiar
   observable misses (e.g., identical $(M, F)$ admits opposite tail behavior).
2. **Physical / Distribution Image**: Describe what a single event or
   distribution actually looks like when the quantity is positive, zero, or negative.
3. **Reference & Extreme Limits**: Anchor the reader with known benchmarks
   (e.g., Gaussian baseline $= 0$, theoretical lower bound $-2$ for an
   equal-weight two-point law, local geometric limit $> 6$).
4. **Factor Decomposition & Plot-Reading Cue**: Explain what each algebraic
   factor isolates (e.g., $C_4 = \gamma_2(F-1)^2$ separates pure shape from
   relative-variance scale) so the reader can read signs and contrasts directly
   off the figure.
5. **Offload Bulky Algebra to Appendices**: Keep only intuition-bearing core
   relations in the main text. Move lengthy algebraic expansions, intermediate
   moment-to-cumulant identities (e.g., raw $\kappa_3, \kappa_4$ expansions),
   and auxiliary derivations to a numbered Appendix so the physical storyline
   never stalls.

### 3. Zero Coined Labels & Physics-Native Terminology ("State the Literal Thing")

LLMs routinely invent pseudo-analytical compound labels mid-sentence to fake
conceptual depth (e.g., Chinese 4-character coinages like "受限轻尾" / "重尾级联",
or English branding like *"the supervision paradox"*, *"cascade-locking regime"*),
or slip non-physics / systems-engineering jargon into physics manuscripts (e.g.,
calling a statistical Gaussian detector model "传统接收机" in a semiconductor
device physics paper).

- **Rule (No Coinages)**: Never invent a catchy conceptual label unless it is
  an established term in the cited literature or a rigorously defined core
  construct of the paper.
- **Rule (Physics-Native Words Only & Zero Informal Register Exemption)**: Audit every technical noun and modifier in both English and Chinese drafts—including **internal advisor outlines, group-meeting slides, and rebuttals** (no colloquial exemption for internal docs). Strip business slang, marketing hype, adversarial labels, and systems-engineering jargon (enforced mechanically by shared `~/src/science-pub/references/academic_tone_rules.json` across `audit_physics_prose.py`, `lint-talk-typ`, and `audit_rebuttal.py`).
- **Fix**: Replace every coined or non-physics label with the literal
  physical/statistical statement (e.g., instead of "受限轻尾", write "远离均值的
  极端高倍增尾部被强烈压制，概率集中在均值两侧有限离散整数附近").
- **One Term, One Concept**: Do not cycle synonyms for the same physical
  observable across sentences.

### 4. Figure–Text Division of Labor (Zero Redundant Number Recitation)

- **Figures, tables, and captions** carry complete numerical readouts, ranges,
  counts, and parameter tables.
- **Main text and outlines** carry physical laws, directional contrasts,
  causal exclusions, and only the few load-bearing threshold anchors needed for
  the argument (e.g., $M \ge 2$, $F \approx 1.1$).
- **Self-Check**: If deleting a specific decimal from a prose sentence leaves
  the physical argument intact because the caption already prints it, delete it
  from prose and cite the panel.

### 5. Verified Prior-Art Framing & Strong Criterion-Based Conclusion

- **Prior-Art Split (Motivation Without Novelty Erosion)**: Every non-novel
  background claim, consensus statement, or premise must bind to a verified real
  reference with DOI/source. Frame prior work by its *physical regime,
  observable, or modeling boundary* so classic results establish why the problem
  matters while clearly isolating the paper's non-overlapping regime/contribution.
- **Verify External PDF Formula Symbols Visually**: When quoting equation
  parameters or Greek letters from an external PDF, verify them against the
  rendered `page_image` or a cropped screenshot rather than trusting raw
  `page_text` extraction alone (Symbol-font glyphs such as $\gamma$ often
  extract as ASCII `c`).
- **Stay on the Main Spine — Zero Over-Defensiveness**: Do not clutter the
  Abstract, Introduction, or Results with repetitive disclaimers, apologetic
  hedging, or side tangents that weaken the physical argument. State the model's
  scope and honest boundaries cleanly, proportionally, and once in their proper
  place—never self-undermine.
- **Strong Conclusion (Beyond Abstract Recap)**: Do not end by summarizing
  figures or reciting generic "future work / opens new avenues". Structure the
  Conclusion around 3–4 concrete pillars:
  1. **Myth / Assumption Broken** (what conventional intuition fails).
  2. **Physical or Device Criterion Established** (what controls the regime/effect).
  3. **Diagnostic / Reporting Standard** (what observables must be co-reported).
  4. **Bounded Application & Next-Step Payoff** (specific device class or
     modeling extension grounded directly in the paper's scope).

---

## Pre-Delivery Audit Scorecard (Mandatory Gate)

1. **Deterministic Mechanical Lint First** (for any `.md`/`.tex`/`.txt` draft; run both `lint-manuscript` and the physics red-line auditor; for Word `.docx` deliverables, draft loops run ONLY `<0.1 s` `audit-docx-omml` with **zero Word COM** — run `--qa-final` single Word COM export + `audit-visual` contact sheet + **`flash` read-only subagent** sweep ONLY at final delivery):
   ```bash
   lint-manuscript <draft.md>
   python3 ~/.agents/skills/physics-paper-craft/scripts/audit_physics_prose.py <draft.md>
   # Draft build (fast, zero Word COM, auto STIX Two Math + audit-docx-omml):
   pan-docx <draft.tex|draft.md> --preset ucas
   # Tier-2 final delivery QA (single Word COM export -> 3x2 contact sheet + suspect crops):
   pan-docx <draft.tex|draft.md> --preset ucas --qa-final <qa_dir>
   ```
2. **Judgement Scorecard**: Score the draft on 5 dimensions (**1–10 each, total 50**):

| # | Dimension | Pass Criterion |
|---|---|---|
| 1 | **Causal Analysis & Cohesion** | Outer ABT spine + inner QTCC loop; every unit opens by catching prior tension (`Topic`), excludes alternatives, and closes (`Stress`) with explicit **So What** (physical + bounded engineering meaning) and a forward link. |
| 2 | **Zero Number Redundancy** | Prose focuses on laws, contrasts, and threshold anchors; detailed readouts live in figures/captions. |
| 3 | **Intuition & Physics-Native Terms** | Every new concept has physical image + limits + plot cue; bulky algebra in Appendix; zero coined or non-physics words (EN/ZH). |
| 4 | **Literature-Grounded Premises** | All non-novel claims cite verified real sources; prior art motivates without diluting novelty. |
| 5 | **Conclusion & Disciplined Scope** | Conclusion delivers physical criteria/standards beyond the abstract; boundaries are honest, concise, and free of over-defensiveness. |

**Revision Trigger**: If the total score is **< 40/50** OR any single dimension
is **< 7/10**, revise the weak sections before presenting the draft to the user.

3. **Codex Independent Stage Review (`codex-critic`, agy-only)**:
   When running in Antigravity (`agy`) — never recursively inside Codex (`CODEX_THREAD_ID` / `CRITIC_RUNNING` unset) — invoke read-only Codex review at two agreed milestones (always pass exact absolute paths for `.gitignore`d directories like `results/`):
   - **Outline / Argument Spine Lock (`plan`)**: Before drafting full prose or restructuring a manuscript, run:
     ```bash
     bash "$HOME/.gemini/config/skills/codex-critic/scripts/review.sh" plan <<'BRIEF'
     <Target venue, core physics question, and exact absolute paths to outline + frozen data manifests>
     Test causal logic, strongest competing physical explanation, missing counterfactual controls, scope boundaries, and scan for non-academic colloquial/marketing wording or overclaimed causality.
     BRIEF
     ```
   - **Pre-Submission Full Draft (`evidence`)**: Before final submission, route through `/science-pub:review` (which executes mandatory `codex-critic evidence` across manuscript, frozen data, and citations).
   - Report the Codex report path and original verdict (`通过 / 需修改 / 阻断 / 证据不足`) verbatim to the user, explain adopt/rebut per finding with evidence, and never fabricate Codex conclusions on failure.
