# Research Talk Scene Presets, User Prompts & Render Handoff Templates

> Distilled from the user's real physics/semiconductor presentation workflows
> (Paper 1 SST/JEM Storyline & Publishability, Paper 2 PRL Dual-Layer
> Cross-Disciplinary Deck, Origin OLE Review Packs, and `basic-memory`
> preferences). Load **only the 1 preset** matching the user's current talk.
> **Global default**: start on **Route A (`Typst + Touying`)** unless editable
> `.pptx` or live `Origin95.Graph` OLE is explicitly required (Route B `/ppt-master`).

---

## Global Rules Inherited by All 6 Presets

0. **One Slide, One Claim (一页一事 / 一页一结论)**:
   - Every slide serves **one** core claim or job; split immediately whenever a
     slide tries to argue two independent points (prefer 2 clean fast-turning
     slides over 1 crowded slide).
   - Multi-crop walls (e.g., Dual Evidence Walls) or comparison tables obey this
     rule because all items converge on **one** unifying claim; archival
     `outline-and-ole-pack` and `BACKUP SLIDE` stay strictly 1 figure or 1 Q&A
     topic per slide.
   - **Deterministic + Independent Gates**: `lint-talk-typ --strict --forbid-preset prl-physics`
     automatically flags multi-table slides (`TYP-MULTI-TABLE`), semicolon dual-claim
     titles (`TYP-COMPOUND-TITLE`), and adversarial/engineering phrasing; in `agy`,
     run `codex-critic` at Milestone 1 (`plan` before coding slides) and Milestone 2
     (`evidence` before final handoff).
1. **Route Selection & Geometry Audit Gate**:
   - **Default (Route A)**: render fast drafts, lab meetings, journal clubs, and
     PDF-only talks with `Typst + Touying` (`~/src/science-pub/templates/touying_talk.typ`,
     optional `/seaslides-typst-slides-skill`, `/typst-science`, `/tylina`).
   - **Route B (`/ppt-master`, explicit `.pptx` / Origin OLE only)**: use
     **Guided Mode** whenever visual direction, palette, or outline matters —
     **do not skip the web style/constraint confirmation UI** even if the user
     mentions a rough style preference. Only use **Quick Mode** when the user
     explicitly requests speed / skip-confirmation.
   - After rendering `.pptx`, convert to PDF/PNG and run `audit_pptx_deck.py` +
     geometric visual QA checking text overlap, clipping, margin safety, and
     native math.
2. **Color Coherence With Paper Figures**:
   - Inherit the paper's locked figure palette rather than inventing a clashing
     slide theme (e.g., `origin_arch_a`: `#606060 / #1B83FE / #FB4E48 / #8B46C8`,
     `lab_classic_quartet`: `#262626 / #386CB0 / #C83232 / #2D8A68`, or the
     target paper's locked PRL palette).
   - Pure white interior canvas (`#FFFFFF`) on the **logo-free `themes.stargazer`
     (HKUST-GZ / University Beamer)** academic frame (`~/src/science-pub/templates/touying_talk.typ`,
     with native regular+bold CJK font stack): zero rounded SaaS cards, zero colored
     left-border stripes, zero image outer boxes, zero pill badges, `0.6 pt` hairline
     rules, Booktabs three-line tables, single primary accent + ink restraint, and
     appendix-frozen `BACKUP SLIDE`s.
3. **Native Math & Subscripts (Zero ASCII Leakage)**:
   - Use `ppt-master` native editable Office Math (OMML) for displayed equations
     and native PowerPoint superscripts/subscripts (`Hg₀.₇Cd₀.₃Te`, `γ₂`,
     `10¹⁶ cm⁻³`) inline — never raw `gamma_2` or `10^16`.
4. **Honest Literature Evidence Tiles**:
   - Open-access / local PDF available → crop authentic passages/figures at 300
     DPI with crisp red highlight boxes via `scripts/crop_pdf_evidence.py`.
   - Paywalled paper without local PDF → render an **honest official-abstract
     quote card** (amber-tinted, exact DOI + verbatim verified abstract) — never
     fake a screenshot or paraphrase as a verbatim quote.

---

## Preset 1 — `storyline-publishability`（论文故事线与投稿可行性汇报）

- **When to use**: Pitching a paper's full scientific spine, novelty against
  literature, and target-journal fit (e.g., SST / JEM / APL / IEEE TED / PRL)
  to advisor or collaborators.
- **Length**: **12–16 main slides** + 2–4 backup slides.
- **Default render route**: Route A (`Typst + Touying` draft/PDF to lock storyline) → escalate to Route B (`/ppt-master` Guided Mode) when final editable `.pptx` is needed.
- **Fixed 3-Part Slide Spine**:
  1. **Slide 1 (Cover)**: Paper title + **One-Sentence Thesis box** + 3-Part roadmap.
  2. **Part I · 动机与核心矛盾 (Slides 2–4)**:
     - Application motivation + real cropped reference figure(s) from seminal paper(s).
     - Core scientific tension (conventional intuition vs. observed/simulated reality).
     - Intuition-first concept card for non-trivial observables (4-point anchor: failure of standard metric → physical image → reference limits → plot cue).
  3. **Part II · 锁定主图递进故事线 (Slides 5–10)**:
     - 1 slide per locked main figure (`Fig. 1–N`), structured as **Physical Question → Decisive Test → Causal Exclusion → Criterion**.
     - Optional dedicated slide decoding the signature phase diagram / regime map.
     - Strong Conclusion slide (4 criterion pillars + fixed-parameter control proof).
  4. **Part III · 文献横向对照与投稿防线 (Slides 11–15)**:
     - Side-by-side comparison table against **6–10 verified published papers** (highlighting our row cleanly).
     - Target-journal fit matrix (scope, novelty bar, pros/cons across 3–4 candidate venues).
     - Honest Scope Boundaries + **Top 3–5 Referee Q&As** with concrete quantitative defenses.
- **User 1-Line Starter Prompt**:
  > 按 `research-talk-ppt` 的 `storyline-publishability` 预设，基于 `<论文大纲/稿件路径>` 和 `<终稿图目录>` 做一份 15 页中文故事线与投稿可行性汇报 PPT（目标期刊：`<SST/JEM/PRL>`；配色沿用论文锁定色盘；先给我 Ghost-Deck 标题串确认再交 `ppt-master`）。

---

## Preset 2 — `cross-disciplinary`（跨领域 / 本科生 / 宽听众双层渐进汇报）

- **When to use**: Seminars, inter-group exchanges, competition/award talks, or
  talks where listeners include non-specialists or undergraduates alongside
  senior physics reviewers.
- **Length**: **14–18 main slides** + 2–4 `BACKUP SLIDE`s.
- **Default render route**: Route A (`Typst + Touying` fast draft / PDF) → escalate to Route B (`/ppt-master` Guided Mode) when editable `.pptx` is requested.
- **Fixed Dual-Layer Progressive Spine**:
  1. **Slide 1 (Cover)**: Accessible title + **3-Sentence Plain-Physics Thesis**.
  2. **Slide 2 (Zero-Barrier Physical Primer)**: Dedicated **pure-physics mechanism schematic** (energy bands / trajectories / distribution image — **zero forced everyday-life analogies**).
  3. **Slides 3–4 (Dual Literature Evidence Walls — 双面文献证据墙)**:
     - **Wall 1** (4–5 red-boxed PDF crops): Proves Premise A is well-established in prior work.
     - **Wall 2** (4–5 red-boxed PDF crops): Proves prior models all made Approximation B, ending with a bold contrast banner: **“我们与上述全部文献的核心差别是什么？”**
  4. **Slides 5–6 (Physical Mechanism + Plain-Chinese Glossary)**:
     - 3-state qualitative mechanism banner (e.g., `= 0` vs `> 0` vs `< 0`) + pure-physics comparison diagram.
     - Plain-Chinese primary terms paired with minimal parenthetical symbols (e.g., `超额噪声因子 (F)`), keeping native superscripts/subscripts.
  5. **Slide 7 (Controlled-Variable Surgery)**: Visual explanation of the counterfactual / surrogate control proving causality.
  6. **Slides 8–12 (Main Figures with "30-Second Read" Cards)**: 1 figure per slide + 3-bullet 30-second reading guide + zero-free-parameter law callout.
  7. **Slides 13–15 (Cross-Field Context → Honest Boundaries & Referee Q&A → 1-Sentence Takeaway + 4 Criterion Pillars)**.
  8. **Slides 16+ (`BACKUP SLIDE`, amber header)**: Technical verification details, page budget, or extended roadmap.
- **User 1-Line Starter Prompt**:
  > 按 `research-talk-ppt` 的 `cross-disciplinary` 预设做一份面向跨领域/本科生听众的科研汇报 PPT（15–17 页 + 2 页备份）：纯物理直观图不要生活比喻、用 `crop_pdf_evidence.py` 从 `<文献PDF目录>` 裁出双面红框证据墙、大白话中文主名配括号极简符号、原生上下标/OMML 公式。

---

## Preset 3 — `outline-and-ole-pack`（论文提纲 + 活体 Origin OLE 图集交付包）

- **When to use**: Delivering a clean figure-by-figure review deck to advisor /
  co-authors where every main plot must be double-clickable in PowerPoint via
  OriginPro (`Origin95.Graph` OLE).
- **Length**: **10–15 slides** (Cover + Outline + Fig. 1–N + Supp S1–SK + OPJU Inventory).
- **Default render route**: **Route B (`/ppt-master` Quick or Guided Mode, clean minimalist white theme) → mandatory handoff to `origin-ppt-ole`** (live OriginPro OLE requires `.pptx`).
- **Fixed Slide Spine**:
  1. **Slide 1 (Cover)**: Paper title, target journal, frozen dataset tag, OriginPro version tag.
  2. **Slide 2 (Physics-Driven Outline)**: 5-section outline anchored to `Fig. 1–N` & `S1–SK` + core tension + 4 tests.
  3. **Slides 3..(2+N) (Main Figures — 1 per slide)**:
     - Left (`65%` width): Exact aspect-ratio placeholder PNG (recorded in `ole_slots.json` with `[left, top, width, height]` in inches + target `.opju` graph name).
     - Right (`35%` width): Concise outline takeaways + verified EN/ZH figure caption.
  4. **Supplementary Slides (`S1–SK`)**: Clean 1-per-slide or 2-up supplementary figures + captions.
  5. **Final Slide (Self-Contained Asset & OPJU Inventory)**: Table mapping each Figure → `.opju` file → Graph window name → CSV source.
- **User 1-Line Starter Prompt**:
  > 按 `research-talk-ppt` 的 `outline-and-ole-pack` 预设，基于 `<提纲.md>`、`<final图目录>` 和 `<opju目录>` 生成提纲+图集汇报 PPT，并输出 `ole_slots.json` 紧接着调用 `origin-ppt-ole` 把主图替换为双击可编辑的活体 Origin95.Graph OLE。

---

## Preset 4 — `lab-meeting`（组会进展与决策推进）

- **When to use**: Weekly/bi-weekly group meeting reporting simulation/experiment
  progress, debugging anomalies, or aligning on the next research decision.
- **Length**: **8–14 main slides** + 2–5 backup slides.
- **Default render route**: **Route A (`Typst + Touying` PDF)** for fastest iteration; use Route B (`/ppt-master` Quick Mode) only if editable `.pptx` is requested.
- **Fixed Slide Spine**:
  1. **Slide 1 (Title + Bottom-Line Up Front)**: 1-sentence progress verdict & today's decision question.
  2. **Slide 2 (Last-Meeting Open Question / Hypothesis)**: Skip textbook intro; jump directly to the open physical question or blocker.
  3. **Slides 3–9 (Evidence & Counterfactual Checks)**: 1 exhibit per slide; explicitly include **negative results, anomalies, and failed checks** (never hide ugly curves).
  4. **Slide 10 (Diagnosis & Mechanism Synthesis)**: What is now ruled out vs. confirmed.
  5. **Slide 11 (Open Decisions & Next-Week Plan)**: 2–3 concrete options with trade-offs for advisor/group sign-off.
  6. **Backup Slides**: Full parameter tables, convergence logs, raw diagnostics.
- **User 1-Line Starter Prompt**:
  > 按 `research-talk-ppt` 的 `lab-meeting` 预设，整理 `<本周实验日志/结果目录>` 做一份 10 页组会进展 PPT（跳过基础背景，直接讲核心问题、反事实对照、异常排查和待拍板决策；走 Quick Mode 快速出片）。

---

## Preset 5 — `journal-club`（文献精读与批判性拆解）

- **When to use**: Presenting a single landmark or recent paper to the group and
  evaluating how its method/findings relate to our own research.
- **Length**: **10–14 main slides** + 2–4 backup slides.
- **Default render route**: **Route A (`Typst + Touying` PDF)**; use Route B (`/ppt-master` Quick or Guided Mode) only if editable `.pptx` is requested.
- **Fixed Slide Spine**:
  1. **Slide 1 (Cover)**: Paper title, full citation (`Author et al., Journal Year, DOI`), 1-sentence core claim.
  2. **Slide 2 (Problem & Historical Context)**: What gap the authors targeted (with red-box crop of their introduction claim).
  3. **Slides 3–4 (Method / Model Assumptions)**: Clean block diagram + explicit table of **key approximations & hidden assumptions**.
  4. **Slides 5–8 (3–4 Decisive Original Figures)**: Cropped verbatim at 300 DPI from the PDF via `crop_pdf_evidence.py` with red boxes on the decisive trends/numbers + source-traced Speaker Notes.
  5. **Slides 9–10 (Critical Audit)**: What holds up, what assumptions break in our regime, missing controls or unverified parameters.
  6. **Slide 11 (Direct Takeaway for Our Group)**: Concrete action — adopt, test against, or cite as contrasting regime.
- **User 1-Line Starter Prompt**:
  > 按 `research-talk-ppt` 的 `journal-club` 预设，精读 `<paper.pdf>` 做一份 12 页文献汇报 PPT：用 `crop_pdf_evidence.py` 裁出原论文核心图与红框证据，重点拆解它的隐含假设/局限性，并落脚到对我们课题的具体启发。

---

## Preset 6 — `conference-defense`（学术会议报告 / 开题与毕业答辩）

Two sizing sub-modes sharing the same rigorous spine:
- **`conference` sub-mode** (10–15 min): **10–14 main slides** + **4–8 hidden backup slides** (~1 min/slide; razor-sharp 20% hook/gap → 20% model → 45% 2–3 decisive results → 15% criteria).
- **`defense` sub-mode** (30–45 min): **25–35 main slides** + **10–20 hidden backup slides** organized by anticipated committee Q&A topic (prior-art red-box gap map → methodology/validation → 2–3 work packages → unified physical criteria & milestones + optional `ole_slots.json`).
- **Default render route**: Route A (`Typst + Touying`) to lock Ghost-Deck & PDF → escalate to Route B (`/ppt-master` Guided Mode) if venue/committee requires editable `.pptx`.
- **User 1-Line Starter Prompt**:
  > 按 `research-talk-ppt` 的 `conference-defense`（`<conference 15min / defense 35min>`）预设，基于 `<论文/开题材料>` 做一份正式汇报 PPT：严格执行结论式标题与 Ghost-Deck 逻辑检查，把次要推导和预判评委 Q&A 放进隐藏备份页，结尾页定格核心物理判据。

---

## Standardized `talk_blueprint.md` Handoff Template (Route A & Route B)

Always write this compact blueprint before rendering (Route A `Typst + Touying` or Route B `/ppt-master`):

```markdown
# Talk Blueprint: <Deck Title>

- **Preset**: `<storyline-publishability | cross-disciplinary | outline-and-ole-pack | lab-meeting | journal-club | conference-defense>`
- **Audience & Register**: `<domain specialists | cross-disciplinary / undergrad>` · `<ZH / EN / Bilingual>`
- **Target Duration & Budget**: `<X min>` · `<M main slides + B backup slides>`
- **Palette Contract**: `<origin_arch_a (#606060/#1B83FE/#FB4E48/#8B46C8) | lab_classic_quartet | custom>` on clean `#FFFFFF` canvas
- **Render Route**: `<Route A: Typst + Touying (default) | Route B: /ppt-master (Guided | Quick)>`
- **Origin OLE Post-Pass**: `<None | Yes -> see ole_slots.json>`

## Ghost-Deck Title Check (Read Titles Alone)
1. [Cover] <Title + 1-sentence thesis>
2. <Action Title stating causal takeaway #1>
3. <Action Title stating causal takeaway #2>
...
M. [Closing] <Action Title stating physical criteria / decision>
---
B1. [BACKUP] <Secondary derivation / Q&A defense #1>

## Per-Slide Spec

### Slide 2 — <Action Title>
- **Archetype**: `<Prior-Art Red-Box Wall | Physical Primer | Single-Exhibit Result | Comparison Table | Closing Criteria | Backup>`
- **Primary Exhibit (verbatim asset, never redraw)**: `<path/to/fig_or_crop.png>` (optional OLE slot: `opju=<file>, graph=<name>`)
- **Visible Text (≤ 3–4 short lines, native sub/superscripts)**:
  - <Point 1>
  - <Point 2>
- **Native OMML Equations**: `<LaTeX string, if any>`
- **Speaker Notes (Source-Traced)**:
  - Spoken flow: <2–3 sentences>
  - Provenance: <Fig./Table/CSV/script path + exact Author Year DOI>
```
