# Romana variable de Computer Postmodern · opsz

![Hamburgerfontsiv al mismo cuerpo en las ocho instancias](optical-word.png)

Prototipo de investigación de la [issue 4](https://github.com/a-berg/computer-postmodern/issues/4). Contiene los 46 caracteres de [la selección](../../specimens/prototype.json) y .notdef. Las etiquetas de la imagen indican el diseño TeX. Todas las filas usan la misma escala de 105 píxeles por em.

## Decisión de diseño

Conservamos los ocho originales como maestros de interpolación lineal por tramos. El [ensayo de tres maestros](../optical-o/README.md) daba a la o de 8 pt unas 41 unidades extra por mil. Elegimos cmr10 por defecto porque es la referencia regular común al estudio de peso. Limitamos los extremos a los diseños disponibles para evitar extrapolaciones. Cada instancia Roman lleva el cuerpo TeX en el nombre. Para mantener el tamaño físico en aplicaciones de 72 puntos por pulgada usamos `opsz = cuerpo TeX × 72 / 72,27`. El valor de cmr17 es 17,28 pt TeX.

| Instancia | opsz | Superposición mediana | Mínima | Pruebas |
|---|---:|---:|---:|---|
| Roman 5 | 4,98132 | 99,09 % | 97,29 % | [Forma](compare-5.png) · [Lectura](reading-5.png) |
| Roman 6 | 5,97758 | 99,09 % | 98,25 % | [Forma](compare-6.png) · [Lectura](reading-6.png) |
| Roman 7 | 6,97385 | 98,84 % | 96,73 % | [Forma](compare-7.png) · [Lectura](reading-7.png) |
| Roman 8 | 7,97011 | 99,16 % | 97,50 % | [Forma](compare-8.png) · [Lectura](reading-8.png) |
| Roman 9 | 8,96638 | 98,95 % | 97,25 % | [Forma](compare-9.png) · [Lectura](reading-9.png) |
| **Roman 10** | **9,96264** | 99,00 % | 97,80 % | [Forma](compare-10.png) · [Lectura](reading-10.png) |
| Roman 12 | 11,95517 | 99,01 % | 97,62 % | [Forma](compare-12.png) · [Lectura](reading-12.png) |
| Roman 17.28 | 17,21544 | 98,74 % | 97,74 % | [Forma](compare-17.28.png) · [Lectura](reading-17.28.png) |

## Reproducción

Probado en Linux con Python 3.14, METAFONT 2.71828182 (TeX Live 2026), Potrace 1.16 y Cairo. Instalar también las cabeceras de desarrollo de Cairo y pkg-config si se compila pycairo. Desde la raíz del repositorio en un entorno Python aislado ejecutar

```sh
(cd sources/upstream/computer-modern && sha256sum -c SHA256SUMS)
python3 -m pip install -r requirements-contours.txt
python3 scripts/build_opsz.py
python3 scripts/check_opsz.py
PYTHONPATH=scripts python3 -m unittest discover -s tests -v
```

En `build/opsz/` quedan ocho UFO 3 editables, CPM.designspace, ComputerPostmodern-Optical.ttf y las pruebas en proofs/. La compilación regenera los UFO, así que hay que copiar los archivos antes de editarlos manualmente. El binario es experimental, sin hinting, con un único eje. Conservamos las muestras y las mediciones en Git. Los originales son de D. E. Knuth y los derivados llevan nombres propios. Se mantienen los [avisos de procedencia](../../sources/upstream/computer-modern/PROVENANCE.md) y el [criterio de atribución del experimento](../contours/NOTICE.md).

## Método y revisión

1. METAFONT neutro produce mapas GF a 2048 píxeles por em y métricas TFM. Para este subconjunto los 45 caracteres con tinta coinciden con sus posiciones en CM, como se comprueba en las hojas. El espacio usa SPACE. Potrace extrae los contornos. Se descartan residuos de área inferior o igual a 2 unidades cuadradas sobre 1000, presentes en la y.
2. Ordenamos los anillos por área y los dos puntos por altura. Una correlación circular alinea posición y tangentes. Emparejamos en orden cíclico los giros pronunciados con los de cmr10 y subdividimos simultáneamente las curvas según el peor ajuste de los ocho maestros. Se ajustan cuadráticas directamente para TrueType y se conservan rectas cuando basta con ellas. La tolerancia objetivo de ajuste es 0,55 por mil. No se garantiza ese error respecto a MF.
3. En la primera revisión ampliada algunos remates de H y n acababan en punta entre maestros. La correspondencia cíclica sustituyó a la búsqueda local de esquinas. La H pasó de 190 a 154 puntos y la n de 105 a 96. La prueba de regresión cuenta 20 y 12 giros fuertes respectivamente. Los [primeros 15 glifos](transition-0.png), [segundo grupo](transition-1.png) y [último grupo](transition-2.png) muestran todas las anclas y los siete puntos medios a escala fija. En la revisión se conservan los extremos planos, los hombros de m y n, el ojo de e, el enlace de g y la apertura de a. Las diagonales y las contraformas estrechas de A y 4 mantienen su continuidad. Persisten pequeñas irregularidades propias del trazado a gran ampliación.
4. FontTools comprueba compatibilidad entre UFO. Tras reabrir el TTF se revisan 58 posiciones, incluidas las mitades entre el valor por defecto y los extremos. Se comprueban cierres, sentido, área mínima, segmentos con extremos coincidentes y número de anillos tras simplificar. No aparecieron fallos. El muestreo no demuestra ausencia de defectos en cada coordenada continua.
5. [Mediciones](audit.json) en unidades de fuente (4000 por em). HarfBuzz 15.0.0 con kern activo y liga/clig desactivados verifica 368 avances y 16 200 pares entre glifos con tinta frente a TFM. El error máximo por mil fue 0,165 en avance y 0,123 en kerning, redondeando hacia arriba. Las instancias con nombre también se comprobaron en FreeType mediante Pillow. Para reproducirlas con Pillow es preferible set_variation_by_name, pues set_variation_by_axes truncó las coordenadas fraccionarias en la versión probada.
6. Las 360 superposiciones usan otra ejecución de MF a 1536 píxeles por em y Cairo sin suavizado, con origen común. Negro indica tinta compartida, rojo solo MF y azul solo el prototipo. Se mide intersección sobre unión. La coma de 7 pt presenta el menor valor. Conserva el terminal y el descenso, con discrepancias de borde perceptibles al ampliar. Los dibujos pequeños son más anchos y robustos, con menor contraste. En los grandes se afinan remates y travesaños.
7. Las hojas A4 de 300 ppp se revisaron en pantalla. Para imprimirlas usar tamaño real. Cada pareja muestra primero CM con posiciones TFM y debajo el prototipo con avances HarfBuzz, a partir de las mismas máscaras de alta resolución reducidas con Lanczos. En las secuencias minimum, AVA, To y Hamburgerfontsiv se mantiene el ritmo de los originales. Las combinaciones de f quedan muy juntas sin ligaduras. Se mantienen como controles para la integración. Falta valorar impresión física y los ejes de peso y grado en sus propias etapas.
