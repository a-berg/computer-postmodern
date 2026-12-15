# Grado de pantalla · ensayo de +140

[Issue #6](https://github.com/a-berg/computer-postmodern/issues/6) · [Mediciones y texto](comparison.json)

![Comparación a 10 pt](grade-10.png)

Diseños ópticos en puntos TeX · [5](grade-5.png) · [6](grade-6.png) · [7](grade-7.png) · [8](grade-8.png) · [9](grade-9.png) · [10](grade-10.png) · [12](grade-12.png) · [17,28](grade-17.28.png)

En la revisión de 0.100 se pidió más densidad que en +25. Con wght 400 a 10 pt, el área de tinta sube un 7,62 % en el anterior +25, un 36,65 % en el ensayo +140 y un 35,98 % en MLModern, respecto a CPM 0. La desviación relativa del ensayo frente a MLModern queda por debajo del 0,9 % en los ocho diseños. Las dos últimas filas tienen un tono semejante. En CPM los remates se redondean y la barra de la H y las uniones de la m merecen revisión ampliada. El área total no mide la distribución local de la tinta ni garantiza igualdad perceptiva.

Las láminas usan los avances y kerning de CPM 0 para todas las filas, sin ligaduras. Se rasterizan a 500 px/em y se reducen a 64 y 24 px/em para aislar el dibujo. La medición suma áreas vectoriales de los glifos del texto registrado, con repeticiones, en unidades de 1000 por em. Para CM se cuentan píxeles de METAFONT a 500 px/em. No se simulan hinting ni métricas propias de MLModern.

El ensayo parte de los UFO de grado cero. El desplazamiento usa una cuerda de semilongitud 320 sobre 4000, limitada a 130 en H, I y T para preservar trazos rectos. Cambia la interpolación de los grados intermedios. El +25 mostrado corresponde a 0.100. Los 16 tamaños por cinco pesos por cinco grados (0, 25, 70, 105, 140) pasaron las pruebas de check_weight, incluida la igualdad de composición. La referencia visual se ha calibrado solo en regular.

## Reproducción histórica

Usar la revisión 970bb54 para este ensayo. La [versión actual](../grade175/README.md) integra el grado ampliado.

Después de [compilar 0.100](../../docs/prototype.md), ejecutar desde la raíz en el mismo entorno

```sh
python scripts/grade_trial.py
python scripts/compare_grade.py
```

El primer paso genera y valida la variable experimental en build/grade. Comparte nombres internos con 0.100 y debe probarse localmente sin instalarla. El segundo lee ~/Downloads/mlmodern.zip (MLModern 2.0a, Daniel Benjamin Miller y colaboradores, avisos en el README del ZIP) en memoria para producir las láminas. No se incorporan archivos ni contornos de MLModern a CPM. El SHA-256 del archivo de referencia figura en comparison.json.
