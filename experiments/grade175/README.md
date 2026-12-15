# Romana 0.110 · GRAD de 0 a +175

![Comparación con CM y MLModern](grade-10.png)

Tamaños ópticos · [5](grade-5.png) · [6](grade-6.png) · [7](grade-7.png) · [8](grade-8.png) · [9](grade-9.png) · [10](grade-10.png) · [12](grade-12.png) · [17,28](grade-17.28.png) · [Negrita pequeña](weight-grade-5.png)

El intervalo habitual es 0 a +140. La fuente parte de 0. El tramo hasta +175 permite aumentar la densidad de forma opcional. Se conservan los 16 maestros de +140 del [ensayo aprobado](../grade/README.md). La variación por encima de +140 usa otros 16 maestros. En el extremo se suaviza el hombro de la r con una cuerda de semilongitud 375 para evitar un cruce en la negrita de 12 pt. H, I y T mantienen 130 para preservar los remates.

A 10 pt y peso 400, el texto de la [comparación](comparison.json) gana un 36,65 % de tinta en +140 y un 45,62 % en +175 respecto a 0. MLModern gana un 35,98 %. Se aplica el mismo método de área y composición fija del ensayo anterior. Para regenerar las láminas, ejecutar scripts/compare_grade.py tras [compilar](../../docs/prototype.md) con ~/Downloads/mlmodern.zip disponible. Solo la comparación necesita ese ZIP.

Los [resultados](results.json) cubren 16 diseños ópticos, cinco pesos y siete grados. Las pruebas de contornos son por glifo. Al comprobar además intersecciones entre letras de las muestras con ligaduras desactivadas se observan contactos de fl incluso a grado cero y de ff, fi y fl en algunas negritas. Por ejemplo a 17,28 pt y peso 700, ff se solapa en +175. Se conservan las métricas de CM. Queda pendiente el tratamiento de ligaduras.
