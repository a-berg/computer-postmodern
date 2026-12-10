# METAFONT a contornos: prueba de concepto

Resultado de la [issue #3](https://github.com/a-berg/computer-postmodern/issues/3), realizado el 2026-12-10. El objetivo es elegir una vía de trabajo y comprobar una interpolación reducida; no convertir ya el repertorio completo ni publicar una fuente.

## Decisión de trabajo

Se adopta **UFO 3 con curvas cúbicas y designspace** como representación editable del prototipo. Para obtener maestros fieles, se usará la salida neutral de METAFONT como referencia, con trazado de alta resolución y **reconstrucción de curvas con puntos semánticos compartidos**. Potrace ayuda a obtener una referencia de contorno; sus puntos automáticos no se aceptan como maestros directamente.

La prueba reconstruye la `o` con extremos compartidos y topología idéntica en cuatro diseños. Los glifos con remates, uniones y cambios de rama requerirán establecer su propia correspondencia de puntos y posiblemente edición manual. La extracción directa mediante `mfplain` queda como herramienta de diagnóstico: esta implementación no alcanza la fidelidad y compatibilidad necesarias para adoptarla sin correcciones.

## Alcance y referencias

- Diseños: `cmr5`, `cmr10`, `cmr17` (17,28 pt TeX) y `cmb10`.
- Glifos estudiados: `H`, `n`, `o`, `e`, `a`: 20 combinaciones de diseño y glifo.
- Referencia: los `.mf` suministrados en este repositorio, intactos, con `blacker=0`, `fillin=0` y `o_correction=1`.
- Comparación rasterizada a 1024 y 2048 píxeles por cuerpo de diseño: 40 casos por método.
- Coordenadas normalizadas a 1000 unidades por cuerpo de diseño. Es una unidad de trabajo del experimento, no una decisión irreversible sobre la UPM final.

No se usa material de LM, NCM o MLModern. Los avances de los UFO proceden de las métricas TFM originales del inventario. No se implementan `wght` ni `GRAD` en esta prueba.

## Métodos comparados

### A. Extracción vectorial con mfplain y mplib

LuaTeX proporciona el motor MetaPost `mplib`; la macro oficial `mfplain.mp` permite procesar los programas originales. Se exportan las curvas y operaciones de dibujo de los cinco glifos seleccionados. Se expanden las plumas circulares presentes en ellos y se ejecutan, en su orden original, las uniones negras y sustracciones blancas mediante Skia PathOps.

El script rechaza operaciones que no estén soportadas en este conjunto, como plumas elípticas; no pretende ser un conversor general de MetaPost. `mfplain` usa una equivalencia de 0,99626 bp por punto TeX, que se revierte al normalizar las coordenadas. Se ajusta su escala de trabajo a 2048 píxeles por cuerpo; no se ajusta cada glifo contra la referencia para mejorar artificialmente la coincidencia.

Este método evita el trazado de bitmaps, pero **eso no garantiza equivalencia con METAFONT**: `mfplain` sustituye funciones de redondeo y ajuste, y el tratamiento de plumas y operaciones booleanas introduce otras diferencias. La implementación presenta diferencias visibles en hombros y terminales; las booleanas también producen cambios de topología o fragmentos pequeños que deben investigarse.

### B. METAFONT, GF y Potrace

Se compilan los mismos originales con METAFONT. Un filtro de salida conserva solo los glifos seleccionados sin modificar los archivos originales. El decodificador GF conserva sus coordenadas y línea base; añade ocho píxeles de margen para detectar diferencias de borde fuera de la tinta original.

Los bitmaps se trazan con Potrace 1.16: `--turdsize 0 --alphamax 1 --opttolerance 0.2`. El SVG de Potrace usa coordenadas en décimas de píxel con una transformación de grupo; se aplica esa transformación explícitamente antes de normalizar. No se alinean los glifos individualmente con la referencia.

### C. Reconstrucción compatible de la o

A partir del trazado a 2048 píxeles se separan el contorno exterior y el interior, se conserva su orientación y se identifican cuatro extremos por contorno. Cada cuadrante se reconstruye con ocho tramos cúbicos: **32 tramos por contorno**, con el mismo orden y puntos de inicio en los cuatro diseños. Los puntos de control se ajustan por mínimos cuadrados, con tangentes compartidas en los extremos.

Este número de curvas es deliberadamente conservador para la prueba; deberá reducirse donde sea posible al desarrollar los maestros. El procedimiento está limitado a los dos anillos suaves de la `o`. No debe aplicarse indiscriminadamente a esquinas, remates u otros glifos.

## Resultados de fidelidad

La medida utilizada es la intersección de tinta dividida por su unión (**IoU**) entre el contorno rasterizado mediante Cairo y la referencia METAFONT. El antialias está desactivado durante la medición. La normalización es común y no incluye ajustes por glifo.

| Referencia | Extracción directa: mínimo–máximo | Potrace: mínimo–máximo |
| --- | ---: | ---: |
| 1024 píxeles por cuerpo | 92,21–99,34 % | 98,67–99,92 % |
| 2048 píxeles por cuerpo | 92,45–99,74 % | 99,27–99,93 % |

Potrace coincide mejor con el bitmap que traza; esta medida no demuestra fidelidad a una curva ideal independiente de la resolución. Un IoU alto tampoco basta para aprobar calidad tipográfica o interpolación.

| o reconstruida | IoU frente a MF a 2048 | Máximo error muestreado del ajuste al trazado, en unidades por 1000 |
| --- | ---: | ---: |
| cmr5 | 99,757 % | 0,187 |
| cmr10 | 99,701 % | 0,177 |
| cmr17 | 99,542 % | 0,256 |
| cmb10 | 99,816 % | 0,140 |

El error de ajuste se mide en las muestras del algoritmo respecto a Potrace. No es una cota formal de distancia de Hausdorff ni mide por sí solo el error respecto al diseño original.

[Informe numérico completo](../experiments/contours/report.json).

![Comparación de MF y extracción directa: negro coincidencia, rojo solo MF, azul solo vector](../experiments/contours/comparison.png)

Los paneles amplían cada glifo para comparar los dos métodos superpuestos. No están destinados a comparar anchos entre paneles como si compartiesen una única escala física.

## Compatibilidad e interpolación

FontTools detecta incompatibilidades de nodos, tipos de segmento u orden de contornos en todos los glifos trazados automáticamente. En la extracción directa solo la `o` pasa este análisis entre los cuatro diseños; esto no corrige su diferencia visual respecto a MF.

La `o` reconstruida pasa el análisis de compatibilidad de FontTools en los cuatro maestros **sin incidencias**. Se interpolan las parejas `cmr5–cmr10` y `cmr10–cmr17` en `t=0,25`, `0,5` y `0,75`: seis dibujos intermedios que conservan los dos contornos al simplificar sus geometrías. Las transiciones se han renderizado y revisado visualmente; no se observan cruces de contornos o cierres de contraforma en estas muestras.

![Anclas reconstruidas y transiciones de la o](../experiments/contours/compatible-o.png)

La fila superior muestra superposiciones ampliadas respecto a MF. Las dos inferiores muestran las interpolaciones a una escala de salida común. La comprobación de FontTools es un diagnóstico y el muestreo es finito: no constituye una prueba de calidad para todos los puntos del espacio de diseño.

El [designspace de investigación](../experiments/contours/cpmprobe-compatible-o.designspace) referencia tres UFO regulares de una sola letra. Usa tamaños nominales 5, 10 y 17,28 para explorar la interpolación; **no fija el mapeo final de opsz**. `cmb10` queda como cuarto maestro de contraste independiente. Interpolar formas no demuestra que los tamaños intermedios reproduzcan los otros diseños ópticos originales: habrá que contrastarlos y añadir maestros o ajustar el mapeo en la issue #4.

## Archivos editables y condiciones

Los [artefactos del experimento](../experiments/contours/) incluyen cuatro UFO `cpmprobe-*-compatible-o.ufo` y cuatro UFO diagnósticos de extracción directa. Estos últimos tienen incompatibilidades conocidas y **no son maestros aprobados**. No se genera todavía una fuente OpenType instalable.

Los nombres de los archivos derivados y de la familia de investigación son nuevos. Se conservan las atribuciones a D. E. Knuth en los UFO y las condiciones heredadas en [NOTICE.md](../experiments/contours/NOTICE.md); ningún `.mf` original ha cambiado. La OFL del trabajo propio no se presenta como relicenciamiento automático del material heredado. Estas condiciones deberán mantenerse y revisarse al preparar una futura distribución de fuentes.

La macro `sources/upstream/metapost/mfplain.mp` se conserva sin cambios, declara dominio público y tiene su propio archivo de procedencia y checksum. Es una dependencia de herramienta, no un diseño alternativo de CM.

## Reproducción

Herramientas del sistema: Python 3, METAFONT, LuaTeX y Potrace. Dependencias Python fijadas en `requirements-contours.txt` (incluye las de `requirements-research.txt`). Las versiones utilizadas figuran en el informe JSON; no se instalaron herramientas nuevas en el sistema.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-contours.txt
.venv/bin/python scripts/experiment_contours.py
PYTHONPATH=scripts .venv/bin/python -m unittest discover -s tests -v
```

La salida regenerada va a `build/issue3/results/`, con JSON, dibujos, GF, registros, SVG, UFO y designspace. `--output` permite elegir otra carpeta. Las instantáneas revisadas se conservan en `experiments/contours/`; no se sobrescriben automáticamente.

Se han comprobado por separado: lectura de opcodes GF con una figura conocida de coordenadas negativas; ida y vuelta de un rectángulo entre raster, Potrace y contorno, conservando origen y escala; y reconstrucción de un anillo de geometría conocida, conservando topología y área. La reconstrucción y el inventario deben poder regenerarse y los checksums originales deben seguir coincidiendo.

## Próximo paso

Construir los maestros de `opsz` extendiendo esta disciplina de referencias y correspondencia semántica al resto del repertorio. Priorizar `H`, `n`, `e` y `a`, especialmente remates, terminales y cambios de rama; reducir nodos donde lo permita la fidelidad. Comprobar los diseños ópticos intermedios originales, la lectura al cuerpo correspondiente y las métricas antes de ampliar el espacio de ejes.

La prueba elige una vía de reconstrucción controlada y demuestra la interpolación inicial. No aprueba una conversión automática universal ni resuelve todavía los ejes `wght` y `GRAD`.

## Referencias

- [MetaPost: manual y diferencias frente a METAFONT](https://tug.ctan.org/systems/doc/metapost/mpman.pdf), apéndice sobre `mfplain`.
- [TeX FAQ: obtener contornos desde METAFONT](https://texfaq.org/FAQ-textrace).
- [Especificación UFO 3](https://unifiedfontobject.org/versions/ufo3/).
- [Condiciones Knuth en CTAN](https://ctan.org/license/knuth), junto con los avisos conservados en nuestros originales.
