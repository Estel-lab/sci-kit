// Logo-Free Stargazer (HKUST-GZ / University Beamer) + Anti-AI-Slop Academic Talk Template
// Engine: Typst + @preview/touying:0.6.1 (themes.stargazer, 100% offline-compilable, zero hardcoded logos)
//
// Design Contract:
//   - Outer frame : Classic University Beamer Stargazer (top section nav bar, gradient title banner,
//                   auto progressive outline section dividers, 4-cell Beamer footer + progress bar)
//   - Inner canvas: Tufte / Assertion-Evidence anti-AI-slop discipline — pure #FFFFFF canvas,
//                   ZERO rounded SaaS cards, ZERO colored left-border stripes, ZERO KPI boxes,
//                   ZERO outer image frames, Booktabs three-line tables only, 0.6pt hairlines
//   - Golden Rule : Strictly ONE Slide, ONE Claim (一页一事); split whenever two independent
//                   tables, mechanisms, or multi-panel stories compete on the same page
//
// Gated Lint & Compile (refuses to compile PDF if tone/structure/syntax lint fails):
//   lint-talk-typ talk.typ --root . --strict --compile talk.pdf

#import "@preview/touying:0.6.1": *
#import themes.stargazer: *

// Restrained Academic Palette (inherit paper's locked primary blue; ink + muted + hairline)
#let c-ink    = rgb("#111111")
#let c-body   = rgb("#22262A")
#let c-muted  = rgb("#5A626A")
#let c-rule   = rgb("#D8DDE3")
#let c-dark   = rgb("#15191F")
#let c-accent = rgb("#005AB5")   // Primary structural accent (Paper locked blue)
#let c-dark-b = rgb("#003A75")   // Darker shade for gradient/headers
#let c-alert  = rgb("#DC3220")   // Sparse highlight only (anomalies / warnings)
#let c-teal   = rgb("#007F72")   // Secondary muted accent for small labels
#let c-backup = rgb("#9A6300")   // Quiet ochre for backup slide titles
#let c-tint   = rgb("#F4F8FD")   // Ultra-light highlight for our paper row in Booktabs

// Native Regular + Bold CJK stack (zero fakebold package download required)
#let f-sans  = ("Liberation Sans", "Microsoft YaHei", "Droid Sans Fallback")
#let f-serif = ("Liberation Serif", "Microsoft YaHei", "Droid Sans Fallback")

#show: stargazer-theme.with(
  aspect-ratio: "16-9",
  align: top,
  alpha: 25%,
  header-right: none,   // Logo-free by default; replace with image(...) if institutional logo is desired
  progress-bar: true,
  footer-columns: (22%, 14%, 1fr, 5.2em),
  footer-d: context {
    let cur = utils.slide-counter.get().first()
    let tot = utils.last-slide-counter.final().first()
    if cur > tot { "B" + str(cur - tot) } else { str(cur) + " / " + str(tot) }
  },
  config-info(
    title: [主标题：直接陈述核心物理发现或论文题目],
    subtitle: [English Paper Subtitle · Group Seminar / Publishability Review],
    author: [报告人 / 课题组],
    date: [2026-12-23],
    institution: [单位 / 课题组 · 目标期刊：SST / JEM / PRL],
    short-title: [Paper Short Title  |  Research Review],
  ),
  config-colors(
    primary: c-accent,
    primary-dark: c-dark-b,
    secondary: white,
    tertiary: c-accent,
    neutral-lightest: white,
    neutral-darkest: c-dark,
  ),
  config-page(
    margin: (top: 62pt, bottom: 28pt, x: 28pt),
    fill: white,
  ),
  config-common(
    new-section-slide-fn: (config: (:), title: [目录 / 议程], level: 1, numbered: true, body) =>
      touying-slide-wrapper(self => {
        self.store.title = title
        touying-slide(
          self: self,
          config: config,
          align(horizon)[
            #pad(left: 18pt)[
              #text(font: f-sans, size: 17pt, fill: self.colors.primary, weight: "bold")[
                #components.custom-progressive-outline(
                  self: self,
                  level: level,
                  alpha: self.store.alpha,
                  indent: (0em, 1.2em),
                  vspace: (0.75em,),
                  numbered: (numbered,),
                  depth: 1,
                )
              ]
            ]
          ],
        )
      }),
  ),
  config-store(
    navigation: self => block(width: 100%, fill: c-dark)[
      #set text(font: f-sans, size: 8.6pt)
      #components.simple-navigation(
        self: self,
        primary: white,
        secondary: rgb("#9AA5B1"),
        background: c-dark,
        logo: utils.call-or-display(self, self.store.header-right),
      )
    ],
    header: self => if self.store.title != none {
      block(
        width: 100%,
        inset: (x: 24pt, y: 7.5pt),
        fill: gradient.linear(self.colors.primary, c-dark),
        text(
          font: f-sans,
          size: 13.6pt,
          weight: "bold",
          fill: white,
          utils.call-or-display(self, self.store.title),
        ),
      )
    },
    footer: self => {
      set text(font: f-sans, size: 8.0pt, fill: white)
      let cell(fill: none, align-mode: left, it) = rect(
        width: 100%,
        height: 17pt,
        inset: (x: 8pt, y: 2pt),
        outset: 0pt,
        fill: fill,
        stroke: none,
        align(align-mode + horizon, it),
      )
      grid(
        columns: self.store.footer-columns,
        cell(fill: c-dark, align-mode: left, utils.call-or-display(self, self.store.footer-a)),
        cell(fill: c-dark, align-mode: center, utils.call-or-display(self, self.store.footer-b)),
        cell(fill: self.colors.primary, align-mode: left, utils.call-or-display(self, self.store.footer-c)),
        cell(fill: self.colors.primary, align-mode: right, utils.call-or-display(self, self.store.footer-d)),
      )
    },
  ),
)

#set text(
  font: f-sans,
  size: 11.2pt,
  lang: "zh",
  region: "CN",
  fill: c-body,
)
#set par(leading: 0.65em, justify: false)
#set list(marker: text(fill: c-accent, size: 0.78em)[▪], body-indent: 0.45em)
#show strong: set text(fill: c-ink, weight: "bold")
#show "）。": [）#h(0.14em)。]

// Subtle one-line contextual lead below Stargazer title banner
#let slide-lead(body) = block(width: 100%, below: 8pt)[
  #text(font: f-sans, size: 9.4pt, fill: c-muted)[#body]
]

// Borderless scientific exhibit with quiet bottom caption (zero outer box/radius)
#let exhibit(caption: none, body) = block(width: 100%)[
  #align(center)[#body]
  #if caption != none {
    v(3.5pt)
    align(center)[#text(font: f-sans, size: 8.4pt, fill: c-muted)[#caption]]
  }
]

// Tufte-style marginalia column (left 0.6pt hairline only, zero background fill)
#let note-col(body) = block(
  width: 100%,
  inset: (left: 12pt, y: 2pt),
  stroke: (left: 0.6pt + c-rule),
)[
  #set text(size: 10.6pt)
  #set par(leading: 0.64em)
  #body
]

// Hairline top-ruled unboxed takeaway column (zero box fill)
#let top-rule-col(title, accent: c-ink, body) = block(
  width: 100%,
  inset: (top: 6pt),
  stroke: (top: 0.9pt + accent),
)[
  #text(font: f-sans, size: 9.8pt, weight: "bold", fill: accent)[#title]
  #v(4pt)
  #set text(size: 10.0pt)
  #set par(leading: 0.62em)
  #body
]

// Clean borderless literature evidence slot (thin top rule only, zero full box)
#let lit-item(ref-title, img-path, note, accent: c-ink, img-h: 92pt) = block(
  width: 100%,
  inset: (top: 5pt),
  stroke: (top: 0.8pt + accent),
)[
  #text(font: f-sans, size: 9.0pt, weight: "bold", fill: accent)[#ref-title]
  #v(3pt)
  #align(center)[
    #if img-h == none {
      image(img-path, width: 100%)
    } else {
      image(img-path, height: img-h, fit: "contain")
    }
  ]
  #v(3pt)
  #text(size: 8.6pt, fill: c-body)[#note]
]

// Quiet backup slide (does not pollute top section nav bar; counter frozen via appendix)
#let backup-slide(num, title, lead: none, body) = slide(
  title: [BACKUP #num  |  #title],
)[
  #if lead != none {
    slide-lead(lead)
  }
  #body
]

// ============================= SLIDE 1: STARGAZER TITLE SLIDE =============================
#{
  set text(size: 15.5pt)
  title-slide(config: config-page(header: none, footer: none, margin: 2.2em))
}

// ============================= SECTION 1 (AUTO OUTLINE) =============================
= 01 核心问题与动机

== 结论式动作标题：用一句完整物理陈述概括本页唯一论点

#slide-lead[可选一行副标题：交代对照条件或物理极限（严守“一页一事”，不堆砌无关指标）]

#grid(
  columns: (1.55fr, 1fr),
  gutter: 20pt,
  align: horizon,
  exhibit(caption: "Fig. 1 — 裸放矢量 / 600 DPI 数据图，不加外边框")[
    #rect(width: 100%, height: 225pt, stroke: 0.5pt + c-rule, fill: c-tint)[
      #align(center + horizon)[#text(size: 11pt, fill: c-muted)[Primary Quantitative Exhibit (Borderless)]]
    ]
  ],
  note-col[
    *核心检验*：直接说明本图比的是什么、排除了哪种替代假说。

    #v(10pt)
    *定量锚点*：给出精确数据与条件，并注明可复现数据源。

    #v(10pt)
    *物理判据*：总结审稿人应带走的一条可证伪结论。
  ],
)

#speaker-note[Source: figure path, CSV provenance, and cited DOI.]

// ============================= SECTION 2 (BOOKTABS EXAMPLE) =============================
= 02 文献对比与判据

== 横向对标：三线表清晰呈现相对前人的不重叠增量

#v(8pt)
#set text(size: 9.8pt)
#table(
  columns: (1.2fr, 1fr, 1fr, 1.8fr),
  inset: (x: 6pt, y: 7pt),
  stroke: (_, y) => (
    top: if y == 0 { 1.1pt + c-ink } else if y == 1 { 0.5pt + c-ink } else { none },
    bottom: if y == 3 { 1.1pt + c-ink } else { none },
  ),
  fill: (_, y) => if y == 3 { c-tint } else { none },
  table.header([*代表文献*], [*方法*], [*统计阶次*], [*相对本文的边界 / 增量*]),
  [Prior Work A (2022)], [模型 A], [1–2 阶 $(M, F)$], [仅限边界，未讨论内部高阶演化],
  [Prior Work B (2025)], [模型 B], [1–2 阶 $(M, F)$], [同刊纯建模基线，未涉及四阶累积量],
  [*本文工作 (2026)*], [*确定性四阶*], [*1–4 阶全空间*], [*给出可证伪物理判据与定厚解耦证据*],
)

#speaker-note[Source: verified DOI matrix.]

// ============================= HIDDEN BACKUP SLIDES =============================
#show: appendix

#backup-slide("B1", "预判审稿质疑 1：纯模拟缺少新流片实验怎么办？",
  lead: [用实测标定锚点 + 同刊近期纯建模先例正面回应])[
  - 锚定已发表实测器件结构与能带参数；
  - 列出近 3 年同刊录用的纯建模/统计先例（附核验 DOI）。
  #speaker-note[Source: publishability defense notes.]
]
