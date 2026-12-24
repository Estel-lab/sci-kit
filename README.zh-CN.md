<div align="center">

# `science-pub`

**端到端科研论文 Agent Skill 合集与确定性脚本工具箱**

*物理论文写作铁律 · 两轮 HTML 科研绘图漏斗 · OriginPro 实时 OLE 嵌入 · 科研汇报 PPT 架构 · 四源先验文献与 BibTeX 防幻觉校验*

[English](README.md) | 简体中文

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Dual Harness](https://img.shields.io/badge/Harness-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Pi-2D8A68.svg)](#快速开始)

</div>

---

`science-pub` 是一套面向**物理、半导体器件、光学与计算科研工作流**的双端兼容 Agent Skill 插件与确定性脚本工具集。核心理念是把论文写作红线、科研图排版与配色决策、PPT 叙事与几何质检、以及 BibTeX 引文防幻觉检验固化为可执行脚本与门禁，而不是只靠大模型临场记忆。

## 核心设计理念

- **双端原生插件架构**：同时提供 `plugin.json`（**Antigravity** 原生插件）与 `.claude-plugin/plugin.json`（**Claude Code** 原生命名空间 `/science-pub:<skill>`），并同步建立 `~/.agents/skills/` 软链接兼容 **Codex / Pi**。
- **引用而非拷贝第三方 Skill**：所有外部与伴生技能统一登记在 [`dependencies.json`](dependencies.json) 中，绝不复制上游源码，确保 `npx skills` / `git pull` 持续干净升级；低频专用技能全部设置 `disable-model-invocation: true`，实现零常驻上下文负载。
- **确定性脚本兜底（Program First）**：图表字体越界/重叠、物理禁词与“报流水账式看图说话”、PPT 退化标题与纯 ASCII 数学公式、Origin OLE ProgID 完整性、以及 `.bib` 假文献，全部先过本地确定性脚本检查。

---

## 自有技能一览 (`skills/`)

| 技能 | 调用方式（Antigravity / Claude Code） | 核心能力与内置脚本 |
| :--- | :--- | :--- |
| **`science-pub`** | 手动（`/science-pub`） | 零常驻负载的统一总路由入口，一眼检索并分发全部自有技能、本地 CLI 与外部伴生技能。 |
| **`physics-paper-craft`** | 自动（`/science-pub:physics-paper-craft`） | 物理/器件论文 5 条铁律（因果驱动 Results、先直觉后公式、零图号复读、文献核验、严禁自造词）+ 50 分交付自评门禁 + [`audit_physics_prose.py`](skills/physics-paper-craft/scripts/audit_physics_prose.py) 自动初筛脚本。 |
| **`paper-figure-style`** | 自动（`/science-pub:paper-figure-style`） | **两轮 HTML 对比漏斗**：**Round-1 灰度架构对比**（内置反单一折线门禁与 `D → T → R → M → B` 异构图型规范）→ **Round-2 配色对比**（自动预置 [`default_palettes.json`](skills/paper-figure-style/references/default_palettes.json) 常用方案 + 一键灰度打印预览）→ [`audit_figure_layout.py`](skills/paper-figure-style/scripts/audit_figure_layout.py) 对象级/栅格质检 → 600 DPI 导出与正文颜色词同步。内置 [`lab_house_c.mplstyle`](skills/paper-figure-style/references/lab_house_c.mplstyle)、[`extract_palette.py`](skills/paper-figure-style/scripts/extract_palette.py) 与 [`build_style_gallery.py`](skills/paper-figure-style/scripts/build_style_gallery.py)。 |
| **`origin-ppt-ole`** | 自动（`/science-pub:origin-ppt-ole`） | Windows COM 批量将 `.opju` 图形以**双击可编辑 `Origin95.Graph` 实时 OLE 对象**嵌入 `.pptx`（[`embed_origin_ole.py`](skills/origin-ppt-ole/scripts/embed_origin_ole.py)），内置 WSL→Windows Temp 暂存、剪贴板轮询、`win -d` 恢复、ZIP ProgID 核验与三向视觉 QA。 |
| **`research-talk-ppt`** | 自动（`/science-pub:research-talk-ppt`） | **一页一结论（One Slide, One Claim）** 与 Ghost-Deck 逻辑测试、6 套实战汇报场景预设（[`scene-presets.md`](skills/research-talk-ppt/references/scene-presets.md)）、300 DPI 原文红框裁图脚本（[`crop_pdf_evidence.py`](skills/research-talk-ppt/scripts/crop_pdf_evidence.py)）、自动化 `.pptx` 质检与备份页一键隐藏脚本（[`audit_pptx_deck.py`](skills/research-talk-ppt/scripts/audit_pptx_deck.py)），以及 `ppt-master` Guided Mode 无缝交接。 |

### 插件命名空间子命令（`/science-pub:<cmd>`，零常驻负载）

在 Antigravity CLI 或 Claude Code 中输入 `/science-pub` 即可下拉补全 10 个插件专属短子命令（全部 `disable-model-invocation: true`，不软链至 `~/.agents/skills/` 以保留 `/science-pub:` 命名空间）：

`/science-pub:paper` · `/science-pub:figure` · `/science-pub:ole` · `/science-pub:talk` · `/science-pub:doc` · `/science-pub:prior-art` · `/science-pub:lint` · `/science-pub:review` · `/science-pub:rebuttal` · `/science-pub:doctor`

---

## 自有命令行工具 (`bin/`)

### 1. `oa-prior-art` — 纯标准库四源文献检索、BibTeX 导出与防幻觉校验

零第三方 Python 依赖，聚合查询 **OpenAlex**、**Crossref**、**arXiv** 与 **NASA ADS**（覆盖 APS/AIP/IOP/SPIE 物理经典与摘要），支持自动跨源去重。

```bash
# 四源聚合先验检索（2020 年以后）
oa-prior-art --source all --search "HgCdTe avalanche photodiode excess noise" --year-from 2020 --n 6

# 按 DOI 获取权威元数据并直接输出可粘贴的 BibTeX
oa-prior-art --doi 10.1109/t-ed.1966.15651 --bibtex

# 整份 .bib 防幻觉核验（输出 PASS / WARN / MISMATCH / NOT_FOUND 报告）
oa-prior-art --verify-bib refs.bib --bib-report bib_audit.md
```

> **可选 NASA ADS Token 配置**：在 [NASA ADS 设置页](https://ui.adsabs.harvard.edu/user/settings/token) 免费申请 Token，设置环境变量 `ADS_API_KEY` 或写入 `~/.config/oa-prior-art/ads_token`（建议 `chmod 600`）。不配 ADS Token 时，OpenAlex / Crossref / arXiv 三源依然开箱即用。

### 2. `lint-manuscript` — 统一手稿静态检查入口

封装 [`Estel-lab/sci-writing-craft`](https://github.com/Estel-lab/sci-writing-craft)，一键串联 `prose_audit`（含未决占位符门禁）、**Vale**（7 条 STEM/APS 规则）与 **ChkTeX**。

```bash
lint-manuscript path/to/draft.md
lint-manuscript path/to/manuscript.tex --format json
```

如本地 `sci-writing-craft` 不在 `~/src/sci-writing-craft`，可通过环境变量 `SCI_WRITING_CRAFT_DIR` 指定路径。

### 3. `audit-submission` — 投稿打包前跨文件确定性总检

纯标准库跨文件检查器（支持 `.tex` / `.md` + `.bib` + 插图目录）：自动核对 `\cite`↔`.bib` 双向完整、`\ref`↔`\label` 闭环与重复标签、插图存在性与位图 DPI 下限（默认 `300`）、反复出现却未展开的缩写、残留占位符，以及可选的 **APS PRL 官方等效词数（≤3,750）与摘要字符数（≤600）预算检查（`--venue prl`）**、**物理符号碰撞规则检查（`--symbol-map`）**。

```bash
audit-submission manuscript.tex --venue prl --symbol-map symbols.json --min-dpi 300
audit-submission draft.md --bib refs.bib --json
```

### 4. `sync-metrics`、`lint-talk-typ`、`rev-diff` 与 `pan-docx` — 单源数字绑定与修订闭环

- **`sync-metrics`**（`metrics.json` → `metrics.tex` / `metrics.typ` + `--verify`）：把实验数据导出为只读 LaTeX/Typst 宏并反查过时手抄数字。
- **`lint-talk-typ`**：`<0.1 s` Typst/Touying 幻灯片预检（拦截 Markdown `**粗体**`、数学内 `\ ` 误换行、裸 ASCII 下标、失效 `#image`、禁用词与 `--check-crops` 裁图边缘串色）。
- **`rev-diff`**：纯标准库提取导师 Word 批注直接生成 `audit_rebuttal.py` 跟踪表（`rev-diff docx-comments reviewed.docx -o rr_tracker.csv`），并封装 `latexdiff` 一键生成红蓝修订对比（`rev-diff tex old.tex new.tex -o diff.tex --pdf`）。
- **`audit-visual`**：统一两档渲染后视觉 QA 门禁（`--profile slide|doc|figure|ole`，`PyMuPDF + PIL/numpy`）：草稿期 `<0.5 s` 纯脚本挡住缺字豆腐块、页面/边裁切、空白/OLE 占位图标、图像拉伸变形、严重文字重叠并标记疑似页（零 LLM 看图）；终稿期 `--sheet` 启用 `.qa_cache/` 增量哈希跳过并生成网格拼图供只读子代理快扫（幻灯片/Word 用 `flash`，投稿图/OLE 用 `inherit`）。
- **`pan-docx` / `audit-docx-omml` / `word2pdf`**：单源 `.tex`/`.md` 转原生 `STIX Two Math` OMML Word 文档、草稿期 `<0.1 s` 零 Word COM 预检，以及终稿 `--qa-final` 单次真 Word 导出直连 `audit-visual` 拼图复核。

---

## 常用脚本示例

```bash
# 科研图对比画廊：零 JSON 扫描目录，自动生成 Round-1 架构 / Round-2 配色 HTML（带灰度预览）
python3 skills/paper-figure-style/scripts/build_style_gallery.py \
  --from-dir ./fig_candidates --stage auto --out ./gallery.html

# 科研图质检：直接运行 Matplotlib 脚本并校验字号下限、边界裁切、文字/图例重叠与柱状图零起点
python3 skills/paper-figure-style/scripts/audit_figure_layout.py \
  --run-script plot_fig2.py --png fig2.png --min-font 7.0

# 物理论文初筛：检测"Fig. X shows"流水账起句、禁用自造词、高密度无锚点小数与过度防御套话
python3 skills/physics-paper-craft/scripts/audit_physics_prose.py manuscript.md

# 汇报 PPT 质检：检测 Ghost-Deck 退化标题、ASCII 数学公式、越界/重叠、讲稿覆盖，并隐藏第 15 页起备份页
python3 skills/research-talk-ppt/scripts/audit_pptx_deck.py talk.pptx --hide-backups-from 15

# 文献 PDF 原图 300 DPI 高清红框裁切
python3 skills/research-talk-ppt/scripts/crop_pdf_evidence.py paper.pdf \
  --page 3 --crop 0.08,0.10,0.92,0.52 --box 0.15,0.20,0.85,0.75 \
  --label "McIntyre (1966) IEEE TED" --out ref_fig.png
```

---

## 快速开始

### 1. 克隆并建立本地链接（Linux / WSL / macOS）

```bash
git clone https://github.com/Estel-lab/science-pub.git ~/src/science-pub
cd ~/src/science-pub
bash scripts/link_local.sh
```

`link_local.sh` 会自动完成：
1. 挂载 Antigravity 插件：`~/.gemini/config/plugins/science-pub`。
2. 将 5 个自有技能软链至 `~/.agents/skills/`（Codex / Claude Code / Pi / Antigravity 共享）。
3. 将 `bin/oa-prior-art` 和 `bin/lint-manuscript` 软链至 `~/.local/bin/`。

在 **Claude Code** 中可直接加载本仓库作为插件（自动识别 `.claude-plugin/plugin.json` 并启用 `/science-pub:<skill>` 命名空间）。

### 2. 可选 Python 科学绘图与 PPT 依赖

核心工具（`oa-prior-art`、`extract_palette.py`、`build_style_gallery.py`、`audit_physics_prose.py`）仅依赖 Python 标准库；如需完整开启科研配色库、Matplotlib 对象质检与 PDF/PPTX 工具，安装：

```bash
pip install matplotlib pymupdf python-pptx lxml pillow pyyaml \
            cmcrameri palettable tol-colors SciencePlots tueplots
```

如在 Windows/WSL 下使用实时 OriginPro OLE 嵌入（`origin-ppt-ole`），请在 Windows 侧 Python（如 Miniconda）安装 `originpro` 与 `pywin32`（需本机已装 OriginPro 与 PowerPoint）。

### 3. 运行全栈健康体检

```bash
python3 scripts/doctor.py
# 若在 WSL 下同时校验 Windows Miniconda + OriginPro COM 环境：
python3 scripts/doctor.py --check-win
```

---

## 引用的外部与伴生技能

`science-pub` 通过 [`dependencies.json`](dependencies.json) 与以下外部技能协同工作（不拷贝第三方源码）：

- **伴生仓库**：[`Estel-lab/sci-writing-craft`](https://github.com/Estel-lab/sci-writing-craft) — IMRaD 写作蓝图、APS/LaTeX 静态检查、本地教材速查、投稿/审稿/返修手册。
- **自动协同技能**：`pptx`、`origin-publication-figures`、`academic-humanizer`、`paper-fetch`、`docx`、`llm-wiki`。
- **手动按需技能**（*零常驻上下文负载，输入 `/技能名` 触发*）：`/ppt-master`（`hugohe3/ppt-master`，Route B 可编辑 `.pptx`）、`/seaslides-typst-slides-skill`、`/tylina`、`/typst-science`、`/prl-paper-style`、`/journal-abbrev`、`/semanticscholar-skill`、`/figgenie-paper-diagram`、`/scientific-figure-editor`、`/academic-figure-patterns`、`/gorden-ppt-skill`。

---

## 仓库目录结构

```text
science-pub/
├── plugin.json                         # Antigravity 插件清单
├── .claude-plugin/plugin.json          # Claude Code 插件清单 (/science-pub:<skill>)
├── dependencies.json                   # 引用的外部/伴生技能清单
├── bin/
│   ├── oa-prior-art                    # 四源先验文献检索 + BibTeX 导出与校验
│   ├── lint-manuscript                 # 统一手稿静态检查封装
│   ├── lint-talk-typ                   # Typst/Touying 幻灯片与裁图边缘串色预检
│   ├── sync-metrics                    # 单源 metrics.json -> LaTeX/Typst 宏与过时数字检查
│   ├── rev-diff                        # Word 批注提取 -> R&R CSV 与 latexdiff 封装
│   ├── audit-submission                # 跨文件投稿、PRL 等效词预算与符号碰撞总检
│   ├── pan-docx                        # 单源 .tex/.md -> 原生 OMML Word + PDF 流水线
│   ├── audit-docx-omml                 # 极速 Word XML/OMML/三线表预检
│   └── word2pdf                        # Windows 真 Microsoft Word COM PDF 导出
├── templates/
│   ├── revtex_prl_4page.tex            # APS REVTeX 4.2 四页 PRL Letter 骨架模板
│   ├── ucas_article.tex                # 学术 LaTeX 文章模板
│   ├── touying_talk.typ                # Route A Typst + Touying 16:9 汇报模板
│   ├── modern_report.typ               # 默认现代无衬线黑体极速科研报告/笔记模板
│   ├── ucas_note.typ                   # 正式 UCAS 2022 宋体首行缩进推导/报告模板
│   └── {ucas,academic}_reference.docx  # 原生 Word 排版参考样式
├── scripts/
│   ├── link_local.sh                   # 插件、~/.agents/skills 与 ~/.local/bin 链接脚本
│   └── doctor.py                       # 全栈环境与脚本健康检查
└── skills/
    ├── science-pub/                        # 手动总路由 (/science-pub)
    ├── physics-paper-craft/            # 物理论文 5 条铁律 + 个人语感校准模板 + 初筛/返修审计
    ├── paper-figure-style/             # 两轮 HTML 漏斗、默认配色、mplstyle、布局/缺字形审计
    ├── origin-ppt-ole/                 # Windows COM 实时 Origin95.Graph OLE 嵌入器
    └── research-talk-ppt/              # Route A Typst + Route B ppt-master、红框裁图、PPTX 质检
```

---

## 开源许可

本仓库原创技能、脚本与配置文件采用 [MIT License](LICENSE) 开源。`dependencies.json` 中引用的第三方技能以及参考文献方法论均归各自原作者与版权方所有。
