# Peso y grado en la romana de Computer Postmodern

[Issue 5](https://github.com/a-berg/computer-postmodern/issues/5) · [Mediciones](results.json) · [Contraste con METAFONT y TFM](references.json)

![Peso y grado a 10 pt TeX](weight-grade-10.png)

Cada grupo recorre los grados 0, 12,5 y 25 a peso fijo. Los cinco pesos van de 400 a 700. Las láminas de [5 pt](weight-grade-5.png), [10 pt](weight-grade-10.png) y [17,28 pt](weight-grade-17.28.png) amplían los tres diseños a la misma escala para cada columna. El título indica el diseño óptico en puntos TeX. La primera columna usa 77,5 píxeles por em y la segunda 56, con redondeo de la imagen a píxeles enteros.

## Maestros

![CM original regular, negrita y negrita expandida](originals.png)

Adoptamos 400 como regular predeterminada y 700 para la negrita sin expansión. Es la pareja de diseños de texto disponible a 10 pt. La referencia BX sirve para apreciar la expansión de anchura. Las hojas [cmr10](cmr10.png) y [cmb10](cmb10.png) superponen los originales en rojo y el prototipo en azul, con tinta coincidente en negro.

En unidades de 1/36 de punto TeX, de cmr10 a cmb10 el asta minúscula pasa de 25 a 41, la mayúscula de 32 a 51, el filete de 9 a 17 y el ajuste de anchura de 0 a 10. La unidad de anchura sigue siendo 20. Por eso H cambia de avance y o puede mantenerlo. Cada maestro recibe sus métricas y pares de su propio TFM. A 10 pt el avance de H pasa de 3000 a 3133 unidades sobre 4000 y el de o se mantiene en 2000.

Conservamos los [ocho diseños ópticos](../opsz/README.md). A 10 pt usamos directamente ambos originales. Para las otras siete negritas trasladamos a cada romana las diferencias dimensionales de cmb10 respecto a cmr10 normalizadas por em, con suelo en cero, conservando los interruptores del diseño óptico. Los archivos cpmheavy son hipótesis propias. Sus mediciones verifican la reconstrucción de esos diseños derivados. La única validación directa con negrita original sin expansión es a 10 pt.

El trazado conjunto de las 16 fuentes base usa alineación monótona de posiciones y tangentes con cmr10 como referencia. Así se evitan las correspondencias erróneas entre remates con distinto número de esquinas, especialmente en H, m, n y T. En la y se omiten restos menores o iguales a 40 unidades cuadradas sobre una escala de 1000. Se conservan las atribuciones y condiciones de [los originales de Knuth](../../sources/upstream/computer-modern/PROVENANCE.md).

## Grado y composición

El origen 0 conserva el dibujo reconstruido. El segundo maestro desplaza los puntos en la normal exterior estimada con una cuerda del polígono de control, hasta 8 unidades por lado sobre 4000. Son unas 4 unidades extra por mil de grosor en un asta recta. La escala positiva responde al objetivo de oscurecer el texto. El ensayo a +50 produjo cruces cerca de las uniones de m, 6 y 9. Limitamos el prototipo a +25. El grado es una decisión experimental, sin equivalente directo de CM.

| Peso a 10 pt | Avance de Hamburgerfontsiv con GRAD 0 | +12,5 | +25 | Aumento de tinta del repertorio a +25 |
|---|---:|---:|---:|---:|
| 400 | 31267 | 31267 | 31267 | 7,43 % |
| 550 | 31498 | 31498 | 31498 | 5,77 % |
| 700 | 31726 | 31726 | 31726 | 4,74 % |

Los avances incluyen kerning y se expresan en unidades de fuente (4000 por em). La tinta suma el área de los 45 glifos visibles, una vez cada uno. Los 46 caracteres incluyen el espacio. Se añade .notdef.

## Validación y límites

- 32 UFO compatibles. En 16 posiciones ópticas, cinco pesos y tres grados se comprobaron sentido y número de anillos tras simplificación, remates de H y n y aumento de área por glifo al subir el grado. El área total creció también con el peso. En la revisión visual se mantienen las aperturas de e y a, los hombros y los ojos de las cifras. El contraste baja en la negrita pequeña. La de exhibición conserva filetes más finos.
- HarfBuzz con kern activo y liga/clig desactivados comparó sin tolerancia las posiciones, identificadores y avances en los textos del prototipo y los 2025 pares entre caracteres visibles. Se comparó el contenido íntegro de cada línea al componer por palabras en cajas de 12, 24 y 36 em. En las 80 parejas de tamaño y peso la composición fue idéntica entre grados. El informe conserva los recuentos de líneas. HVAR y el almacén de variaciones GDEF que usa GPOS carecen de regiones activas de grado. Los puntos fantasma horizontales de gvar tampoco reciben desplazamientos de grado.
- Segunda rasterización de MF a 1536 píxeles por em frente a trazado a 2048. En las 16 bases el error absoluto máximo de avance fue inferior a 0,168 por mil y el de kerning inferior a 0,123 por mil. La menor intersección sobre unión de tinta de cmb10 fue del 98,40 %.
- Las pruebas muestrean el espacio de diseño. Quedan la revisión conjunta del hito, la impresión física y la evaluación en aplicaciones. Es un prototipo sin hinting.

## Reproducción histórica

Usar la revisión 970bb54 para este ensayo. La [versión actual](../grade175/README.md) integra el grado ampliado.

Usar el [entorno de opsz](../opsz/README.md#reproducción) con requirements-contours.txt y ejecutar desde la raíz

```sh
python3 scripts/build_weight.py
python3 scripts/check_weight.py
python3 scripts/proof_weight.py
PYTHONPATH=scripts python3 -m unittest discover -s tests -v
```

En build/weight se regeneran ComputerPostmodern-Test.ttf, CPM.designspace, los UFO que enumera el designspace y las pruebas en proofs/. Copiar los maestros antes de editarlos. Git contiene el código y las evidencias del ensayo. La compilación local genera el binario.
