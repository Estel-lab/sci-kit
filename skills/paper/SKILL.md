---
name: paper
description: Draft, structure, or audit physics/semiconductor manuscripts via physics-paper-craft (5 red lines, 50-point gate, and audit_physics_prose.py).
disable-model-invocation: true
---

# `/science-pub:paper` — Physics Manuscript Craft & Audit

Load and strictly follow [`skills/physics-paper-craft/SKILL.md`](../physics-paper-craft/SKILL.md) (also linked at `~/.agents/skills/physics-paper-craft/SKILL.md`) to handle the user's request (`$ARGUMENTS`).

## Execution Checklist

1. Read `../physics-paper-craft/SKILL.md` before drafting, restructuring, or critiquing.
2. Enforce all 5 non-negotiable red lines (physics-question-driven causal Results, intuition-first concepts with limit anchors, zero figure-number redundancy, verified literature grounding, zero coinages/non-physics terms).
3. If an existing draft file (`.md` / `.tex`) is provided, run:
   ```bash
   python3 ~/.agents/skills/physics-paper-craft/scripts/audit_physics_prose.py <draft>
   ```
   and optionally `lint-manuscript <draft>` for Vale/ChkTeX/placeholder checks.
4. Close with the 50-point pre-delivery scorecard when delivering a draft or revision; in `agy`, run `codex-critic plan` before locking an outline/argument spine and route complete pre-submission drafts to `/science-pub:review` (`codex-critic evidence`). Hand off to `sci-writing-craft` for IMRaD/rebuttal playbooks or `academic-humanizer` for final English voice polish only if requested.
