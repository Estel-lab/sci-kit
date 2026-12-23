---
name: prior-art
description: Run 4-source prior-art search (OpenAlex/Crossref/arXiv/NASA ADS), DOI-to-BibTeX lookup, retraction/preprint-aware .bib audit, 3W (WHY/HOW/WHAT) comparison scan, or L3 claim-to-source faithfulness check.
disable-model-invocation: true
---

# `/science-pub:prior-art` — Prior-Art Search, BibTeX Integrity, 3W Scan & L3 Claim Check

Use the local zero-dependency CLI `oa-prior-art` (`~/.local/bin/oa-prior-art`) to handle `$ARGUMENTS`. Never fabricate citations, DOIs, authors, or publication years.

## Mode 1 — 4-Source Prior-Art Search
```bash
oa-prior-art --source all --search "<query>" --year-from 2020 --n 6
```

## Mode 2 — Authoritative DOI Lookup & BibTeX Export
```bash
oa-prior-art --doi "<doi>" --bibtex
```

## Mode 3 — Anti-Hallucination, Retraction & Preprint-Upgrade `.bib` Audit
```bash
oa-prior-art --verify-bib <refs.bib> --bib-report bib_audit.md
```
Checks existence, title/author/year/DOI match, **retraction status** (`RETRACTED` hard failure via OpenAlex/Crossref), and **arXiv preprint → published journal DOI upgrades** (`WARN`).

## Mode 4 — `3W` Literature Scan (`WHY / HOW / WHAT`)
When asked to compare a set of papers or synthesize related work, output a compact comparative table:

| Paper (Author, Year, DOI) | WHY (Physical Bottleneck / Gap) | HOW (Device / Model / Method) | WHAT (Quantitative Result & Regime Limit) |
| :--- | :--- | :--- | :--- |

Follow with 2–3 sentences synthesizing where the user's idea diverges or fills a verified gap.

## Mode 5 — L3 Claim-to-Source Faithfulness Spot-Check
When auditing whether cited papers actually support the draft's premises:
1. Extract critical cited claims from the draft.
2. Fetch each cited paper's abstract/metadata via `oa-prior-art --doi <doi>` (or full text via `paper-fetch` / local `vault-Zotero` if abstract is insufficient).
3. Classify every claim honestly as `SUPPORTED`, `OVERSTATED`, `NOT_IN_SOURCE`, `RETRACTED`, or `UNVERIFIED_PAYWALL` with an exact quote or section/abstract locator.

## Reporting Rules
1. Report exact verification statuses (`PASS` / `WARN` / `MISMATCH` / `NOT_FOUND` / `RETRACTED`) and DOIs/URLs returned by the tool.
2. If NASA ADS is skipped due to a missing token, note it explicitly and continue with OpenAlex + Crossref + arXiv.
3. For full-text PDF retrieval after identifying target DOIs, hand off to `paper-fetch`.
