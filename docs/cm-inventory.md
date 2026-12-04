# Inventario inicial de Computer Modern

Resultado de la [issue #1](https://github.com/a-berg/computer-postmodern/issues/1). Se han examinado los originales de `sources/upstream/computer-modern/mf/`, sin modificarlos. La [procedencia y condiciones originales](../sources/upstream/computer-modern/PROVENANCE.md) siguen siendo aplicables.

## Referencias seleccionadas

| Grupo | Archivos | Función en el proyecto |
| --- | --- | --- |
| Romana regular | `cmr5`, `cmr6`, `cmr7`, `cmr8`, `cmr9`, `cmr10`, `cmr12`, `cmr17` | Ocho referencias ópticas, con el cuerpo real declarado en cada archivo. |
| Negrita sin extensión general | `cmb10` | Referencia principal de contraste con la regular a 10 pt para investigar peso sin adoptar directamente la anchura de BX. No es una regular engrosada a métricas constantes. |
| Negrita extendida | `cmbx5`, `cmbx6`, `cmbx7`, `cmbx8`, `cmbx9`, `cmbx10`, `cmbx12` | Referencias del comportamiento óptico de la negrita; ayudan a distinguir peso y extensión. No se declaran maestros finales. |

Para el primer experimento se propone comparar `cmr5`, `cmr10` y `cmr17`, además de `cmb10` y `cmbx10`. El resto permite comprobar las posiciones intermedias sin inventar sus cambios ópticos. No se extrapolará automáticamente el peso de `cmb10` a todos los cuerpos, ni se supondrá que BX puede convertirse a B mediante una mera compresión horizontal.

`cmr17.mf` declara **17,28 pt TeX**, no 17 pt. El nombre del archivo no determina el valor exacto del diseño.

## Unidades y normalización

La mayoría de dimensiones están expresadas como múltiplos de `1/36pt#`. El sufijo `#` identifica las dimensiones independientes de la resolución que después se convierten en medidas rasterizadas. Algunas dimensiones usan directamente `pt#`.

El inventario conserva expresión original, línea, fracción exacta en puntos TeX y valor normalizado como `1000 × dimensión / font_size`. Esta normalización permite comparar diseños a igual escala; no declara todavía la UPM de la fuente final. Tampoco divide por `font_quad`: el cuadratín TFM es un parámetro de espaciado que puede variar entre diseños.

En `plain.mf`, `pt` equivale a `1/72.27` de pulgada. El eje OpenType `opsz` usa puntos de `1/72` de pulgada. Su equivalencia física sería `pt_OT = pt_TeX × 72/72.27`; el JSON la registra como dato informativo. Queda por decidir si las instancias se etiquetarán mediante esa equivalencia física o mediante una correspondencia óptica nominal documentada.

## Mapa de los parámetros

Los 16 archivos comparten **48 dimensiones** y el controlador `roman.mf`. Los ajustes escalares y booleanos se conservan como expresiones literales: el extractor no ejecuta METAFONT.

| Grupo | Parámetros | Qué debemos observar |
| --- | --- | --- |
| Anchura y ajuste | `u#`, `width_adj#`, `serif_fit#`, `cap_serif_fit#`, `letter_fit#` | Construcción horizontal, márgenes y avances; afectan también al color del párrafo. |
| Alturas y profundidades | `body_height#`, `asc_height#`, `cap_height#`, `fig_height#`, `x_height#`, `math_axis#`, `bar_height#`, `comma_depth#`, `desc_depth#` | Proporciones verticales, altura de la barra de la e y relación entre figuras y letras. |
| Trazos, curvas y terminales | `crisp#`, `tiny#`, `fine#`, `thin_join#`, `hair#`, `stem#`, `curve#`, `ess#`, `flare#`, `dot_size#`, `cap_hair#`, `cap_stem#`, `cap_curve#`, `cap_ess#`, `rule_thickness#` | Contraste, grosor de astas y curvas, puntos, terminales y detalles finos. |
| Remates y correcciones | `dish#`, `bracket#`, `jut#`, `cap_jut#`, `beak_jut#`, `beak#`, `vair#`, `notch_cut#`, `bar#`, `slab#`, `cap_bar#`, `cap_band#`, `cap_notch_cut#`, `serif_drop#`, `stem_corr#`, `vair_corr#`, `apex_corr#` | Remates, transiciones, barras, uniones y correcciones locales. No todo es grosor global. |
| Rebasamientos | `o#`, `apex_o#` | Overshoot de curvas y vértices; revisar junto con las correcciones del modo de salida. |

Entre los ajustes sin unidades destacan `superness`, `superpull` y `beak_darkness` para curvas y remates; `fudge` para ciertos trazos; `hefty` para ramas de construcción; y `ligs` para el repertorio de ligaduras. `slant`, `serifs`, `monospace`, `variant_g` y `math_fitting` delimitan decisiones de estilo y espaciado. No se convertirán todos en ejes continuos.

## Qué enseña la comparación

La [tabla generada](data/cm-summary.md) y el [inventario completo](data/cm-parameters.json) permiten comprobar estos valores:

- `cmr5` tiene un `stem#` normalizado de 88,889 y un `hair#` de 41,667; `cmr10`, de 69,444 y 25; `cmr17`, de 53,048 y 17,683. Las pequeñas ganan grosor relativo, especialmente en los finos. Un escalado uniforme de `cmr10` no recupera los otros diseños.
- `u#` baja de 69,444 a 55,556 y 52,244 en esos tres diseños. `letter_fit#` pasa de 27,778 a 0 y −5,787. La variación óptica incluye anchura y ajuste, además de contraste.
- La altura de x regular normalizada se mantiene en 430,556 hasta `cmr12`; en `cmr17` es aproximadamente 430,491 por sus dimensiones declaradas. No debemos inventar una gran variación de altura de x para simular `opsz`.
- `cmb10` y `cmbx10` comparten `stem#=41/36pt#`, `hair#=17/36pt#` y `curve#=46/36pt#`. Cambian `u#`, `width_adj#`, `cap_serif_fit#` y `cap_jut#`. La diferencia B/BX no representa simplemente más peso.
- Frente a `cmr10`, `cmb10` cambia también altura de x, posición de la barra, remates, overshoot y parámetros de curvas. `wght` necesita compensaciones de diseño, no solo ensanchar astas.

## Separar GRAD de wght exige controlar las métricas

Los avances no dependen exclusivamente de `u#`. Ejemplos trazables en los originales:

- `romanl.mf:142`: la e parte de `7.25u# + max(.75u#, .5curve#)`. Aumentar `curve#` puede cambiar el avance incluso manteniendo `u#` fijo.
- `romanl.mf:16`: el ajuste de la a cambia cuando `hair# + .5stem# > 1.5u#`. Una interpolación de parámetros puede cruzar esa condición y provocar una discontinuidad de espaciado y construcción.
- `romanu.mf:218–220`: H combina `13u# + width_adj#` con ajustes de `cap_serif_fit#` en ambos lados.
- `cmbase.mf:468–476`: `normal_adjust_fit` modifica `charwd` mediante `2letter_fit#` y los ajustes laterales.
- `roman.mf` define espacio, cuadratín y kerning a partir de `u#` y `letter_fit#`; `romlig.mf` añade reglas de ligaduras y kerning de f. `cmr5` usa `ligs=1`, frente a `ligs=2` de las otras regulares: el repertorio y las sustituciones no son continuos.

Para `GRAD`, el requisito es variar la densidad visual conservando los avances y el posicionamiento para cada pareja fija `(opsz, wght)`: una misma secuencia debe tener idéntica longitud de composición en todos los grados. Habrá que comprobar contraformas, colisiones y márgenes; fijar avances no garantiza por sí solo un espaciado visual satisfactorio. `wght` tendrá avances y espaciado ajustados al diseño de cada peso, siguiendo CM; no se le impone la invariancia de longitud entre grados.

`blacker` es una corrección del dispositivo, aplicada en unidades de píxel al convertir parte de las dimensiones; no es un eje de diseño independiente de la resolución. `fillin` y `o_correction` también intervienen en el resultado. No se adopta `blacker` directamente como implementación de `GRAD`, ni como prueba histórica de cómo debía verse toda impresión de CM.

## Comprobación ejecutada con METAFONT

Se compilaron los **16 controladores originales** con un modo de referencia de 2601,72 ppp, `blacker=0`, `fillin=0`, `o_correction=1`, `proofing=0` y `fontmaking=1`. Equivale a 36 píxeles por punto TeX. Se verificó en los logs que se cargaron los archivos suministrados en este repositorio, y se leyeron sus TFM mediante FontTools.

Los avances siguientes están multiplicados por 1000 respecto al cuerpo de diseño; incluyen la cuantización de METAFONT/TFM y se redondean aquí a tres decimales:

| Referencia | H | O | a | e | n |
| --- | ---: | ---: | ---: | ---: | ---: |
| cmr5 | 980,573 | 1027,796 | 680,567 | 611,120 | 750,012 |
| cmr10 | 750,002 | 777,781 | 500,002 | 444,446 | 555,557 |
| cmr17 | 693,315 | 719,837 | 458,618 | 406,375 | 510,862 |
| cmb10 | 783,336 | 750,003 | 486,113 | 466,667 | 555,557 |
| cmbx10 | 899,996 | 863,884 | 559,024 | 527,081 | 638,885 |

Que `n` conserve el avance en B a 10 pt no implica que lo conserve toda la fuente: e, a y H no lo hacen. Los [resultados completos y el entorno de medición](data/cm-reference-metrics.json) están versionados. Es una comprobación de métricas originales, no una validación de contornos ni de una fuente variable.

## Reproducir

El inventario solo requiere Python 3 y su biblioteca estándar:

```sh
python3 scripts/inventory_cm.py
python3 scripts/inventory_cm.py --check
```

La medición requiere además METAFONT con `plain.mf` y FontTools. El entorno usado tiene METAFONT 2.71828182 (TeX Live 2026) y FontTools 4.62.1. Si FontTools no está disponible, se puede instalar en un entorno local:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-research.txt
.venv/bin/python scripts/measure_cm.py
```

La medición usa un directorio temporal para los binarios y no modifica los `.mf`. `MFINPUTS` antepone la carpeta de originales del repositorio. METAFONT y `plain.mf` son dependencias externas del entorno; no se incorporan a la fuente nueva ni al repositorio.

## Decisiones que quedan abiertas

1. Método de extracción o reconstrucción que preserve formas y permita contornos compatibles, especialmente al cruzar condiciones de METAFONT.
2. Desvinculación de avances y geometría para `GRAD`, y límites de grado que conserven contraformas abiertas.
3. Relación entre peso y anchura: usar B como primera referencia a 10 pt y BX como contraste no determina todavía todos los maestros de `wght`.
4. Tratamiento del redondeo, constantes en píxeles, correcciones de modo y efectos que pueden cambiar al aumentar la resolución de extracción.
5. Escala de `opsz`, rangos, maestros, instancia por defecto y política de ligaduras. Los datos no fijan aún esos valores.
6. Aplicación de las condiciones de CM a futuros archivos derivados; se conserva la OFL del trabajo propio y los avisos originales.

El siguiente experimento debe usar el [repertorio reducido y plan de pruebas](prototype-tests.md), antes de ampliar caracteres o familias.

## Fuentes

- `sources/upstream/computer-modern/mf/README`: notas originales sobre unidades, tamaños ópticos y familias.
- Los 16 controladores inventariados, `roman.mf`, `romanl.mf`, `romanu.mf`, `romlig.mf` y `cmbase.mf`; el JSON conserva líneas y hashes de cada controlador.
- `plain.mf` del entorno TeX Live, definiciones `fix_units`, `define_blacker_pixels` y `proof`; `modes.mf`, comentarios de las correcciones de dispositivo.
- [OpenType: opsz](https://learn.microsoft.com/en-us/typography/opentype/spec/dvaraxistag_opsz), para unidades y significado del eje.
- [OpenType: wght](https://learn.microsoft.com/en-us/typography/opentype/spec/dvaraxistag_wght), para la escala de peso.
- [Google Fonts Axis Registry: GRAD](https://github.com/google/fonts/blob/main/axisregistry/Lib/axisregistry/data/grade.textproto), para el comportamiento esperado de grado. Es un eje personalizado del registro de Google Fonts; no se presenta aquí como eje registrado de OpenType.
