// LOFT BRO: Деревянные подоконники из массива
// Шаблон коммерческого предложения на Typst
// Использование: typst compile шаблон.typ выход.pdf --font-path /usr/share/fonts/truetype/dejavu

#set page(paper: "a4", margin: (top: 1.5cm, bottom: 1.5cm, left: 1.8cm, right: 1.8cm))
#set text(font: "DejaVu Sans", size: 10pt, lang: "ru")
#set par(leading: 0.6em)

#let dark = rgb("#3D2B1F")
#let amber = rgb("#C4956A")
#let gray = rgb("#888888")
#let hdr(v) = table.cell(fill: dark)[#text(fill: white, weight: "bold", v)]

// ── COVER ──
#align(center)[
  #text(size: 7pt, fill: gray, tracking: 1.5pt)[АРТ-СТУДИЯ ЛЕСТНИЦ]
  #v(2pt)
  #text(size: 22pt, weight: "bold", fill: dark)[LOFT BRO]
  #text(size: 7pt, fill: gray)[деревянные подоконники из массива]

  #v(20pt)
  #text(size: 20pt, weight: "bold", fill: dark)[КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ]
  #text(size: 7pt, fill: gray)[ДЕРЕВЯННЫЕ ПОДОКОННИКИ ИЗ МАССИВА]
  #text(size: 7pt, fill: gray)[ИЗГОТОВЛЕНИЕ • ПОКРАСКА • МОНТАЖ]

  #v(15pt)
  #line(length: 100%, stroke: 1pt + amber)
  #v(15pt)

  #image("photo.jpg", width: 3.5cm, height: 3.5cm)

  #v(10pt)
  #text(size: 9pt, fill: dark)[Столярное производство полного цикла]
  #text(size: 8pt, fill: gray)[пос. Фёдоровское, Тосненский р-н, Ленинградская обл.]
  #text(size: 8pt, fill: gray)[15 лет опыта • своя сушильная камера • покрасочный цех]
  #text(size: 8pt, fill: dark)[Выезд инженера-замерщика — бесплатно]
]

#pagebreak()

// ── PAGE 2: PRICES ──
#text(size: 16pt, weight: "bold", fill: dark)[МАТЕРИАЛЫ И ЦЕНЫ]
#v(8pt)

#table(
  columns: (auto, 1.5cm, 2.5cm, 2.5cm, 2.5cm),
  stroke: 0.5pt + rgb("#EDE5DA"),
  inset: 7pt,
  hdr[*Порода*], hdr[*Толщина*], hdr[*Материал*], hdr[*Покраска*], hdr[*Монтаж*],
  [Сосна], [40 мм], [1 300 – 2 400 ₽], [260 – 480 ₽], [1 000 ₽],
  [Лиственница], [40 мм], [2 100 – 3 800 ₽], [420 – 760 ₽], [1 000 ₽],
  [Бук], [40 мм], [2 800 – 4 800 ₽], [700 – 1 200 ₽], [1 000 ₽],
  [Ясень], [40 мм], [3 000 – 5 200 ₽], [750 – 1 300 ₽], [1 000 ₽],
  [Дуб], [40 мм], [4 100 – 7 500 ₽], [1 025 – 1 875 ₽], [1 000 ₽],
)

#v(15pt)
#text(size: 14pt, weight: "bold", fill: dark)[ДОПОЛНИТЕЛЬНЫЕ ЭЛЕМЕНТЫ]
#v(6pt)

#table(
  columns: (3.5cm, auto),
  stroke: 0.5pt + rgb("#EDE5DA"),
  inset: 7pt,
  table.cell(fill: rgb("#F0EBE2"))[*Элемент*], table.cell(fill: rgb("#F0EBE2"))[*Цена*],
  [Откос 20 мм], [2 200 / 1 600 / 1 500 / 1 000 / 600 ₽ (Дуб/Ясень/Бук/Листв./Сосна)],
  [Наличник 15 мм], [900 / 700 / 600 / 400 / 200 ₽ (Дуб/Ясень/Бук/Листв./Сосна)],
  [Покраска откосов], [от 120 до 550 ₽ за п.м.],
  [Монтаж откосов], [800 ₽ за п.м.],
)

#v(18pt)
#text(size: 14pt, weight: "bold", fill: dark)[ПРИМЕР РАСЧЁТА]
#text(size: 8pt, fill: gray)[Окно 2 × 1.5 м, дуб 40 мм]
#v(6pt)

#table(
  columns: (4cm, 2cm, 3cm, 2.5cm),
  stroke: 0.5pt + rgb("#EDE5DA"),
  inset: 7pt,
  table.cell(fill: rgb("#F0EBE2"))[*Элемент*], table.cell(fill: rgb("#F0EBE2"))[*Кол-во*], table.cell(fill: rgb("#F0EBE2"))[*Расчёт*], table.cell(fill: rgb("#F0EBE2"))[*Сумма*],
  [Подоконник], [2 п.м.], [2 × 5 800], [11 600 ₽],
  [Откосы], [5 п.м.], [5 × 3 000], [15 000 ₽],
  [Наличники], [5 п.м.], [5 × 1 400], [7 000 ₽],
  [Покраска], [12 п.м.], [12 × 1 450], [17 400 ₽],
  [Монтаж], [12 п.м.], [12 × 1 000], [12 000 ₽],
  [*ИТОГО*], [], [], [*≈ 63 000 ₽*],
)

#v(15pt)
#align(center)[
  #text(size: 8pt, fill: gray)[🏭 пос. Фёдоровское, Тосненский р-н, ЛО \  📅 срок: 7–14 раб. дней \  звоните или пишите]
]
