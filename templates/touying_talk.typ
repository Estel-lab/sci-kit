// Fast academic research talk & PPT draft template using Typst + Touying (16:9, #FFFFFF canvas).
// Enforces research-talk-ppt principles: Action Titles, One Slide One Claim, low-density exhibits,
// pure Typst math, speaker notes (pdfpc), and amber-marked Backup Slides.
//
// Workflow:
//   1. Fast iteration / PDF-only lab meetings & derivations:
//        typst compile templates/touying_talk.typ talk.pdf
//        typst watch   templates/touying_talk.typ talk.pdf   (or open in Tylina for visual polish)
//   2. Need editable PowerPoint (.pptx) / native OMML / live OriginPro OLE:
//        Lock storyline here, then hand off to `ppt-master` -> `audit_pptx_deck.py` -> `origin-ppt-ole`.

#import "@preview/touying:0.6.1": *
#import themes.simple: *

// Lab academic palette (clean white canvas + deep navy / PRL blue / red highlight / amber backup)
#let c-navy  = rgb("#1B365D")
#let c-blue  = rgb("#0038D8")
#let c-red   = rgb("#D81B1B")
#let c-amber = rgb("#C47B00")
#let c-ink   = rgb("#1F2937")
#let c-muted = rgb("#4B5563")
#let c-bg    = rgb("#F4F7FB")
#let c-line  = rgb("#CBD5E1")

#show: simple-theme.with(
  aspect-ratio: "16-9",
  primary: c-navy,
  footer: [PRL Paper 2 · Research Talk Draft (Touying + Typst)],
  footer-right: context utils.slide-counter.display() + " / " + utils.last-slide-number,
)

#set text(
  font: ("Liberation Serif", "SimSun"),
  size: 18pt,
  lang: "zh",
  region: "CN",
  fill: c-ink,
)
#set par(leading: 0.72em, justify: false)

// Action Title styling (clean top rule, single-claim discipline)
#show heading.where(level: 2): it => {
  block(width: 100%, below: 12pt, inset: (bottom: 6pt), stroke: (bottom: 1.5pt + c-navy))[
    #text(font: ("Liberation Serif", "SimHei"), size: 22pt, weight: "bold", fill: c-navy)[#it.body]
  ]
}

// Reusable callout box for key takeaways / physical criteria
#let takeaway-box(title: none, accent: c-navy, fill: c-bg, body) = block(
  width: 100%,
  inset: (x: 14pt, y: 10pt),
  radius: 3pt,
  fill: fill,
  stroke: (left: 4pt + accent, rest: 0.6pt + c-line),
)[
  #if title != none {
    text(font: ("Liberation Serif", "SimHei"), size: 16pt, weight: "bold", fill: accent)[#title]
    v(4pt)
  }
  #set text(size: 16pt)
  #body
]

// Reusable 2-column exhibit + key points helper (3-4 short spoken cues max)
#let exhibit-layout(left-ratio: 1.45fr, right-ratio: 1fr, exhibit, points) = grid(
  columns: (left-ratio, right-ratio),
  gutter: 18pt,
  align: horizon,
  exhibit,
  points,
)

// Amber-accented Backup Slide header (use after `#show: appendix`)
#let backup-slide(title, body) = slide[
  #block(width: 100%, below: 12pt, inset: (bottom: 6pt), stroke: (bottom: 1.5pt + c-amber))[
    #box(fill: c-amber, inset: (x: 7pt, y: 2pt), radius: 2pt)[
      #text(font: ("Liberation Serif", "SimHei"), size: 12pt, weight: "bold", fill: white)[BACKUP]
    ]
    #h(8pt)
    #text(font: ("Liberation Serif", "SimHei"), size: 20pt, weight: "bold", fill: c-ink)[#title]
  ]
  #body
]

// ============================= SLIDE 1: COVER =============================
#title-slide[
  #text(font: ("Liberation Serif", "SimHei"), size: 30pt, weight: "bold", fill: c-navy)[
    单步跨代能量反冲将雪崩过剩噪声压至更新极限以下
  ]
  #v(10pt)
  #text(size: 18pt, fill: c-muted)[
    组会快速初稿 / 推导汇报模板（Typst + Touying · 可在 Tylina 精修）
  ]
  #v(24pt)
  #text(size: 15pt, fill: c-muted)[报告人 · 2026-12-22]
]

// ============================= SLIDE 2: ACTION TITLE + MATH =============================
== 秩-1 谱微扰以零自由参数闭合过剩噪声压低（残差 <= 0.17%）

#exhibit-layout(
  [
    #takeaway-box(title: "核心解析链（SM §1 已由 SymPy + 55 位精度验证）", accent: c-blue)[
      $ rho_1 approx -"Corr"(ell_g, E_(g+1)) sqrt(f_E), quad (F_("M1") - 1) / (F_("M2a") - 1) approx 1 + 2 rho_1 $
      #v(4pt)
      $ Delta rho_(2 alpha) equiv rho_1(K(2 alpha)) - rho_("M2a")(2 alpha) approx (4 C_(2 alpha)) / (rho_("M2a")(2 alpha)) $
    ]
    #v(10pt)
    #takeaway-box(title: "物理直觉", accent: c-navy)[
      长飞行 $ell_g$ 积累过冲能量 $Delta E_"ov"$ → 碰撞后产生热子代 $E_(g+1)$ → 下一代死区 $ell_(g+1)$ 立刻缩短，产生负相关 $rho_1 < 0$。
    ]
  ],
  [
    - *打破旧直觉*：碰撞余能不是“增加随机性”，而是通过单步负相关砍掉 $62%–72%$ 的剩余过剩噪声。
    - *同胞共享严格增噪*：精确证明 $F_("M2a") - F_("M2b") >= 0$，彻底排除同胞假象。
    - *单步 MA(1) 截断*：$|rho_2 \/ rho_1| <= 0.15%$，无需多代长程记忆。
  ],
)

#speaker-note[
  Source: PRL Paper 2 Outline Eq. (2)–(3); scripts/prl_phase0c/verify_sm1_identities.py (7/7 PASS).
]

// ============================= SLIDE 3: CLOSING CRITERIA =============================
== 核心判据与下一步（Criterion-Based Closing）

#grid(
  columns: (1fr, 1fr),
  gutter: 16pt,
  takeaway-box(title: "1. 扩散耗散门槛", accent: c-navy)[
    强合金散射压低漂移速度，开启反冲降噪的微观判据为 $eta_"Kane" prop Gamma_"alloy" P_"POP" \/ F^2 lt.tilde 1$。
  ],
  takeaway-box(title: "2. 诊断与 HDII 升级", accent: c-blue)[
    低噪声 APD 仿真应共报一阶相关 $rho_1$，并用 $F_"true" - 1 approx (1 + 2 rho_1)(F_"HDII" - 1)$ 修正单代 HDII。
  ],
)

#v(14pt)
#takeaway-box(title: "模型边界（单处诚实声明）", accent: c-red, fill: rgb("#FDF2F2"))[
  当前结论严格限定于 77 K 单谷 Kane 非抛物带、$k = 0$ 纯电子电离与均匀稳态场；跨材料（InAs/InSb）表现作为待独立多谷全带 MC 检验的假说提出。
]

#speaker-note[
  Closing slide stays visible during Q&A. Backup slide follows after appendix marker.
]

// ============================= BACKUP SLIDES =============================
#show: appendix

#backup-slide("有限厚伴随出生恒等式与 55 位精度校验")[
  在有限厚 $N$ 切片器件中，由单步守恒 $(P_"no" + P_"imp") bold(1) + b_"exit" = bold(1)$ 立得精确恒等式：
  $ 1 + N^T s_"imp" = M(x_"inj") $
  对 `absorb` 与 `reset` 边界无条件成立（`verify_sm1_identities.py` 55 位精度误差 $< 10^(-45)$，GPU 全量实测误差 $~2.6 times 10^(-14)$）。
]
