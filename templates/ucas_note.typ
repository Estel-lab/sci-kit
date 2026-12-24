// Cover-free UCAS 2022 (校发学位字〔2022〕40号) Typst template for fast PDF technical notes,
// derivations, and reports (millisecond compilation, zero TeX Live dependency).
// Compile: typst compile ucas_note.typ out.pdf

#let ucas-note(
  title: "",
  subtitle: none,
  meta: none,
  cjk-serif: "Noto Serif CJK SC",
  cjk-sans: "Noto Sans CJK SC",
  body,
) = {
  let f-serif = ("Times New Roman", "Liberation Serif", cjk-serif, "Noto Serif CJK SC", "SimSun", "Droid Sans Fallback")
  let f-sans = ("Times New Roman", "Liberation Sans", cjk-sans, "Noto Sans CJK SC", "SimHei", "Droid Sans Fallback")
  let f-mono = ("DejaVu Sans Mono", "Noto Sans Mono CJK SC", "Liberation Mono")

  set document(title: title)
  set page(
    paper: "a4",
    margin: (top: 2.54cm, bottom: 2.54cm, left: 3.17cm, right: 3.17cm),
    numbering: "1",
    footer: context align(center, text(size: 9pt, font: f-serif)[#counter(page).display("1")]),
  )

  // Body: 小四 12pt 思源宋体/宋体 + Times New Roman, 两端对齐, 首行缩进 2 字符, 统一行框边界防中英+公式行高抖动
  set text(
    font: f-serif,
    size: 12pt,
    lang: "zh",
    region: "CN",
    fill: black,
    top-edge: "ascender",
    bottom-edge: "descender",
  )
  set par(
    justify: true,
    leading: 0.58em,
    spacing: 0.68em,
    first-line-indent: (amount: 2em, all: true),
  )
  set list(indent: 1em, spacing: 0.72em, tight: false)
  set enum(indent: 1em, spacing: 0.72em, tight: false)

  // Auto fake-bold only for single-weight CJK serif fonts like SimSun (Noto Serif CJK SC has native Bold)
  show strong: it => {
    if cjk-serif in ("SimSun", "NSimSun") {
      show regex("[\p{sc=Han}《》〈〉「」『』【】（）〔〕，。、；：！？“”‘’—…]+"): set text(stroke: 0.028em)
      it
    } else {
      it
    }
  }

  // Equations: right-aligned numbering (1), (2), ...
  set math.equation(numbering: "(1)")
  show math.equation.where(block: true): set block(above: 10pt, below: 10pt)

  // Headings: H1 四号(14pt) 黑体加粗居中; H2/H3 小四(12pt) 黑体左对齐; sticky 防孤标题
  // Strict vertical hierarchy: intra-line (~7pt) < H3 below (8pt) < H2 below (10pt) < H1 below (14pt) < above
  set heading(numbering: "1.1")
  show heading.where(level: 1): it => {
    set align(center)
    set par(first-line-indent: 0pt, leading: 0.50em)
    block(above: 22pt, below: 14pt, sticky: true)[
      #text(font: f-sans, size: 14pt, weight: "bold")[#it]
    ]
  }
  show heading.where(level: 2): it => {
    set align(left)
    set par(first-line-indent: 0pt, leading: 0.50em)
    block(above: 18pt, below: 10pt, sticky: true)[
      #text(font: f-sans, size: 12pt, weight: "bold")[#it]
    ]
  }
  show heading.where(level: 3): it => {
    set align(left)
    set par(first-line-indent: 0pt, leading: 0.50em)
    block(above: 14pt, below: 8pt, sticky: true)[
      #text(font: f-sans, size: 12pt, weight: "medium")[#it]
    ]
  }

  // Captions: 国标/UCAS 规范 — 表题居上、图题居下，五号(10.5pt) 宋体加粗居中
  show figure.where(kind: table): set figure.caption(position: top)
  show figure.caption: it => {
    set par(first-line-indent: 0pt, leading: 0.48em)
    text(size: 10.5pt, weight: "bold")[#it]
  }

  // Inline & block code
  show raw.where(block: false): set text(font: f-mono, size: 10pt)
  show raw.where(block: true): it => block(
    width: 100%,
    inset: 8pt,
    radius: 2pt,
    fill: luma(246),
    stroke: 0.5pt + luma(210),
    text(font: f-mono, size: 9.5pt)[#it],
  )

  // Clean no-cover title block
  if title != "" {
    align(center)[
      #set par(first-line-indent: 0pt)
      #text(font: f-sans, size: 16pt, weight: "bold")[#title]
      #if subtitle != none {
        v(5pt)
        text(size: 11pt, fill: luma(70))[#subtitle]
      }
      #if meta != none {
        v(4pt)
        text(size: 9.5pt, fill: luma(90))[#meta]
      }
    ]
    v(10pt)
  }

  body
}

// Helper for UCAS classic three-line table (1.5pt top/bottom, 0.75pt header-bottom, no vertical rules)
#let three-line-table(columns: auto, align: center, header: (), ..cells) = {
  set text(size: 10.5pt)
  set par(first-line-indent: 0pt, leading: 0.45em)
  table(
    columns: columns,
    align: align,
    stroke: none,
    inset: (x: 8pt, y: 5pt),
    table.hline(stroke: 1.5pt + black),
    table.header(..header.map(h => strong(h))),
    table.hline(stroke: 0.75pt + black),
    ..cells,
    table.hline(stroke: 1.5pt + black),
  )
}

// --- Standalone demo (compiles directly with `typst compile templates/ucas_note.typ`) ---
#show: ucas-note.with(
  title: "PRL Paper 2 推导速记（无封面 UCAS 2022 规范）",
  subtitle: "Typst 毫秒级 PDF 模板示例",
)

= 算子定义与主特征值

正文采用宋体小四（12 pt）、西文 Times New Roman / Liberation Serif、两端对齐、首行缩进 2 字符。在离散相空间上，单代拉普拉斯转移算子 $G(k)$ 与分支增殖算子 $K(k)$ 满足：

$ G(k) = (I - Q(k))^(-1) R(k), quad K(k) = 2 G(k). $

== 三线表示例

#figure(
  three-line-table(
    columns: (auto, 1fr, auto),
    header: ([编号], [验证恒等式], [55 位误差]),
    [Check 2], [$F_("M2a") - F_("M2b") = "Var"_(pi_alpha)(h_1) rho_(2 alpha) / (1 - rho_(2 alpha))$], [`3.19e-56`],
    [Check 4], [$Delta rho_(2 alpha) approx 4 C_(2 alpha) \/ rho_("M2")(2 alpha)$], [`7.83e-14`],
  ),
  caption: [UCAS 规范三线表示例],
)
