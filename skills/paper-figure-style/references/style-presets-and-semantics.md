# Style Presets, Whole-Paper Color Semantics & Academic Palettes

## 1. Built-In Lab House Style Preset (SITP / HgCdTe APD DNA)

Distilled from published *Infrared Phys. Technol.* (2026), *IEEE Trans. Electron
Devices* (2026), and *Optics Letters* (2025) figures plus the user's OriginPro
reference plot:

### Geometry & Chrome ("Candidate C — IPT Inward-Tick Box")
- **Axes & Frame**: 4-sided closed thin black box (`0.72 pt`, `#111111` / `#222222`).
- **Ticks**: 4-sided mirrored **inward** major + minor ticks (compact insets use
  outward major ticks on opaque white background).
- **Gridlines**: **Zero** background gridlines; only sparse functional dashed
  reference lines (`y = 0`, `M = 2`, `-3 dB`) in charcoal `#606060`.
- **Legends & Typography**: Arial sans-serif, frameless legends (`frameon=False`),
  bare bold lowercase panel labels (`a`, `b`, `c`) outside top-left, crisp
  `1.25–1.35 pt` data lines.
- **No-Fill Rule for Comparison Densities & Schematics**: Analytical density
  comparisons use pure solid curves differentiated strictly by color (zero area
  fills); device/workflow schematics use clean pure-white outline-only blocks.

### Default Round-2 Candidate 1: Locked Origin 3-Primary Anchor + Architecture A
*(Machine-readable source of truth for both default candidates: [`default_palettes.json`](default_palettes.json).)*
| Role | Name | Hex | HSL | Primary Semantics (Architecture A) |
| :--- | :--- | :--- | :--- | :--- |
| **Primary 1** | PIN Charcoal | `#606060` | `(0°, 0%, 38%)` | Baseline, Gaussian, `log₁₀ M`, Local geometric ref, Graded device (0 anomaly) |
| **Primary 2** | Azure Blue | `#1B83FE` | `(212°, 99%, 55%)` | 3rd-order `γ₁`, `C₃`, Steep junction (`Derelle`), Upper bound, Primary branch `G₁` |
| **Primary 3** | Coral Red | `#FB4E48` | `(2°, 96%, 63%)` | Negative-kurtosis anomaly (`γ₂ < 0` exclusive in Fig. 3), Ionization dot, Suppressed tail, High-field `γ₂` |
| **Accent 4** | Amethyst Violet | `#8B46C8` | `(272°, 54%, 53%)` | `ENF (F)` & `C₄` (paired via `C₄ = γ₂(F−1)²`), Uniform-field device (`Uniform`), Secondary branch `G₂` |
| **Text / Frame** | Crisp Ink | `#111111` | `(0°, 0%, 7%)` | Axes spines, ticks, tick labels, axis titles, panel tags |

*Alternative single-complement 4th accents for the same 3 primaries:*
- **Emerald Green `#1CA35A`** — OriginPro Candy native 4th color (complement to `#FB4E48`).
- **Teal Jade `#009E8E`** — Exact 180° hue complement to `#FB4E48` (colorblind-safe).
- **Amber Gold `#E08A00`** — Exact 180° hue complement to `#1B83FE` (warm contrast).

---

## 2. Whole-Paper Semantic, Integrity & Anti-AI-Slop Audit Checklist

Enforce rules in strict 3-tier precedence (**Tier 1 Integrity > Tier 2 Design
Defaults > Tier 3 Taste**, adapted from `academic-figure-patterns` and
`scientific-figure-editor`):

### Tier 1 — Scientific Integrity (Hard Gates, Never Violate)
- [ ] **Honest axes**: Bar charts start at 0; zoomed axes only for position
  encodings (lines/dots); log/broken axes explicitly marked.
- [ ] **Defined uncertainty**: Every error bar / shaded band specifies *what* it
  is (SD, SEM, 95% CI, bootstrap) and *over what* ($N$ samples/seeds/sites).
- [ ] **Computed annotations only**: Every printed gap, threshold, or slope is
  computed directly from plotted data; never hand-type or guess numbers from a
  PDF.
- [ ] **No hidden negatives**: Failure cases, flat/null controls, and counterexamples
  stay visible (in main figure, compressed strip, or supplement).

### Tier 2 — Whole-Paper Color Semantics & Anti-AI-Slop
1. **Primary-First Rule**: Do the user's 3 primary colors carry 80–90% of visual
   weight across **every** figure (not just Fig. 1)? Every 2-curve or 3-curve
   panel should draw from the 3 primaries first.
2. **Zero Dual-Meaning Collisions**: Does any color mean *two different things*
   within the same figure?
   - *Classic trap*: Coloring Device 3 Red in panel `(c)` while also coloring
     `γ₂ < 0` anomaly dots Red in panels `(d)–(i)`.
   - *Fix*: Give the 3 devices 3 non-red colors (Blue / Charcoal / Violet) and
     reserve Red **exclusively** for the anomaly highlight across the entire
     figure.
3. **One Encoding Table Paper-Wide**: Assign fixed channels (`device/condition` =
   color, `theory/baseline/mechanism` = linestyle or marker shape, `estimator` =
   charcoal/dashed) and never borrow a reserved color for a different channel.
4. **Column vs. Row Coding in Multi-Panel Matrices**:
   - If rows show the *same physical quantity* on different axes (e.g., `γ₂(x)`
     and `γ₂(M)`), **color by column (device/condition)** so columns link 1-to-1
     to summary curves and tables.
   - Only color by row if each row represents a genuinely distinct physical
     quantity AND no column-comparison summary panel appears alongside.
5. **Cross-Figure Continuity**: Whenever the same device or coupled equation
   reappears across figures (e.g., Derelle 10 V `γ₂(x)` in Fig. 1c, 2f, 2g, 3d,
   3g; or `ENF` in Fig. 2a/d linked to `C₄ = γ₂(F−1)²` in Fig. 4b/c), keep the
   **exact same color mapping** across all figures.
6. **Anti-AI-Slop & Visual Hygiene**:
   - Zero `plt.title()` inside print figures (title belongs in caption);
   - No explanatory sentences inside panels (`≤ 6` words, no verbs, no colon
     explanations);
   - Zero decorative cards, shadows, gradients, badges, or 3D effects;
   - Distinct visual grammar for schematic vs. analytic vs. numerical data;
   - Compress degenerate control panels (flat line / trivial diagonal) into a
     narrow column/strip rather than an equal full-size cell;
   - **Grayscale + CVD mechanical gate**: Run `extract_palette.py --audit` and
     toggle Grayscale mode in the HTML gallery to confirm every curve pair is
     distinguishable by luminance or linestyle/marker even without color.
7. **Caption & Prose Sync**: After locking colors, deterministically grep every
   manuscript (`.md`/`.docx`) and presentation builder for stale color names.
   Match caption style to venue (Physics/Device journals: descriptive definitions
   in caption, takeaways in text; ML venues: takeaway lead sentence).

---

## 3. Standard Academic Reference Palettes & Open-Source GitHub Ecosystem

### Default Round-2 Candidate 2: Lab Classic Quartet (OL 2025 / IPT 2026 / TED 2026)
- **Muted print palette** (`default_palettes.json → lab_classic_quartet`):
  `#262626` (Charcoal), `#386CB0` (Steel Blue), `#C83232` (Lab Crimson),
  `#2D8A68` (Forest Emerald), `#8A6B9E` (Muted Plum).

### Additional Standard Reference Palettes (When Starting Fresh)
- **Okabe–Ito (Colorblind-Safe Categorical Gold Standard)**:
  `#000000`, `#E69F00` (Orange), `#56B4E9` (Sky Blue), `#009E73` (Bluish Green),
  `#0072B2` (Blue), `#D55E00` (Vermilion), `#CC79A7` (Reddish Purple).
- **Nature (NPG)**:
  `#E64B35`, `#4DBBD5`, `#00A087`, `#3C5488`, `#F39B7F`, `#8491B4`.
- **Paul Tol Bright**:
  `#4477AA`, `#EE6677`, `#228833`, `#CCBB44`, `#66CCEE`, `#AA3377`, `#BBBBBB`.
- **2D/3D Diverging Maps**: Prefer `RdBu` (`#A61C24` → `#F5F2F0` → `#1F5A99`)
  or Fabio Crameri's `cmcrameri` (`vik`, `roma`, `batlow`); never use `jet` or
  `rainbow`.

### Installed Scientific Palette Libraries (WSL & Windows Miniconda Ready)

Both `cmcrameri`, `palettable`, and `tol-colors` are preinstalled in WSL and Windows Miniconda (`winpy`):

```python
# 1. Perceptually uniform, CVD-safe & grayscale-monotonic colormaps (2D heatmaps/phase maps)
import cmcrameri.cm as cmc
import matplotlib.colors as mcolors
# Diverging (anchor zero on asymmetric ranges!)
im = ax.pcolormesh(X, Y, Z, cmap=cmc.vik, norm=mcolors.TwoSlopeNorm(vmin=-2, vcenter=0, vmax=10))
# Sequential: cmc.batlow, cmc.lipari, cmc.oslo

# 2. Paul Tol colorblind-safe discrete & continuous sets
import tol_colors as tc
colors = tc.tol_cset("bright")        # or "muted", "high-contrast", "vibrant"
cmap_div = tc.tol_cmap("BuRd")        # or "sunset", "PRGn"

# 3. Palettable unified catalog (ColorBrewer, Scientific, Carto, Tableau)
from palettable.colorbrewer.qualitative import Set2_8
from palettable.scientific.diverging import Roma_20
line_colors = Set2_8.mpl_colors
cmap_roma = Roma_20.mpl_colormap
```

### Curated Plotting Style & Pattern Libraries (Local + GitHub References)

| Category | Resource | Exact Usage / Location |
| :--- | :--- | :--- |
| **B1 · Journal style & exact column width** | **`SciencePlots`** + **`tueplots`** (installed in WSL) + bundled **`lab_house_c.mplstyle`** | Pair `tueplots.figsizes` (exact APS/IEEE/Nature mm width) with `plt.style.use("~/.agents/skills/paper-figure-style/references/lab_house_c.mplstyle")` (or `plt.style.use(["science", "ieee", "no-latex"])` baseline). |
| **B2 · Rougier Matplotlib corpus & recipes** | Local **`rougier-2021`** 20-chapter Markdown + upstream **`code/`** gallery | Local lookup: `python3 ~/src/sci-writing-craft/scripts/book_lookup.py -b rougier-2021 -q "<topic>"`; upstream full runnable scripts (`layout/`, `ornaments/`, `colors/`, `optimization/`, `showcase/`): `https://github.com/rougier/scientific-visualization-book/tree/master/code`. |
| **B3 · Claim-to-form patterns & real paper scripts** | Local **`/academic-figure-patterns`** + **`ChenLiu-1996/figures4papers`** | Claim → chart-form lookup: `~/.agents/skills/academic-figure-patterns/docs/CLAIM_TO_PATTERN.md`, `patterns/`, `examples/`; real top-venue Python figure scripts: `https://github.com/ChenLiu-1996/figures4papers`. |
| **Mechanical Matplotlib QA** | Bundled **`audit_figure_layout.py`** (inspired by `narenp12/figure-gate`) | `python3 ~/.agents/skills/paper-figure-style/scripts/audit_figure_layout.py --run-script plot.py --venue aps` (checks font floor, canvas clipping, text overlap, bar zero-origin). |
| **OriginPro & live OLE** | `origin-publication-figures` + `origin-ppt-ole` (`originlab/Python-Samples`, `hzsci/ace-sci-origin`) | Hand off approved layout & palette for native `.opju` rebuild and Windows COM `Origin95.Graph` OLE PowerPoint embedding. |
| **Multi-panel SVG/grid composer** | `maiani/figworks` / `gnwong/pyplotdesigner` | Optional external reference for complex physical-grid SVG+Matplotlib assembly. |
