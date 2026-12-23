---
name: rebuttal
description: Decompose reviewer comments into an atomic R&R CSV tracker, draft point-by-point responses, audit via audit_rebuttal.py, and run mandatory codex-critic evidence review in agy before R&R submission.
disable-model-invocation: true
---

# `/science-pub:rebuttal` — Revise & Resubmit (R&R) Coach & Auditor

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
Fix all `FAIL` items (unaddressed IDs, unfinished tracker statuses, unresolved placeholders, broken LaTeX labels) and review `WARN` items (missing figure/section locators, defensive tone) before moving to Stage 4.

## Stage 4 — Codex Independent Evidence Review (`codex-critic`, agy-only)

After Stage 3 passes (`FAIL=0`), when running in Antigravity (`agy`) — never recursively inside Codex (`CODEX_THREAD_ID` / `CRITIC_RUNNING` unset) — invoke read-only Codex `evidence` review before finalizing R&R submission (pass exact absolute paths, including `.gitignore`d `results/` files):

```bash
bash "$HOME/.gemini/config/skills/codex-critic/scripts/review.sh" evidence <<'BRIEF'
<Exact absolute paths to rr_tracker.csv, response_to_reviewers.md, revised manuscript, and frozen data manifests>
Check for: (1) unaddressed or partially dodged sub-comments; (2) unsupported promises or mismatches between Response Letter quotes and revised manuscript; (3) defensive/colloquial/marketing wording or overclaimed causality.
BRIEF
```

Report the Codex report path and original verdict (`通过 / 需修改 / 阻断 / 证据不足`) verbatim to the user, resolve blocking findings with evidence, and never fabricate Codex conclusions on failure.
