#set page(width: 150mm, height: 215mm, margin: 16mm)
#set text(font: "Computer Postmodern Test", size: 10pt, fallback: false)
#show math.equation: set text(font: sys.inputs.at("math"), fallback: false)
#text(size: 16pt, weight: 700)[Series y estabilidad]

_Una nota sobre los promedios_

Para cada entero $n >= 1$, la media de los primeros $n$ cuadrados se obtiene al dividir su suma entre $n$. El resultado depende del orden de crecimiento de la serie.
$ 1/n sum_(k=1)^n k^2 = frac((n+1)(2n+1),6) $
*Un ejemplo.* Si $x_i$ mide el error de una observación, los errores de signo opuesto pueden compensarse. La _media cuadrática_ evita esa cancelación.
$ r_n = sqrt(frac(1,n) sum_(i=1)^n x_i^2) quad lr(( frac(x_1+x_2,2) ))^2 <= frac(x_1^2+x_2^2,2) $
*_A short check._* With $x_1=-1$ and $x_2=1$, the mean vanishes while the root mean square is one.

_En français._ La moyenne des carrés vaut $1$, même si la somme est nulle.

_Auf Deutsch._ Für $n=2$ ergibt sich ein einfacher Vergleich.

_En galego._ A raíz cadrada da media dos cadrados vale $1$.
