---
name: review
description: Run multi-perspective independent manuscript peer review (Mechanical Pre-Flight -> Cross-Section Consistency -> Physics Referee + Devil's Advocate -> mandatory codex-critic evidence check in agy & AI disclosure check).
disable-model-invocation: true
---

# `/science-pub:review` — Independent Multi-Perspective Manuscript Review

Conduct a rigorous, non-rubber-stamp pre-submission review of `$ARGUMENTS`. Do not edit the manuscript during review unless explicitly asked.

## Step 1 — Mechanical Pre-Flight (Deterministic Gates First)

Run the applicable local auditors before reading for deep critique:
```bash
audit-submission <manuscript.tex|md>
python3 ~/.agents/skills/physics-paper-craft/scripts/audit_physics_prose.py <manuscript> --check-uncited
lint-manuscript <manuscript>
```
If a `.bib` file is present, also run `oa-prior-art --verify-bib <refs.bib>` (catches hallucinated, mismatched, retracted, or published-preprint entries).

## Step 2 — Cross-Section Consistency Audit

Explicitly check four high-defect boundaries:
1. **Abstract ↔ Results**: Do numerical values, signs, error bars, and physical claims match exactly?
2. **Discussion / Conclusion ↔ Results**: Does the Discussion overclaim beyond the regime actually tested?
3. **Methods ↔ Results**: Is every declared assumption, boundary condition, or parameter accounted for in Results (and vice versa)?
4. **Figures / Captions ↔ Prose**: Do prose color/curve/limit references match figure legends and axes without figure-number recital?

## Step 3 — Dual-Persona Referee Report

Produce two clearly separated reviews:
1. **Physics & Venue-Fit Referee** (tailored to target venue: PRL / PRApplied / APL / JAP / SST / IEEE TED):
   - Core physical claim, novelty vs. prior art, limiting-case checks, missing control experiments/simulations, clarity of mechanism.
2. **Devil's Advocate (Concession-Threshold Discipline)**:
   - Construct the strongest alternative physical explanation, hidden degeneracy, or failure mode.
   - Never soften a valid objection without quantitative evidence from the manuscript.

Classify every issue as **Major (blocking)**, **Minor (clarification/polish)**, or **Positive (verified strength)** with exact section/equation/figure anchors.

## Step 4 — Mandatory Creator ≠ Critic Cross-Model Check (`codex-critic`, agy-only)

When running in Antigravity (`agy`) — never recursively inside Codex (`CODEX_THREAD_ID` / `CRITIC_RUNNING` must be unset) — invoke `codex-critic` (`~/.gemini/config/skills/codex-critic/SKILL.md`) in `evidence` mode before final pre-submission handoff, passing exact absolute paths (including `.gitignore`d `results/` files so Codex reads directly by path):

```bash
bash "$HOME/.gemini/config/skills/codex-critic/scripts/review.sh" evidence <<'BRIEF'
<Target venue and exact absolute paths to manuscript, refs.bib, frozen data manifests/CSVs, and Steps 1–3 findings>
Independently verify numeric/data grounding, scope boundaries, citations, scan for non-academic colloquial/marketing wording or overclaimed causality, and critique any missed major referee objections.
BRIEF
```

Report the Codex report path and original verdict (`通过 / 需修改 / 阻断 / 证据不足`) verbatim to the user, explain adopt/rebut per finding with evidence, and never fabricate Codex conclusions if the call fails.

## Step 5 — Journal AI Disclosure Reminder

Remind the user to verify the target journal's **current live** AI-use disclosure policy before submission (APS/PRL, AIP/APL/JAP, IEEE, IOP/SST, Nature each require disclosing LLM-assisted editing/coding in Acknowledgements or Methods and forbid listing AI as an author).
