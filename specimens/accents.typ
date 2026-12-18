#set page(paper: "a4", margin: 40pt)
#set text(font: "Libertinus Serif", size: 12pt)
#let pairs = json("pairs.json")
#let ink = rgb("#00665f")
#for grade in (0, 140, 175) {
  if grade != 0 { pagebreak() }
  text(fill: ink, weight: 700)[COMPUTER POSTMODERN  /  0.2.1 #h(1fr) GRAD #grade]
  v(8pt)
  [Spanish kerning at the 10 TeX pt design. Each pair appears in regular and bold.]
  v(12pt)
  let family = "CPM 021 G" + str(grade)
  for weight in (400, 700) {
    text(font: family, fallback: false, size: 21pt, weight: weight)[Bibliografía   difícil   afín   fí   fi   fÍ   íV   íW   íY]
    parbreak()
  }
  v(14pt)
  line(length: 100%, stroke: 0.6pt + ink)
  v(8pt)
  grid(columns: (1fr,) * 7, row-gutter: 13pt, ..pairs.map(pair => {
    set text(font: family, fallback: false, size: 16pt)
    box(width: 31pt, pair) + strong(pair)
  }))
}
