#set page(paper: "a4", margin: (x: 105pt, y: 38pt))
#set text(font: "Libertinus Serif", size: 10pt)
#let samples = json("text.json")
#let ink = rgb("#00665f")
#let label(body) = text(fill: ink, weight: 700, size: 10pt, body)
#for grade in (0, 140, 175) {
  if grade != 0 { pagebreak() }
  label[COMPUTER POSTMODERN  /  ROMAN #h(1fr) GRAD #grade]
  v(6pt)
  [10 TeX pt optical design · 18 pt headings · 11 pt body · 400 and 700]
  v(16pt)
  for (version, code, name) in (("0.2", "020", "Bold"), ("0.2.1", "021", "Bold Extended")) {
    line(length: 100%, stroke: 0.6pt + ink)
    label[#version   /   #name]
    let family = "CPM " + code + " G" + str(grade)
    for (lang, title, lead) in (("en", "The last train", "The ticket office"), ("es", "El último tren", "La taquilla")) {
      v(8pt)
      set text(font: family, fallback: false, lang: lang, size: 11pt, hyphenate: false)
      set par(leading: 5pt)
      text(size: 18pt, weight: 700, title)
      v(3pt)
      let parts = samples.at(lang).split(lead)
      parts.first() + strong(lead) + parts.last()
      parbreak()
    }
    v(8pt)
    text(font: family, fallback: false, size: 14.4pt, weight: 700)[Bibliografía — office — ff fi fl ffi ffl]
    v(14pt)
  }
}
