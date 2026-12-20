#set page(width: 350pt, height: auto, margin: 20pt)
#set text(font: "Computer Postmodern Test", size: 18pt, fallback: false)
#text(features: ("smcp","onum","pnum"))[Economía 2026]
#parbreak()
#text(features: ("frac",))[17/32]
#parbreak()
#text(features: ("sups",))[12] y #text(features: ("subs",))[34]
#parbreak()
#for features in (("lnum","tnum"), ("onum","tnum")) {
  let a = text(features: features)[1.111,11]
  let b = text(features: features)[8.888,88]
  context { assert(measure(a).width == measure(b).width) }
  a
  parbreak()
  b
  parbreak()
}
