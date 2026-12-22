# 科研绘图高价值规则与 GitHub 开源生态速查手册

> 本文档系统梳理本地 `scientific-figure-editor`、`academic-figure-patterns` 以及 GitHub 上最值得复用的科研绘图 / OriginPro / PowerPoint OLE 开源工具与 Agent Skills，明确标出 **哪些规则已内置进 `paper-figure-style` / `origin-ppt-ole`**、**哪些保留手动按需深查**、以及 **哪些开源库值得按需安装**。

---

## 一、两大本地伴生 Skill 的高价值可复用规则

### 1. `scientific-figure-editor`（构图、减法、抗 AI Slop 与交接契约）

源文件：`/home/estel/.agents/skills/scientific-figure-editor/SKILL.md`、`references/composition.md`、`references/handoff.md`

| 模块 | 核心可执行规则 | 已内置到 `paper-figure-style`？ | 落地位置 / 使用方式 |
| :--- | :--- | :---: | :--- |
| **反 AI Slop 硬审计** | 逐一追问每个元素编码了什么；严禁无证据作用的卡片框、渐变、徽章、阴影、立体效果、装饰图标；**示意 / 解析 / 数值**三类图元必须用不同视觉语法区分；遮住颜色仍能认出对照吗？隐藏标题还能看出主比较吗？ | **已内置** | `SKILL.md` Stage 2b、`references/style-presets-and-semantics.md` §2、`build_style_gallery.py` 一键**灰度打印预览开关** |
| **真实论文参考图提取法** | 从获准打开的**真实期刊原图/PDF**提取空间配准与视觉基因（绝不看摘要或搜索缩略图拍脑袋）；明确记录"采纳什么关系、舍弃什么细节" | **已内置** | `SKILL.md` Stage 1a（只读子代理提取 Visual Style Sheet） |
| **OriginPro 五行交接契约** | 从定稿设计交接至 Origin 建模时，每图固化 5 项：**论点与边界**、**数据来源/单位/误差含义**（绝不从 PDF 反推猜数）、**目标印刷尺寸与面积分配**、**旧编号→新区块映射与图注变更**、**灰度/印刷验收标准** | **已内置** | `SKILL.md` Stage 4 交接清单 |
| **多版低成本构图对比** | 同一纸幅、同一证据集出 2–3 版草案（至少改变一项推理路径），按同一读图任务淘汰掩盖限制或读数困难的方案 | **部分内置** | `build_style_gallery.py` 同时支持"配色候选对比"与"2–3 版构图草案 A/B 对比" |
| **从正文反推删并面板（做减法）** | 逐面板追问"拿掉它会失去哪一步推断"，决定保留/合并/缩小/转补图，保留反例与负结果 | **保持协同分工** | 涉及大幅增删面板或重构全篇图数时，先调用 `scientific-figure-editor` 再进本 skill |

---

### 2. `academic-figure-patterns`（三层规则优先级、科学诚信门禁与反模式诊断）

源文件：`/home/estel/.agents/skills/academic-figure-patterns/SKILL.md`、`docs/ANTI_PATTERNS.md`、`docs/CHECKLIST.md`

| 模块 | 核心可执行规则 | 已内置到 `paper-figure-style`？ | 落地位置 / 使用方式 |
| :--- | :--- | :---: | :--- |
| **三层规则优先级（防审美绑架科学）** | **Tier 1 科学诚信（绝对不可违背）** > **Tier 2 设计默认** > **Tier 3 个人/期刊偏好**；永远不把个人品味包装成硬标准 | **已内置** | `SKILL.md` Stage 2b、`references/style-presets-and-semantics.md` §2 |
| **Tier 1 诚信红线** | ① 柱状图必须从 0 起步（窄区间改用点图+误差棒或差值图）；② 所有误差棒/阴影带标清定义（SD/SEM/95% CI）和样本量 $N$；③ 图中所有数值标注必须由数据脚本算出，禁止手填；④ 绝不隐藏失败/负结果/退化对照 | **已内置** | `SKILL.md` Stage 2b、`references/style-presets-and-semantics.md` §2 |
| **高频反模式清单（AP-06/07/18/19/21）** | ① **AP-06 配色混乱**（跨图不统一、红绿盲区）；② **AP-07 `plt.title()` 禁令**（论文图内部不写大标题，放进 caption）；③ **AP-18 图内写长句**（图内标签 ≤ 6 词、无动词、无冒号解释）；④ **AP-19 退化对照占满格**（平线/平凡对角对照压缩为窄条而非等面积大图）；⑤ **AP-21 借用/冗余编码**（全篇一张编码表：条件=颜色，机制/估计器=线型或灰色，不借色） | **已内置** | `SKILL.md` Stage 2b、`references/style-presets-and-semantics.md` §2 |
| **期刊图注风格分流（AP-14 修正）** | **物理/器件/APS/IOP/IEEE 期刊**（SST、JEM、PRL、APL、TED、IPT）：图注聚焦"画了什么与符号定义"，物理结论留在正文；**ML 顶会**（NeurIPS/ICML）：图注首句直给核心 takeaway | **已内置** | `SKILL.md` Stage 3、§2.7 |
| **先诊断失败层级再重画（AP-17）** | 用户反馈"图很乱/很廉价"时，先指明失效层级（语义撞色？缺基准对照？退化对照占地过大？文字拥挤？），确认后再针对该层改图，绝不盲目换配色或换图型 | **已内置** | `SKILL.md` Stage 2b 第 5 条 |
| **逐样本证据阶梯 & 图型模式库** | `SPEC_FIRST` 四问（论点/比较/编码/反事实）、`FORM_LADDER` 与 `patterns/`（决定散点/配对云/超出曲线/瀑布图等具体图型） | **保持协同分工** | 从零设计新图型或做逐样本可视化时，直接调用 `academic-figure-patterns` |

---

## 二、GitHub 开源工具与 Agent Skills 全景评估

按**与你工作流（Python 绘图 → 配色/审图 → OriginPro `.opju` → PowerPoint OLE）的匹配度**分为 4 类：

### A. 机械化审图与配色门禁（最值得直接吸收/安装）

| 仓库 | 地址 | 核心能力 | 怎么用 / 是否已吸收 |
| :--- | :--- | :--- | :--- |
| **`narenp12/figure-gate`** | `https://github.com/narenp12/figure-gate` | **21 项 Matplotlib 机械质检门禁**（13 FAIL / 8 WARN）：检查印刷尺寸下的最小字号（≥ 6 pt）、裁切与溢出、色盲安全（CVD）与 `check-palette` CLI | **核心色盲/灰度/WCAG 门禁已零依赖内置**进 `scripts/extract_palette.py --audit`；若想在 Python 绘图脚本里直接跑 21 项 Matplotlib 对象体检，可 `pip install figure-gate` |
| **`callumrollo/cmcrameri`** | `https://github.com/callumrollo/cmcrameri` | Fabio Crameri 感知均匀 + 色盲安全 + 灰度单调科学色图（`batlow`、`vik`、`roma`、`lipari` 等） | 2D 热图/云图/相图首选，彻底替代 `jet`/`rainbow`；`pip install cmcrameri` |

---

### B. OriginPro 自动化与 PowerPoint OLE 专项（同类最佳实践对照）

| 仓库 | 地址 | 核心能力 | 借鉴点 & 与你当前 Skill 的关系 |
| :--- | :--- | :--- | :--- |
| **`hzsci/ace-sci-origin`** | `https://github.com/hzsci/ace-sci-origin` (MIT) | 研理科研线开源 Codex Skill：以 Python/R 参考图为视觉契约 → 生成可编辑 Origin `.opju` → 通过 `copy_page("OLE")` 嵌入 PowerPoint → 执行**参考图 ↔ Origin ↔ PPT 三方交叉验收** | **思路与你完全同源！** 我们吸收了其**三方交叉验收（Python Final ↔ Native Origin ↔ PowerPoint OLE 渲染图）**机制；且我们的 `embed_origin_ole.py` 额外解决了实测踩坑（WSL UNC 本地暂存、Origin 先于 PPT 启动、`win32clipboard` 格式轮询、`Fig4` 级异常页自动 `win -d` 副本回退、每页保存防 `pres.Close()` COM 报错、ZIP `oleObject*.bin` 自动校验） |
| **`deliuou/originplot-skill`** | `https://github.com/deliuou/originplot-skill` | 基于 `originpro` 的可复现 Origin 绘图技能框架，强调"Python 做数据清洗/计算，Origin 做模板与出版级渲染导出（PNG/PDF/SVG/TIFF + `.opju` 归档）" | 与本地已有 `origin-publication-figures` 高度互补；保持"源数据表只读不可变 + 衍生计算表分离" |
| **`chenyuanfan0307/nature-figure-studio`** | `https://github.com/chenyuanfan0307/nature-figure-studio` | 科研绘图桌面应用 + Claude Code / Codex Skill，内置 Origin/OriginPro 自动化与多格式导出 | 可作界面交互与模板组织参考，无需重装重型桌面端 |
| **`originlab/Python-Samples`** | `https://github.com/originlab/Python-Samples` (MIT) | OriginLab 官方 `originpro` Python 示例库（数据交换、工作表/矩阵、多图层/链接轴/热图/图例、批量拟合模板、Project Explorer、图片导出） | **高价值代码范式已直接合并**进 [`references/originpro-official-patterns.md`](originpro-official-patterns.md)，并与 OriginPro 2027 实测避坑规则配对使用 |

---

### C. 期刊排版尺寸、风格表与多面板布局（Matplotlib 快速成稿利器）

| 仓库 | 地址 | 核心能力 | 推荐场景 |
| :--- | :--- | :--- | :--- |
| **`garrettj403/SciencePlots`** | `https://github.com/garrettj403/SciencePlots` | 一键切换 IEEE / Nature / Science / APS 风格（`plt.style.use(['science', 'ieee', 'no-latex'])`） | 快速起手标准四边内刻度/无网格物理期刊基线，再微调为你课题组 House Style |
| **`ml-research/tueplots`** | `https://github.com/ml-research/tueplots` | 精确按期刊/会议栏宽与正文点号计算 `figsize` 和 `rcParams`，保证最终印刷字号零缩放失真 | 写物理/AI 投稿图时从第一行代码锁定单栏（~89 mm）/双栏（~180 mm）物理尺寸 |
| **`quadbio/sci-figures`** | `https://github.com/quadbio/sci-figures` | Claude Code 插件 + `scifig` 包：毫米级布局（`add_axes_mm`）、Nature 规范、可编辑 Arial PDF (`fonttype=42`) 以及**独立并行版面审核 + 图注审核** | 我们吸收了其**毫米/英寸精确成图尺寸**与**独立只读审图子代理**机制 |
| **`rougier/scientific-visualization-book`** | `https://github.com/rougier/scientific-visualization-book` (BSD) | Nicolas Rougier 开源经典教材《Scientific Visualization: Python + Matplotlib》，含全套高级排版/字型/标注源码（非 pip 库，属源码与范式库） | **核心高级排版与标注范式已直接合并**进 [`references/advanced-layout-rougier.md`](advanced-layout-rougier.md)（非对称 `GridSpec`、`aspect=1` 齐边对齐、白描边直标/右侧排序引线、`ConnectionPatch` 侧栏放大、交叉曲线白底立交桥） |
| **`ChenLiu-1996/figures4papers`** | `https://github.com/ChenLiu-1996/figures4papers` | NeurIPS / ICML / Nature Machine Intelligence 等顶刊顶会真实 Python 绘图脚本集合 | 查找某种高级统计图/多面板图真实源码模板时直接检索参考 |
| **`maiani/figworks`** / **`gnwong/pyplotdesigner`** | `https://github.com/maiani/figworks` <br> `https://github.com/gnwong/pyplotdesigner` | `figworks`：把 Matplotlib + TeX + SVG 拼到精确物理页面网格；`pyplotdesigner`：可视化拖拽生成 Matplotlib 约束布局代码 | 复杂非对称多面板拼图（如 1 大图 + 3 小图 + 1 窄对照条） |

---

### D. 其他综合科研绘图 Agent Skills（按需借鉴，避免重复安装冲突）

- **`K-Dense-AI/scientific-agent-skills`**（`scientific-visualization` / `matplotlib`）：通用科学可视化规范、对比度检查、面向对象 Matplotlib API。
- **`TingxiYu/academic-figure-skill`**：Nature/Science/Cell (CNS) 规范与数据驱动选图。
- **`xiao-yuling/sci-figure`**：偏 Elsevier / 传统 SCI（Times 字体 + 全框外刻度）模板。
- **`davila7/claude-code-templates`**（`publication.mplstyle`）：即用型 `.mplstyle` 配置模板。

> **为什么不需要把这些 Skill 全装进 `.agents/skills/`？**  
> 过多定位重叠的绘图 Skill 会导致触发冲突和上下文膨胀。最佳组合是保持 **4 个职责正交的核心 Skill**：
> 1. **`scientific-figure-editor`** —— 构图、面板增删减法、读图动线；
> 2. **`academic-figure-patterns`** —— 从零选图型、逐样本可视化设计、反模式深查；
> 3. **`origin-publication-figures`** —— OriginPro 原生图层/工作表/字体/误差与成图工艺；
> 4. **`paper-figure-style`**（本 Skill）—— Round-1 架构 HTML → Round-2 配色 HTML（`extract_palette.py --audit`）→ 机械版面门禁（`audit_figure_layout.py`）→ 600 DPI 终稿与文稿色词同步；
> 5. **`origin-ppt-ole`** —— PowerPoint 批量实时双击可编辑 `Origin95.Graph` OLE 嵌入与三方验收。

---

## 三、已直接代码化落地的 3 个核心升级

1. **`scripts/extract_palette.py`（新增 `--audit` 机械门禁）**  
   - 借鉴 `narenp12/figure-gate`，零外部依赖实现：CIELAB $\Delta E_{76}$、三大色盲模拟（Protanopia / Deuteranopia / Tritanopia，Viénot/Machado 线性 RGB 矩阵）、黑白打印灰度亮度差 $|\Delta L^*|$、白色背景 WCAG 对比度审计；并自动给出"是否需叠加虚线/标记形状"的可操作建议。
2. **`scripts/build_style_gallery.py`（新增一键灰度打印预览 + 构图/配色双用）**  
   - 借鉴 `scientific-figure-editor` 的"遮住颜色仍能认出对照吗？"检查，在离线 HTML 对比页顶部加入 **`Grayscale Print Preview: ON/OFF`** 一键切换（主视图与 Lightbox 放大图同步生效），并支持点击色块直接复制 Hex。
3. **`scripts/embed_origin_ole.py`（融合 `hzsci/ace-sci-origin` 三方验收 + 实测避坑）**  
   - 支持批量 JSON 配置与单图 CLI、Linux/WSL 下 `--validate-only` 预检、`--audit-pptx` ZIP 字节级 OLE 核验、以及 `--export-qa-dir` 导出 PowerPoint 幻灯片 PNG，直接支撑 **Python Final ↔ Native Origin ↔ PowerPoint OLE** 三方交叉验收。
