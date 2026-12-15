# Computer Postmodern Test 0.100

[Issue #6](https://github.com/a-berg/computer-postmodern/issues/6) · [Repertorio](../specimens/prototype.json) · [Láminas y mediciones](../experiments/weight/README.md)

## Compilar desde una copia limpia

Desde la raíz, con Python 3.14.7, METAFONT 2.71828182 (TeX Live 2026 con base mf), Potrace 1.16, Cairo 1.18.4 y FreeType 2.14.3 en Linux. Para compilar pycairo hacen falta cabeceras de Cairo y Python, compilador C y pkg-config. Las versiones de las dependencias Python directas están en [requirements-contours.txt](../requirements-contours.txt) y [requirements-research.txt](../requirements-research.txt).

```sh
set -e
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-contours.txt
(cd sources/upstream/computer-modern && sha256sum -c SHA256SUMS)
export PYTHONPATH="$PWD/scripts"
python -m unittest discover -s tests
python scripts/build_weight.py
python scripts/check_prototype.py
python scripts/check_weight.py
python scripts/proof_weight.py
cp specimens/review.html OFL.txt sources/upstream/computer-modern/PROVENANCE.md build/weight/
```

Abrir build/weight/review.html en Firefox junto a ComputerPostmodern-Test.ttf. La página funciona sin instalar la fuente. Arriba se fija GRAD 0 y abajo se aplica el grado elegido. La marca vertical señala el final de la palabra, ampliada al doble del cuerpo del párrafo. El control óptico convierte puntos TeX a puntos OpenType mediante 72/72,27. Se desactiva la selección óptica automática.

El archivo build/weight/CPM.designspace enumera los 32 maestros UFO 3. Guardar una copia antes de editar. Para conservar cambios en los UFO, ejecutar `python scripts/build_weight.py --from-ufo` y repetir las validaciones. Sin esa opción se regeneran los maestros desde METAFONT. Las fuentes editables de referencia son los scripts y los parámetros del repositorio. Los productos de build/ son locales.

## Verificación de la revisión 0.100

Dos compilaciones, una desde un árbol sin productos previos y otra en el directorio de trabajo, y la recompilación desde UFO produjeron el mismo SHA-256 en el entorno indicado. Se reutilizaron dependencias instaladas. No se comprobó la instalación en otro sistema.

```
5144718eee28b7ba48f740740d341333a8c05e5cf0b53b772c0ece75e3486c2c
```

- TrueType variable, 4000 unidades por em, 46 caracteres y .notdef. opsz de 4,98132 a 17,21544 con origen 9,96264, wght de 400 a 700 y GRAD de 0 a 25. Los dos últimos parten del mínimo.
- check_prototype.py comprueba tablas, nombres, cobertura, rangos y sumas de comprobación. FreeType produjo tinta para los 45 caracteres visibles tanto en la variable como en las instancias estáticas en 27 posiciones. La prueba detecta glifos vacíos, sin exigir igualdad de píxeles.
- check_weight.py verificó los 32 maestros y [240 posiciones](../experiments/weight/results.json). En cada combinación de peso y diseño óptico, los tres grados conservaron avances, posiciones con kerning y composición en cajas de 12, 24 y 36 em. En Firefox 157.0 a 10 pt TeX, peso 400 y cuerpo ampliado de 36 pt, la palabra midió 375,20 px a ambos extremos de grado.
- Las superposiciones de [cmr10](../experiments/weight/cmr10.png) y [cmb10](../experiments/weight/cmb10.png) conservan los remates de H y los ojos de la g. Las diferencias de borde son pequeñas. El mínimo de coincidencia de tinta por glifo a 10 pt es 97,80 % y 98,40 % respectivamente. Las imágenes y JSON regenerados coinciden byte a byte con los del ensayo de peso.
- Revisar especialmente la apertura de e en la [negrita pequeña](../experiments/weight/weight-grade-5.png) y los filetes a [17,28 pt](../experiments/weight/weight-grade-17.28.png). Solo la negrita de 10 pt procede directamente de cmb10. Las otras siete extrapolan ese cambio de peso. GRAD es experimental. Sin hinting, ligaduras ni pruebas en papel. Pendiente de valoración del autor.

## Atribución y alcance

Los [originales de Donald E. Knuth](../sources/upstream/computer-modern/PROVENANCE.md) mantienen sus avisos y condiciones. Los controladores experimentales se llaman cpmheavy*.mf y los UFO y la familia generada usan nombres propios, conforme a la [condición de renombrado](https://ctan.org/license/knuth). Conservar los avisos si se comparten fuentes editables. No se incorporan archivos de LM, NCM ni MLModern.

Las aportaciones propias, incluidos UFO y TTF, llevan [OFL 1.1](../OFL.txt) con Computer Postmodern como nombre reservado. Acompañar cualquier copia con OFL.txt y PROVENANCE.md. El TTF identifica al autor, la procedencia y la licencia en la tabla name. Esta revisión local no constituye una publicación.
