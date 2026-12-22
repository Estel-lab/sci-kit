#!/usr/bin/env python3
r"""
Offline Interactive HTML Figure Style / Palette / Layout Gallery Builder.

Zero external CDN dependencies. Produces a single self-contained HTML file with:
  - Mode 1: All schemes on one figure (grid comparison)
  - Mode 2: Side-by-side A/B compare with Swap button
  - Mode 3: Single scheme full gallery (all figures together)
  - 1-click Grayscale Print Simulation toggle (verifies B&W legibility)
  - Click-to-zoom Lightbox with keyboard navigation (Esc / Left / Right)
  - Color swatch chips with click-to-copy Hex
  - Automatic WSL file:// and \\wsl.localhost\... link printout

Config JSON schema:
{
  "title": "Paper 1 — Figure Architecture / Palette Candidates",
  "subtitle": "Round 1: Compare reasoning paths in grayscale before choosing colors",
  "stage": "architecture",
  "figures": [
    {"id": "Fig1", "label": "Fig. 1 — Concept & Motivation"},
    {"id": "Fig2", "label": "Fig. 2 — Spatial Cumulant Spiral"}
  ],
  "schemes": [
    {
      "id": "layoutA",
      "name": "Architecture A — Side-by-Side Matrix",
      "badge": "Recommended",
      "description": "Shared y-axis across 3 devices with compressed control strip.",
      "reading_path": "Top: shared comparison → Bottom: mechanism breakdown",
      "area_allocation": "Hero 60% / Control strip 15% / Summary 25%",
      "pros": ["Direct visual comparison on identical scale", "Zero wasted whitespace on flat control"],
      "cons": ["Slightly tighter horizontal tick spacing"],
      "swatches": [
        {"hex": "#606060", "label": "Baseline / Graded"},
        {"hex": "#1B83FE", "label": "Primary"},
        {"hex": "#FB4E48", "label": "Highlight"}
      ],
      "images": {
        "Fig1": "layoutA/Fig1.png",
        "Fig2": "layoutA/Fig2.png"
      }
    }
  ]
}
"""

from __future__ import annotations

import argparse
import html
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>__TITLE__</title>
<style>
  :root {
    --bg: #f6f7f9;
    --card: #ffffff;
    --border: #dfe3ea;
    --ink: #161b22;
    --muted: #59636e;
    --accent: #1b83fe;
    --accent-soft: #eaf3ff;
    --badge-bg: #161b22;
    --badge-fg: #ffffff;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
    background: var(--bg);
    color: var(--ink);
    line-height: 1.45;
  }
  header {
    position: sticky;
    top: 0;
    z-index: 50;
    background: rgba(255, 255, 255, 0.96);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border);
    padding: 12px 20px;
  }
  .header-top {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px 16px;
  }
  h1 { margin: 0; font-size: 18px; font-weight: 700; display: inline-flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .stage-pill {
    font-size: 11.5px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    letter-spacing: 0.02em;
  }
  .stage-pill.arch { background: #e8eefc; color: #1d4ed8; border: 1px solid #bfdbfe; }
  .stage-pill.palette { background: #e6f6ec; color: #15803d; border: 1px solid #bbf7d0; }
  .subtitle { color: var(--muted); font-size: 13px; margin: 2px 0 0; }
  .toolbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    margin-top: 10px;
  }
  .seg {
    display: inline-flex;
    background: #eef1f5;
    padding: 3px;
    border-radius: 8px;
    gap: 2px;
  }
  .seg button {
    border: none;
    background: transparent;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
    cursor: pointer;
  }
  .seg button.active {
    background: var(--card);
    color: var(--ink);
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.08);
  }
  select, .btn {
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--ink);
    padding: 6px 10px;
    border-radius: 6px;
    font-size: 13px;
    cursor: pointer;
  }
  .btn.active {
    background: #161b22;
    color: #ffffff;
    border-color: #161b22;
  }
  .controls-group {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    color: var(--muted);
  }
  main { padding: 18px 20px 48px; max-width: 1720px; margin: 0 auto; }
  .grid {
    display: grid;
    gap: 16px;
    grid-template-columns: repeat(auto-fit, minmax(460px, 1fr));
  }
  .grid.ab-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  @media (max-width: 960px) {
    .grid.ab-grid { grid-template-columns: 1fr; }
  }
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }
  .card-head {
    padding: 12px 14px 10px;
    border-bottom: 1px solid #eef1f5;
  }
  .card-title-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .card-title { font-size: 15px; font-weight: 700; margin: 0; }
  .badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    background: var(--badge-bg);
    color: var(--badge-fg);
  }
  .card-desc { font-size: 12.5px; color: var(--muted); margin: 4px 0 8px; }
  .arch-meta {
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin: 6px 0 8px;
    padding: 8px 10px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 7px;
    font-size: 12px;
  }
  .arch-row { color: #334155; }
  .arch-row strong { color: #0f172a; }
  .tradeoffs { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 2px; }
  .tag-pro, .tag-con {
    font-size: 11.5px;
    padding: 2px 7px;
    border-radius: 5px;
    line-height: 1.35;
  }
  .tag-pro { background: #ecfdf3; color: #067647; border: 1px solid #abefc6; }
  .tag-con { background: #fffaeb; color: #b54708; border: 1px solid #fedf89; }
  .swatches { display: flex; flex-wrap: wrap; gap: 6px; }
  .swatch {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 11.5px;
    padding: 2px 7px;
    border: 1px solid var(--border);
    border-radius: 999px;
    background: #fafbfc;
    cursor: pointer;
    user-select: none;
  }
  .swatch:hover { border-color: var(--accent); background: var(--accent-soft); }
  .dot {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    border: 1px solid rgba(0, 0, 0, 0.22);
    flex-shrink: 0;
  }
  .img-wrap {
    padding: 12px;
    background: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: zoom-in;
    min-height: 220px;
  }
  .img-wrap img {
    max-width: 100%;
    height: auto;
    display: block;
    transition: filter 0.15s ease;
  }
  body.grayscale-mode .img-wrap img,
  body.grayscale-mode #lb-img {
    filter: grayscale(100%) contrast(1.03);
  }
  .missing {
    color: #9a6700;
    background: #fff8c5;
    padding: 12px 16px;
    border-radius: 6px;
    font-size: 13px;
  }
  #lightbox {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 200;
    background: rgba(15, 19, 25, 0.88);
    align-items: center;
    justify-content: center;
    flex-direction: column;
    padding: 20px;
  }
  #lightbox.open { display: flex; }
  #lb-bar {
    width: 100%;
    max-width: 1480px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: #ffffff;
    margin-bottom: 10px;
    font-size: 14px;
  }
  #lb-img {
    max-width: 96vw;
    max-height: 86vh;
    background: #ffffff;
    border-radius: 6px;
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45);
  }
  #toast {
    position: fixed;
    bottom: 18px;
    right: 20px;
    background: #161b22;
    color: #ffffff;
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 12.5px;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.2s;
    z-index: 300;
  }
  #toast.show { opacity: 1; }
</style>
</head>
<body>
<header>
  <div class="header-top">
    <div>
      <h1>__TITLE____STAGE_PILL__</h1>
      <p class="subtitle">__SUBTITLE__</p>
    </div>
    <button id="btn-gray" class="btn" title="Simulate B&W print to check non-color legibility">
      Grayscale Print Preview: OFF
    </button>
  </div>
  <div class="toolbar">
    <div class="seg" id="mode-seg">
      <button data-mode="all-on-fig" class="active">All Schemes on 1 Fig</button>
      <button data-mode="ab">Side-by-Side A/B</button>
      <button data-mode="single">Single Scheme Full Gallery</button>
    </div>

    <div class="controls-group" id="ctrl-fig">
      <label for="sel-fig">Figure:</label>
      <select id="sel-fig"></select>
    </div>

    <div class="controls-group" id="ctrl-ab" style="display:none;">
      <label for="sel-a">Left A:</label>
      <select id="sel-a"></select>
      <button id="btn-swap" class="btn">⇄ Swap</button>
      <label for="sel-b">Right B:</label>
      <select id="sel-b"></select>
    </div>

    <div class="controls-group" id="ctrl-single" style="display:none;">
      <label for="sel-scheme">Scheme:</label>
      <select id="sel-scheme"></select>
    </div>
  </div>
</header>

<main id="content"></main>

<div id="lightbox">
  <div id="lb-bar">
    <span id="lb-caption"></span>
    <div style="display:flex;gap:8px;">
      <button id="lb-prev" class="btn">← Prev</button>
      <button id="lb-next" class="btn">Next →</button>
      <button id="lb-close" class="btn">Close (Esc)</button>
    </div>
  </div>
  <img id="lb-img" alt="Zoomed figure" />
</div>

<div id="toast"></div>

<script>
const DATA = __DATA_JSON__;

let mode = "all-on-fig";
let currentFig = DATA.figures[0]?.id || "";
let schemeA = DATA.schemes[0]?.id || "";
let schemeB = DATA.schemes[1]?.id || DATA.schemes[0]?.id || "";
let singleScheme = DATA.schemes[0]?.id || "";
let lbItems = [];
let lbIndex = 0;

const $ = (id) => document.getElementById(id);

function showToast(msg) {
  const t = $("toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => t.classList.remove("show"), 1600);
}

function copyHex(hex) {
  if (navigator.clipboard) {
    navigator.clipboard.writeText(hex).then(() => showToast("Copied " + hex));
  } else {
    showToast(hex);
  }
}

function escHtml(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function makeSwatches(swatches) {
  if (!swatches || !swatches.length) return "";
  return '<div class="swatches">' + swatches.map(sw =>
    `<span class="swatch" onclick="copyHex('${escHtml(sw.hex)}')" title="Click to copy ${escHtml(sw.hex)}">` +
    `<span class="dot" style="background:${escHtml(sw.hex)}"></span>` +
    `<strong>${escHtml(sw.hex)}</strong><span>${escHtml(sw.label || "")}</span></span>`
  ).join("") + "</div>";
}

function makeArchMeta(meta) {
  if (!meta) return "";
  const parts = [];
  if (meta.reading_path) {
    parts.push(`<div class="arch-row"><strong>Reading Path:</strong> ${escHtml(meta.reading_path)}</div>`);
  }
  if (meta.area_allocation) {
    parts.push(`<div class="arch-row"><strong>Area Allocation:</strong> ${escHtml(meta.area_allocation)}</div>`);
  }
  const tags = [];
  (meta.pros || []).forEach(p => tags.push(`<span class="tag-pro">+ ${escHtml(p)}</span>`));
  (meta.cons || []).forEach(c => tags.push(`<span class="tag-con">− ${escHtml(c)}</span>`));
  if (tags.length) {
    parts.push(`<div class="tradeoffs">${tags.join("")}</div>`);
  }
  return parts.length ? `<div class="arch-meta">${parts.join("")}</div>` : "";
}

function makeCard(title, badge, desc, swatches, imgSrc, captionForLb, archMeta) {
  const idx = lbItems.length;
  if (imgSrc) lbItems.push({ src: imgSrc, caption: captionForLb });
  const imgHtml = imgSrc
    ? `<div class="img-wrap" onclick="openLightbox(${idx})"><img src="${escHtml(imgSrc)}" loading="lazy" alt="${escHtml(captionForLb)}" /></div>`
    : `<div class="img-wrap"><div class="missing">Missing image for ${escHtml(captionForLb)}</div></div>`;
  return `
    <article class="card">
      <div class="card-head">
        <div class="card-title-row">
          <h2 class="card-title">${escHtml(title)}</h2>
          ${badge ? `<span class="badge">${escHtml(badge)}</span>` : ""}
        </div>
        ${desc ? `<p class="card-desc">${escHtml(desc)}</p>` : ""}
        ${makeArchMeta(archMeta)}
        ${makeSwatches(swatches)}
      </div>
      ${imgHtml}
    </article>`;
}

function render() {
  lbItems = [];
  const figObj = DATA.figures.find(f => f.id === currentFig) || DATA.figures[0];
  const root = $("content");

  $("ctrl-fig").style.display = (mode === "single") ? "none" : "inline-flex";
  $("ctrl-ab").style.display = (mode === "ab") ? "inline-flex" : "none";
  $("ctrl-single").style.display = (mode === "single") ? "inline-flex" : "none";

  if (mode === "all-on-fig") {
    const cards = DATA.schemes.map(sc =>
      makeCard(sc.name, sc.badge, sc.description, sc.swatches, sc.images[figObj.id], `${sc.name} — ${figObj.label}`, sc)
    ).join("");
    root.innerHTML = `<div class="grid">${cards}</div>`;
  } else if (mode === "ab") {
    const sA = DATA.schemes.find(s => s.id === schemeA) || DATA.schemes[0];
    const sB = DATA.schemes.find(s => s.id === schemeB) || DATA.schemes[0];
    const cards = [sA, sB].map((sc, k) =>
      makeCard(`${k === 0 ? "A: " : "B: "}${sc.name}`, sc.badge, sc.description, sc.swatches, sc.images[figObj.id], `${sc.name} — ${figObj.label}`, sc)
    ).join("");
    root.innerHTML = `<div class="grid ab-grid">${cards}</div>`;
  } else {
    const sc = DATA.schemes.find(s => s.id === singleScheme) || DATA.schemes[0];
    const header = `
      <div class="card" style="margin-bottom:16px;padding:12px 14px;">
        <div class="card-title-row">
          <h2 class="card-title">${escHtml(sc.name)}</h2>
          ${sc.badge ? `<span class="badge">${escHtml(sc.badge)}</span>` : ""}
        </div>
        ${sc.description ? `<p class="card-desc">${escHtml(sc.description)}</p>` : ""}
        ${makeArchMeta(sc)}
        ${makeSwatches(sc.swatches)}
      </div>`;
    const cards = DATA.figures.map(fig =>
      makeCard(fig.label, fig.id, fig.note || "", null, sc.images[fig.id], `${sc.name} — ${fig.label}`, null)
    ).join("");
    root.innerHTML = header + `<div class="grid">${cards}</div>`;
  }
}

function openLightbox(idx) {
  if (!lbItems.length) return;
  lbIndex = (idx + lbItems.length) % lbItems.length;
  $("lb-img").src = lbItems[lbIndex].src;
  $("lb-caption").textContent = `${lbItems[lbIndex].caption}  (${lbIndex + 1}/${lbItems.length})`;
  $("lightbox").classList.add("open");
}

function closeLightbox() { $("lightbox").classList.remove("open"); }

function init() {
  DATA.figures.forEach(f => {
    const opt = new Option(f.label, f.id);
    $("sel-fig").add(opt);
  });
  DATA.schemes.forEach(s => {
    $("sel-a").add(new Option(s.name, s.id));
    $("sel-b").add(new Option(s.name, s.id));
    $("sel-scheme").add(new Option(s.name, s.id));
  });
  $("sel-fig").value = currentFig;
  $("sel-a").value = schemeA;
  $("sel-b").value = schemeB;
  $("sel-scheme").value = singleScheme;

  $("mode-seg").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-mode]");
    if (!btn) return;
    mode = btn.dataset.mode;
    document.querySelectorAll("#mode-seg button").forEach(b => b.classList.toggle("active", b === btn));
    render();
  });
  $("sel-fig").addEventListener("change", (e) => { currentFig = e.target.value; render(); });
  $("sel-a").addEventListener("change", (e) => { schemeA = e.target.value; render(); });
  $("sel-b").addEventListener("change", (e) => { schemeB = e.target.value; render(); });
  $("sel-scheme").addEventListener("change", (e) => { singleScheme = e.target.value; render(); });
  $("btn-swap").addEventListener("click", () => {
    [schemeA, schemeB] = [schemeB, schemeA];
    $("sel-a").value = schemeA;
    $("sel-b").value = schemeB;
    render();
  });
  $("btn-gray").addEventListener("click", () => {
    const on = document.body.classList.toggle("grayscale-mode");
    $("btn-gray").classList.toggle("active", on);
    $("btn-gray").textContent = `Grayscale Print Preview: ${on ? "ON" : "OFF"}`;
  });

  $("lb-close").addEventListener("click", closeLightbox);
  $("lb-prev").addEventListener("click", () => openLightbox(lbIndex - 1));
  $("lb-next").addEventListener("click", () => openLightbox(lbIndex + 1));
  $("lightbox").addEventListener("click", (e) => { if (e.target.id === "lightbox") closeLightbox(); });
  document.addEventListener("keydown", (e) => {
    if (!$("lightbox").classList.contains("open")) return;
    if (e.key === "Escape") closeLightbox();
    if (e.key === "ArrowLeft") openLightbox(lbIndex - 1);
    if (e.key === "ArrowRight") openLightbox(lbIndex + 1);
  });

  render();
}

init();
</script>
</body>
</html>
"""


def detect_wsl_distro() -> str:
    return os.environ.get("WSL_DISTRO_NAME", "Ubuntu-26.04")


def infer_stage(config: Dict[str, Any], cli_stage: str | None) -> str:
    if cli_stage and cli_stage != "auto":
        return cli_stage
    cfg_stage = str(config.get("stage", "")).strip().lower()
    if cfg_stage in ("architecture", "palette"):
        return cfg_stage
    schemes = config.get("schemes") or []
    has_arch = any(
        s.get("reading_path") or s.get("area_allocation") or s.get("pros") or s.get("cons")
        for s in schemes
    )
    has_swatches = any(s.get("swatches") for s in schemes)
    if has_arch and not has_swatches:
        return "architecture"
    return "palette"


def build_gallery(config: Dict[str, Any], out_path: Path, cli_stage: str | None = None) -> Path:
    if not config.get("figures") or not config.get("schemes"):
        raise ValueError("Config JSON must contain non-empty 'figures' and 'schemes' lists.")

    stage = infer_stage(config, cli_stage)
    stage_pill = (
        '<span class="stage-pill arch">Round 1 · Architecture &amp; Layout</span>'
        if stage == "architecture"
        else '<span class="stage-pill palette">Round 2 · Palette &amp; Style</span>'
    )
    title = html.escape(str(config.get("title", "Figure Architecture & Palette Gallery")))
    subtitle = html.escape(str(config.get("subtitle", "Offline interactive comparison")))
    data_json = json.dumps(
        {
            "stage": stage,
            "figures": config["figures"],
            "schemes": config["schemes"],
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    rendered = (
        HTML_TEMPLATE.replace("__TITLE__", title)
        .replace("__STAGE_PILL__", stage_pill)
        .replace("__SUBTITLE__", subtitle)
        .replace("__DATA_JSON__", data_json)
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered, encoding="utf-8")
    return out_path.resolve()


def build_config_from_dir(
    root_dir: Path,
    out_path: Path,
    *,
    stage: str = "auto",
    title: str | None = None,
    subtitle: str | None = None,
) -> Dict[str, Any]:
    """Auto-discover scheme subfolders & figure images so users need zero boilerplate JSON."""
    img_exts = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
    root_abs = root_dir.resolve()
    out_dir = out_path.resolve().parent
    scheme_dirs = sorted(p for p in root_abs.iterdir() if p.is_dir() and not p.name.startswith("."))
    if not scheme_dirs:
        raise ValueError(f"No candidate scheme subdirectories found under {root_abs}")

    # Load built-in default_palettes.json to auto-attach swatches/metadata when folder names match
    presets_map: Dict[str, Dict[str, Any]] = {}
    presets_file = Path(__file__).resolve().parent.parent / "references" / "default_palettes.json"
    if presets_file.is_file():
        try:
            pdata = json.loads(presets_file.read_text(encoding="utf-8"))
            for pr in pdata.get("presets", []):
                presets_map[pr["id"].lower()] = pr
        except Exception:
            pass

    fig_ids: list[str] = []
    seen_figs: set[str] = set()
    schemes: list[Dict[str, Any]] = []

    for sd in scheme_dirs:
        imgs: Dict[str, str] = {}
        for f in sorted(sd.iterdir()):
            if f.is_file() and f.suffix.lower() in img_exts:
                fid = f.stem
                if fid not in seen_figs:
                    seen_figs.add(fid)
                    fig_ids.append(fid)
                imgs[fid] = Path(os.path.relpath(f.resolve(), out_dir)).as_posix()
        if not imgs:
            continue
        preset = presets_map.get(sd.name.lower())
        sc_obj: Dict[str, Any] = {
            "id": sd.name,
            "name": preset["name"] if preset else sd.name,
            "badge": preset.get("badge", "") if preset else "",
            "description": preset.get("description", "") if preset else "",
            "images": imgs,
        }
        if preset and stage != "architecture":
            sc_obj["swatches"] = preset.get("swatches", [])
        schemes.append(sc_obj)

    if not fig_ids or not schemes:
        raise ValueError(f"No figure images found inside subdirectories of {root_abs}")

    eff_stage = stage if stage in ("architecture", "palette") else (
        "palette" if any(s.get("swatches") for s in schemes) else "architecture"
    )
    return {
        "title": title or f"Figure Comparison — {root_abs.name}",
        "subtitle": subtitle or f"Auto-discovered {len(schemes)} scheme(s) x {len(fig_ids)} figure(s)",
        "stage": eff_stage,
        "figures": [{"id": fid, "label": fid} for fid in fig_ids],
        "schemes": schemes,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a zero-CDN offline interactive HTML comparison gallery for scientific figures."
    )
    src_grp = parser.add_mutually_exclusive_group(required=True)
    src_grp.add_argument("--config", type=Path, help="Path to gallery JSON config.")
    src_grp.add_argument("--from-dir", type=Path, help="Auto-discover <scheme>/<Fig>.png subdirectories without writing JSON.")
    parser.add_argument("--out", type=Path, required=True, help="Output HTML file path.")
    parser.add_argument(
        "--stage",
        choices=["auto", "architecture", "palette"],
        default="auto",
        help="Comparison stage badge (default: auto-detect from JSON or directory).",
    )
    parser.add_argument("--title", default=None, help="Optional gallery title override (with --from-dir).")
    parser.add_argument("--subtitle", default=None, help="Optional gallery subtitle override (with --from-dir).")
    args = parser.parse_args()

    if args.from_dir:
        config = build_config_from_dir(
            args.from_dir, args.out, stage=args.stage, title=args.title, subtitle=args.subtitle
        )
    else:
        config = json.loads(args.config.read_text(encoding="utf-8"))
    out_abs = build_gallery(config, args.out, cli_stage=args.stage)
    distro = detect_wsl_distro()
    abs_posix = out_abs.as_posix()
    wsl_file_url = f"file://wsl.localhost/{distro}{abs_posix}"
    win_path = "\\\\wsl.localhost\\" + distro + str(out_abs).replace("/", "\\")
    print(f"Gallery written: {out_abs}")
    print(f"  WSL browser URL : {wsl_file_url}")
    print(f"  Linux file://   : file://{out_abs}")
    print(f"  Windows UNC     : {win_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
