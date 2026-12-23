---
name: rebuttal
description: Decompose reviewer comments into an atomic R&R CSV tracker, draft point-by-point responses, and audit rebuttal coverage, manuscript locators, and tone via audit_rebuttal.py.
disable-model-invocation: true
---

# `/sci-kit:rebuttal` — Revise & Resubmit (R&R) Coach & Auditor

Handle peer-review revision and rebuttal workflows for `$ARGUMENTS` across three deterministic stages.

## Stage 1 — Decompose Reviewer Comments (`--init-csv`)

1. Split every compound reviewer paragraph into atomic sub-items (`R1-C1a`, `R1-C1b`, ...):
   ```bash
   python3 ~/.agents/skills/physics-paper-craft/scripts/audit_rebuttal.py \
     --init-csv <reviewer_comments.md> --out rr_tracker.csv
   ```
2. Classify each row's `decision` before editing the manuscript:
   - `accept-and-revise` — valid physical/methodological point; modify text/figure/equation and record exact `manuscript_locator`.
   - `clarify-with-evidence` — already true in the model/data but ambiguous in prose; sharpen explanation and quote the revised passage.
   - `respectful-pushback` — out-of-scope or physically unfounded request; rebut calmly with quantitative evidence or verified literature (never dismissive).

## Stage 2 — Draft Point-by-Point Response

1. Pair with `physics-paper-craft` (5 red lines, zero coinages) and `sci-writing-craft` (`references/05-submission-review-checklist.md`).
2. For every atomic ID (`R1-C1a`, etc.), include:
   - **Verbatim comment summary** + explicit ID tag
   - **Direct answer first** (what changed or why not)
   - **Exact revised quote + locator** (`Section X.Y`, `Fig. N`, `\label{...}`)

## Stage 3 — Independent Rebuttal Audit (`--audit`)

Before submitting or after revising, run the deterministic coverage, locator, placeholder, and tone audit:
```bash
python3 ~/.agents/skills/physics-paper-craft/scripts/audit_rebuttal.py \
  --audit --tracker rr_tracker.csv --response response_to_reviewers.md --manuscript revised.tex
```
Fix all `FAIL` items (unaddressed IDs, unfinished tracker statuses, unresolved placeholders, broken LaTeX labels) and review `WARN` items (missing figure/section locators, defensive tone) before closing R&R.
