# Research Talk Patterns & Slide Blueprints

Consult this reference when sizing a deck, selecting slide archetypes, or
calibrating for a specific academic venue or audience.

---

## 1. Talk-Type Slide Budgets

| Talk Type | Duration | Main Slides | Backup Slides | Time Allocation Spine |
| :--- | :--- | :--- | :--- | :--- |
| **Short Conference Talk** | 10–15 min | 10–14 | 4–8 | Hook & Gap (20%) → Core Idea/Method (20%) → 2–3 Decisive Results (45%) → Criteria & Takeaway (15%) |
| **Lab / Group Meeting** | 15–30 min | 8–16 | 3–6 | Question / Blocker (10%) → Evidence & Counterfactual Checks (65%) → Open Questions & Next Decisions (25%) |
| **Journal Club** | 15–25 min | 10–14 | 2–5 | Context & Paper Claim (20%) → Method / Setup (20%) → Key Figures & Reproduction Check (35%) → Critical Critique & Relevance to Us (25%) |
| **Thesis / Proposal Defense** | 30–45 min | 25–35 | 10–20 | Motivation & Prior-Art Map (20%) → Formulation/Model (20%) → Work Packages / Results (45%) → Criteria, Boundaries & Plan (15%) |
| **Cross-Disciplinary / Undergrad Seminar** | 20–40 min | 14–24 | 4–8 | Physical Intuition Picture (25%) → Prior-Art Red-Box Proof of Gap (20%) → Mechanism & Key Law (40%) → Takeaway Criterion (15%) |

---

## 2. Core Academic Slide Archetypes

Pick the archetype that matches the slide's logical job — never force every
slide into `Title + 5 Bullets`:

1. **Title Slide**: Clear talk title, concise subtitle/venue/date, presenter &
   affiliation, optional clean physical visual anchor.
2. **Prior-Art Evidence Slide (Red-Box Proof)**: 1–2 cropped excerpts or key
   figures from foundational/recent papers with crisp red highlight boxes +
   exact `(Author et al., Journal Year)` labels, paired with a 1-line contrast
   stating what remains unresolved.
3. **Physical Intuition / Concept Slide**: Left = pure physical schematic or
   limiting-regime diagram (zero forced everyday analogies); Right = 3-point
   anchor (what standard metric misses → physical picture → reference limits),
   using plain-Chinese main names + minimal parenthetical symbols.
4. **Method / Model Spine Slide**: Clean flow diagram or structured comparison
   of assumptions vs controls; push lengthy algebraic expansions to a Backup
   Slide.
5. **Single-Exhibit Results Slide (workhorse)**:
   - Top: Action Title stating the causal takeaway.
   - Primary area (65–75%): One original figure (600 DPI PNG / Origin OLE
     placeholder) with crisp direct callouts.
   - Side column (25–35%): 2–3 ultra-short reading cues (Test → Exclusion →
     Physical rule).
   - Footer: Minimal citation / condition metadata only (no loud summary bar).
6. **Comparison / Trade-off Matrix**: Compact native table (≤ 5 rows × 4 cols)
   highlighting the single decisive row/column; full numerical tables go to
   Backup Slides.
7. **Criterion-Based Closing Slide (stays up during Q&A)**:
   - 3–4 numbered takeaway pillars: (1) Assumption overturned, (2) Physical /
     design criterion established, (3) Diagnostic standard, (4) Bounded next
     step.
   - Small presenter contact/repo line at bottom; never an empty "Thank You".
8. **Hidden Backup Slides (`Backup 1..K`)**:
   - Divider slide (`Backup Slides`) followed by secondary ablations, full
     derivations, sensitivity checks, and anticipated reviewer/committee Q&A
     exhibits.

---

## 3. Dual-Layer Cross-Disciplinary Checklist

Apply when the audience includes non-specialists, committee members outside the
sub-field, or undergraduates:

- **Physical picture before formula**: Show what happens to a single carrier /
  event / distribution visually before writing the governing equation.
- **Plain-Chinese primary term + concise symbol**: Write e.g. `平均倍增增益 (M)`
  or `超额噪声因子 (F)` on first appearance; keep the same term consistently
  throughout (one term, one concept).
- **Native typography for math**: Use PowerPoint native superscripts/subscripts
  or native OMML equations — never ugly ASCII carets (`10^16`, `gamma_2`) or
  fuzzy screenshot equations.
- **Original literature red-box proof**: Anchor novelty claims with cropped
  original paper statements/plots rather than unsupported assertions.

---

## 4. Render-Backend Fallback Note (`Typst + Touying` vs `/ppt-master` vs Beamer)

Routine drafts, lab meetings, journal clubs, and PDF-only talks default to
**Route A (`Typst + Touying` via `~/src/science-pub/templates/touying_talk.typ`)**.
Escalate to **Route B (`/ppt-master`)** only when an editable `.pptx` or live
`Origin95.Graph` OLE is explicitly required. Switch to LaTeX Beamer only when
the user explicitly requests `.tex` / Beamer:
- Keep the exact same Action Title, Ghost-Deck, Single-Exhibit, and Backup
  Slide rules (`\appendix` for backup frames).
- Use `metropolis` or clean minimal themes with generous whitespace and
  `\setbeamertemplate{navigation symbols}{}`.
