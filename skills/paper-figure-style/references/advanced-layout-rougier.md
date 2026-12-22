# Advanced Publication Layout & Typography Playbook (Nicolas Rougier Patterns)

> Distilled from Nicolas P. Rougier's open-access book & BSD-licensed code repository
> [`rougier/scientific-visualization-book`](https://github.com/rougier/scientific-visualization-book) (11.7k★).
> Note: This repo is a **reference book + standalone Matplotlib script corpus**, NOT a `pip`-installable library.
> Use these verified recipes in **Stage 2–3** whenever a figure needs asymmetric multi-panel grids, clean callouts, crossing-curve separation, or millimeter-grade typography before OriginPro reconstruction.

---

## 1. Exact Physical Sizing & Asymmetric `GridSpec` Alignment

Never design at Matplotlib's default `(6.4, 4.8)` and rescale later. Convert journal column widths directly from millimeters/centimeters:

```python
MM = 1.0 / 25.4
# Single column: 85–89 mm; 1.5 column: 120–140 mm; double column: 170–183 mm
fig = plt.figure(figsize=(178 * MM, 118 * MM), constrained_layout=True)
```

### Explicit Spacer Rows/Columns & Flush `aspect=1` Ratios
From `code/layout/complex-layout.py` and `code/layout/layout-aspect.py`:
- Insert explicit narrow spacer tracks (e.g., `height_ratios=[1, 0.25, 1, 1]`) instead of hacking global `hspace` across heterogeneous panels.
- Place dedicated frameless legend / schematic header blocks in their own `GridSpec` cells (`frameon=False, xticks=[], yticks=[]`).
- When combining `aspect=1` panels of different sizes (`width_ratios=[1, 2], height_ratios=[1, 2]`), match their data spans (`xmax=2, ymax=2`) to the grid ratio so axes borders align **flush with zero ragged whitespace**:

```python
gs = fig.add_gridspec(
    nrows=2, ncols=2, width_ratios=[1, 2], height_ratios=[1, 2]
)
ax00 = fig.add_subplot(gs[0, 0], aspect=1)           # xlim=(0,1), ylim=(0,1)
ax10 = fig.add_subplot(gs[1, 0], aspect=1)           # xlim=(0,1), ylim=(0,2)
ax01 = fig.add_subplot(gs[0, 1], aspect=1)           # xlim=(0,2), ylim=(0,1)
ax11 = fig.add_subplot(gs[1, 1], aspect=1)           # xlim=(0,2), ylim=(0,2)
```

---

## 2. White-Halo Callouts & Non-Crossing Side Annotations

### Direct In-Plot Labels Floating Over Dense Data
From `code/ornaments/annotation-direct.py` — stroke **both** the text AND its arrow with a crisp `2 pt` white halo so labels remain razor-sharp over dense scatter clouds or curves:

```python
import matplotlib.patheffects as pe

halo = [pe.Stroke(linewidth=2.0, foreground="white"), pe.Normal()]
ann = ax.annotate(
    "Peak A",
    xy=(px, py), xycoords="data",
    xytext=(0, 16), textcoords="offset points",
    ha="center", fontsize=8,
    arrowprops=dict(arrowstyle="->", shrinkA=0, shrinkB=4, color="#111111", lw=0.75),
)
ann.set_path_effects(halo)
ann.arrow_patch.set_path_effects(halo)
```

### Sorted Right-Margin Side Labels (Zero Crossing Leader Lines)
From `code/ornaments/annotation-side.py` — always sort target points top-to-bottom (`np.argsort(Py)[::-1]`) before laying out an aligned right-margin label column so connector arrows never tangle:

```python
order = np.argsort(Py)[::-1]
Px, Py = Px[order], Py[order]
y0, dy = 0.85, 0.16
for i, (x, y) in enumerate(zip(Px, Py)):
    ann = ax.annotate(
        labels[i],
        xy=(x, y), xycoords="data",
        xytext=(x_right_margin, y0 - i * dy), textcoords="data",
        va="center", fontsize=8,
        arrowprops=dict(
            arrowstyle="->", color="#111111", lw=0.75, shrinkA=4, shrinkB=4,
            connectionstyle="arc,angleA=0,angleB=0,armA=-60,armB=0,rad=0",
        ),
    )
    ann.arrow_patch.set_path_effects(halo)
```

---

## 3. Clean Side-Strip Zoom Panels via `ConnectionPatch`

From `code/ornaments/annotation-zoom.py` — instead of dropping opaque floating insets on top of data, dedicate a narrow side column in `GridSpec` for zoom boxes and link each dashed ROI `Rectangle` cleanly across axes:

```python
from matplotlib.patches import Rectangle, ConnectionPatch

rect = Rectangle((x - dx, y - dy), 2 * dx, 2 * dy,
                 ec="#111111", fc="none", ls="--", lw=0.75)
ax_main.add_patch(rect)

con = ConnectionPatch(
    xyA=(x, y), coordsA=ax_main.transData,
    xyB=(0.0, 0.5), coordsB=ax_zoom.transAxes,
    patchA=rect, linestyle="--", linewidth=0.75, arrowstyle="->",
)
fig.add_artist(con)
```

---

## 4. Crossing-Curve Overpasses, Hero-vs-Family & Direct Peak Labeling

From `code/ornaments/bessel-functions.py`:
1. **White-cased overpass strokes**: When 4+ curves weave across each other, draw a white under-stroke (`lw = curve_lw + 1.0`) at the same `zorder` directly beneath each colored curve so crossings read cleanly like circuit overpasses.
2. **Hero-vs-Gray family hierarchy**: When showing a parameter sweep (e.g., 6 biases or thicknesses), highlight only the hero curve in primary color (`lw=1.5`) and step background family members along neutral grays (`"0.35"` → `"0.78"`).
3. **Direct peak/endpoint labeling**: Label curves directly at their local maximum (`k = np.argmax(y)`) or right endpoint instead of forcing readers to bounce back and forth to a 6-row legend.
4. **Hollow white-filled markers & marginal rug ticks**: Mark roots/thresholds with `facecolor="white", edgecolor=color, zorder=20` and optionally project event positions onto the axis edge via `marker="|", clip_on=False`.

```python
for i, (y, col, lw, lab) in enumerate(series):
    z = 10 - i
    ax.plot(x, y, color="white", lw=lw + 1.1, zorder=z, clip_on=False)
    ax.plot(x, y, color=col, lw=lw, zorder=z, clip_on=False)
    k = int(np.argmax(y))
    ax.text(x[k], y[k] + dy, lab, color=col, ha="center", va="bottom", fontsize=8)
```

---

## 5. Crisp `zorder` & Typographic Hierarchy

- **Strict `zorder` stack**:
  - `0.5` — zero/threshold dashed reference lines (`#606060`, `lw=0.75`)
  - `1.0–2.0` — uncertainty bands / pale background scatter clouds
  - `3.0–8.0` — secondary curves → primary hero curves (with optional white overpass halo)
  - `15.0–25.0` — hollow highlight markers, anomaly dots, direct text & arrow annotations
- **Typography discipline**:
  - Keep one sans-serif family (`Arial` / `Helvetica` / `Roboto Condensed`), never mix serif & sans-serif randomly.
  - Embed editable vector fonts (`pdf.fonttype = 42`, `svg.fonttype = "none"`).
  - Minimum printed font size `≥ 6 pt` (APS/IOP/IEEE target `7–8 pt` ticks, `8–9 pt` axis titles, `9–10 pt` bold panel letters).
  - Differentiate hierarchy via **weight + size** (bold panel tags, regular axis titles, crisp slightly lighter tick numerals) rather than garish boxes or borders.
