#set page(width: 175mm, height: auto, margin: 16mm)
#set text(font: "Computer Postmodern Test", fallback: false, size: 15pt)
#text(size: 24pt)[Computer Postmodern]
#v(8pt)
En el capítulo *El equilibrio*, la autora distingue entre
_estabilidad local_ y *_estabilidad global_*.
El apéndice incluye una *bibliografía* y un _índice de figuras_.
#v(12pt)
#for weight in (400, 700) {
  for style in ("normal", "italic") {
    set text(weight: weight, style: style)
    [Hamburgefontsiv -- Oficina -- 0123456789 \
    #smallcaps[Árbol, Íñigo y Ñandú] -- #text(features: ("onum",))[0123456789] \
    #text(features: ("frac",))[12/345] -- #text(features: ("pnum",))[2026] -- 27€]
    v(7pt)
  }
}
