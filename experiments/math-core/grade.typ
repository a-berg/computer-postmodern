#set page(width: 440pt, height: auto, margin: 20pt)
#set text(size: 10pt, fill: rgb("#354b69"))
#for (label, family) in (
  ("GRAD 0", "CPM Math Static"),
  ("1.0   /   GRAD 140", "Computer Postmodern Math Book"),
  ("#41   /   GRAD 140", "CPM Math Book"),
  ("#41   /   GRAD 175", "CPM Math Dense"),
) {
  show math.equation: set text(font: family, size: 20pt, fill: black, fallback: false)
  block(width: 100%, above: 10pt, below: 6pt, stroke: (top: 0.4pt + silver), inset: (top: 6pt))[
    #label
    $ x < 2 quad x ≤ 2 quad x ≥ 2 quad x ≈ 2 quad x − 2 $
    $ a ≠ b quad a ∈ A subset.eq B quad x ↦ x^2 quad a ==> b $
    $ sum_(i=1)^n (x_i − mu)^2 quad sqrt(frac(x+1,y)) quad integral_0^1 x dif x $
  ]
}
