// Modern Compact Sans-Serif Technical Report / Research Note Template (Typst, zero third-party packages)
// Fonts: Liberation Sans + Noto Sans CJK SC (true multi-weight bold, zero fake-stroke hacks, sandbox-safe)
// Vertical rhythm: intra-para leading (0.48em) < list/enum gap (0.74em) ≈ H2 below (0.74em) < inter-para (1.05em) < H2 above (1.38em)
//
// Compile:
//   typst compile templates/modern_report.typ templates/modern_report.pdf
//   lint-talk-typ my_report.typ --profile doc --no-tone-check --compile my_report.pdf

#let c-ink    = rgb("#111111")
#let c-body   = rgb("#22262A")
#let c-muted  = rgb("#5A626A")
#let c-rule   = rgb("#D4DAE1")
#let c-accent = rgb("#005AB5")
#let c-dark-b = rgb("#003A75")
#let c-alert  = rgb("#DC3220")
#let c-teal   = rgb("#007F72")
#let c-tint   = rgb("#F4F8FD")
#let c-warm   = rgb("#FDF6F5")

#let f-sans = ("Liberation Sans", "Noto Sans CJK SC", "Droid Sans Fallback")
#let f-mono = ("DejaVu Sans Mono", "Noto Sans Mono CJK SC", "Liberation Mono")

#let modern-report(
  title: "",
  eyebrow: none,
  meta: none,
  header-left: "",
  header-right: "",
  footer-left: "",
  accent: c-accent,
  heading-numbering: none,
  body,
) = {
  let dark-accent = if accent == c-accent { c-dark-b } else { accent }

  set document(title: title)
  set page(
    paper: "a4",
    margin: (top: 22mm, bottom: 20mm, x: 19mm),
    fill: white,
    header: context {
      if counter(page).get().first() > 1 and (header-left != "" or header-right != "") {
        set text(font: f-sans, size: 8.2pt, fill: c-muted)
        grid(
          columns: (1fr, auto),
          [#header-left],
          [#header-right],
        )
        v(-4pt)
        line(length: 100%, stroke: 0.45pt + c-rule)
      }
    },
    footer: context {
      set text(font: f-sans, size: 8.2pt, fill: c-muted)
      line(length: 100%, stroke: 0.45pt + c-rule)
      v(3pt)
      grid(
        columns: (1fr, auto),
        [#footer-left],
        [第 #counter(page).display("1 / 1", both: true) 页],
      )
    },
  )

  // Compact screen-friendly body: 9.8pt Noto Sans CJK SC + unified ascender/descender box
  set text(
    font: f-sans,
    size: 9.8pt,
    fill: c-body,
    lang: "zh",
    region: "CN",
    top-edge: "ascender",
    bottom-edge: "descender",
  )
  set par(leading: 0.48em, spacing: 1.05em, justify: true)
  set list(spacing: 0.74em, tight: false)
  set enum(spacing: 0.74em, tight: false)

  // Native bold via multi-weight Noto Sans CJK SC + Liberation Sans
  show strong: set text(weight: "bold", fill: c-ink)

  // Equations
  set math.equation(numbering: "(1)")
  show math.equation.where(block: true): set block(above: 9pt, below: 9pt)

  // Headings: strict Gestalt vertical hierarchy + sticky anti-orphan guard
  set heading(numbering: heading-numbering)
  show heading.where(level: 1): it => block(
    width: 100%,
    above: 1.65em,
    below: 0.88em,
    inset: (bottom: 5pt),
    stroke: (bottom: 1.2pt + accent),
    sticky: true,
  )[
    #set par(leading: 0.45em)
    #text(font: f-sans, size: 13.5pt, weight: "bold", fill: dark-accent)[#it]
  ]
  show heading.where(level: 2): it => block(
    above: 1.38em,
    below: 0.74em,
    sticky: true,
  )[
    #set par(leading: 0.45em)
    #text(font: f-sans, size: 11.0pt, weight: "bold", fill: c-ink)[#it]
  ]
  show heading.where(level: 3): it => block(
    above: 1.08em,
    below: 0.62em,
    sticky: true,
  )[
    #set par(leading: 0.45em)
    #text(font: f-sans, size: 10.0pt, weight: "bold", fill: accent)[#it]
  ]

  // Captions & Tables: table caption on top, figure caption on bottom, clean compact table typography
  show figure.where(kind: table): set figure.caption(position: top)
  show figure.caption: it => {
    set par(leading: 0.44em)
    text(size: 8.8pt, weight: "bold", fill: c-ink)[#it]
  }
  show table: set text(size: 8.8pt)
  show table: set par(leading: 0.42em, spacing: 0.55em, justify: false)

  // Inline & block code
  show raw.where(block: false): set text(font: f-mono, size: 8.8pt)
  show raw.where(block: true): it => block(
    width: 100%,
    inset: 7pt,
    radius: 2pt,
    fill: luma(246),
    stroke: 0.5pt + c-rule,
    text(font: f-mono, size: 8.6pt)[#it],
  )

  // Compact top title banner (zero SaaS cards or marketing chrome)
  if title != "" {
    block(
      width: 100%,
      inset: (bottom: 9pt),
      stroke: (bottom: 1.4pt + c-ink),
    )[
      #if eyebrow != none {
        text(size: 8.6pt, weight: "bold", fill: accent)[#eyebrow]
        v(4pt)
      }
      #text(size: 16.0pt, weight: "bold", fill: c-ink)[#title]
      #if meta != none {
        v(5pt)
        text(size: 9.0pt, fill: c-muted)[#meta]
      }
    ]
    v(6pt)
  }

  body
}

// Reusable Booktabs three-line table helper
#let three-line-table(columns: auto, align: left, header: (), ..cells) = {
  let ncols = if type(columns) == array { columns.len() } else if type(columns) == int { columns } else { header.len() }
  let nrows = int(cells.pos().len() / calc.max(1, ncols))
  table(
    columns: columns,
    align: align,
    inset: (x: 6pt, y: 5.5pt),
    stroke: (_, y) => (
      top: if y == 0 { 1.1pt + c-ink } else if y == 1 { 0.5pt + c-ink } else { none },
      bottom: if y == nrows { 1.1pt + c-ink } else { none },
    ),
    table.header(..header.map(h => strong(h))),
    ..cells,
  )
}

// Quiet hairline callout for key physics / technical takeaways
#let takeaway(title, body, accent: c-accent) = {
  block(
    width: 100%,
    above: 0.9em,
    below: 0.9em,
    fill: if accent == c-alert { c-warm } else { c-tint },
    inset: (x: 10pt, y: 8pt),
    stroke: (top: 0.8pt + accent, bottom: 0.5pt + c-rule),
    breakable: false,
  )[
    #block(below: 0.55em, sticky: true)[
      #text(size: 9.4pt, weight: "bold", fill: accent)[#title]
    ]
    #set text(size: 9.3pt)
    #body
  ]
}

// Clean borderless figure exhibit helper
#let fig-block(path, caption, width: 100%, height: auto) = {
  block(width: 100%, above: 6pt, below: 8pt, breakable: false)[
    #align(center)[
      #if height == auto {
        image(path, width: width)
      } else {
        image(path, height: height, fit: "contain")
      }
    ]
    #v(4pt)
    #align(center)[
      #text(size: 8.5pt, fill: c-muted)[#caption]
    ]
  ]
}

// Structured item/page breakdown card (ideal for companion handbooks & experimental logs)
#let section-card(
  tag,
  title,
  summary,
  body,
  note: none,
  accent: c-accent,
) = {
  block(
    width: 100%,
    above: 8pt,
    below: 6pt,
    inset: (top: 6pt, bottom: 2pt),
    stroke: (top: 0.9pt + accent),
  )[
    #block(breakable: false)[
      #grid(
        columns: (auto, 1fr),
        column-gutter: 8pt,
        align: horizon,
        text(font: f-sans, size: 9.2pt, weight: "bold", fill: accent)[#tag],
        text(font: f-sans, size: 10.2pt, weight: "bold", fill: c-ink)[#title],
      )
      #v(4pt)
      #block(
        width: 100%,
        fill: c-tint,
        inset: (x: 8pt, y: 5pt),
      )[
        #text(size: 9.3pt, fill: c-dark-b)[*核心结论*：#summary]
      ]
    ]
    #v(5pt)
    #body
    #if note != none {
      v(4pt)
      block(
        width: 100%,
        inset: (left: 8pt, top: 3pt, bottom: 3pt),
        stroke: (left: 1.5pt + c-rule),
      )[
        #set text(size: 9.2pt, fill: c-body)
        #note
      ]
    }
  ]
}

// --- Standalone demo (compiles directly with `typst compile templates/modern_report.typ`) ---
#show: modern-report.with(
  eyebrow: "TECHNICAL REPORT · 现代无衬线极速科研报告模板",
  title: [77 K HgCdTe e-APD 空间四阶增益统计阶段总结],
  meta: [模板：`templates/modern_report.typ`（Liberation Sans + Noto Sans CJK SC，9.8 pt 紧凑屏幕阅读版）],
  header-left: "现代无衬线科研报告模板示例",
  header-right: "science-pub · modern_report.typ",
  footer-left: "快速报告 / 组会纪要 / 伴读手册默认模板",
)

= 1. 核心问题与定量摘要

本模板面向日常科研进展报告、计算诊断总结、伴读参考手册与跨学科技术简报：采用真多字重 *思源黑体（Noto Sans CJK SC）+ Liberation Sans*，以严格递增的纵向间距替代传统首行缩进，确保屏幕阅读清晰、表格与公式不贴死。

+ *确定性四阶矩求解*：利用分支过程累积量可加性，避免高增益下直接做大数相减的精度崩塌；
+ *强场死区与有限路径截断*：在 $M >= 2$ 多代区域仍可出现负超额峰度（$gamma_2 < 0$），数学上排除平凡二值坍缩解释。

== 1.1 关键公式与参数对照

标准化偏度与超额峰度定义如下：

$ gamma_1 = (bb(E)[(G - M)^3]) / sigma^3, quad gamma_2 = (bb(E)[(G - M)^4]) / sigma^4 - 3, quad C_4 = gamma_2 (F - 1)^2. $

#figure(
  three-line-table(
    columns: (1.0fr, 1.1fr, 2.0fr),
    header: ([指标], [定义], [物理意义]),
    [*平均增益* $M$], [$bb(E)[G]$], [单电子平均倍增倍数（10 V 入口处 $M = 800.5$）。],
    [*过剩噪声* $F$], [$1 + v \/ M^2$], [二阶相对涨落，77 K HgCdTe 压低至 $F approx 1.098$。],
    [*超额峰度* $gamma_2$], [$kappa_4 \/ v^2$], [刻画远端尾部厚薄；$> 0$ 为重尾，$< 0$ 为平顶截断。],
  ),
  caption: [核心统计指标与物理含义速查表],
)

#takeaway([为什么选 `modern_report.typ` vs `ucas_note.typ`？])[
  屏幕阅读的技术报告、实验分析、伴读手册优先选 `templates/modern_report.typ`（无衬线黑体、9.8 pt 紧凑、内置 `takeaway` 与 `section-card`）；需要正式国标/学位论文风格的宋体首行缩进报告时选用 `templates/ucas_note.typ`。
]

#section-card(
  "Step 1",
  "示例分条分析卡片（可用于逐页/逐实验复盘）",
  "一栏总结核心结论，下方展开要点与补充问答，结构清晰且不堆叠花哨卡片边框。",
  [
    - *输入数据*：冻结版本 `metrics.json`，所有指标均由脚本自动核验；
    - *视觉门禁*：编译后自动跑 `audit-visual --profile doc`，零人工翻页即可拦截重叠与间距倒挂。
  ],
  note: [*备注*：通过 `lint-talk-typ report.typ --profile doc --no-tone-check --compile report.pdf` 一条命令完成预检、编译与视觉质检。],
)
