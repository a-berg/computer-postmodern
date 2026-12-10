# Repertorio y pruebas del prototipo

Preparación de la [issue #2](https://github.com/a-berg/computer-postmodern/issues/2), a partir del [inventario de CM](cm-inventory.md). Este documento define las entradas y criterios del experimento; las pruebas de la fuente variable y sus muestras visuales todavía no se han ejecutado. La issue sigue abierta: ya hay una hoja de los originales a igual cuerpo, y faltan las muestras al cuerpo de lectura y la comparación con nuestros futuros contornos.

## Repertorio inicial

El archivo [specimens/prototype.json](../specimens/prototype.json) define los caracteres y textos reproducibles. Incluye mayúsculas `HIOAVWTY`, minúsculas `abefgilmnoprstuvxy`, las diez cifras, espacio y los signos `.,:;!?()-`. La fuente necesitará además un glifo `.notdef`.

| Selección | Motivo |
| --- | --- |
| H, I, l, i, n, m | Astas, remates, puntos y ritmo de espaciado. |
| O, o, e, a | Curvas, overshoot, aperturas y casos donde el grosor puede alterar el avance. |
| b, g, p, y | Ascendentes, descendentes, ojos, enlaces y equilibrio vertical. |
| A, V, W, T, Y, v, x | Diagonales, vértices, cruces y pares de espaciado. |
| f, r, s, t, u | Terminales, barras, hombros y cambios locales de grosor. |
| 0–9 y puntuación | Figuras, puntos, comas, signos altos y paréntesis. |

Son entradas Unicode del futuro prototipo, no una copia del mapa de caracteres TeX. El espacio se construirá con el avance de espacio definido por el controlador; no se asumirá que el slot 32 de CM contiene el glifo Unicode esperado. Tampoco se inferirá el mapa completo de caracteres desde su posición en los originales.

Se posponen acentos, ligaduras como glifos, símbolos matemáticos y el resto del alfabeto. Las secuencias `ff`, `fi`, `fl`, `ffi` y `ffl` pueden aparecer como controles de colisión, con sustituciones de ligaduras desactivadas. `cmr5` no ofrece el mismo conjunto de ligaduras f que los otros diseños: las comparaciones de este hito deben controlar esa diferencia.

## Espécimen inicial a igual cuerpo

La hoja [optical-sizes-32pt.pdf](../specimens/reference/optical-sizes-32pt.pdf) muestra `cmr5`, `cmr6`, `cmr7`, `cmr8`, `cmr9`, `cmr10`, `cmr12` y `cmr17`, todos a **32 pt TeX**, usando «Hamburgerfontsiv». El repertorio reducido incorpora ahora la `b`: **46 caracteres**. Es una comparación de diseños ópticos a igual tamaño de salida; aún no compara CM con una fuente variable propia ni sustituye las pruebas al cuerpo de lectura.

La plantilla [optical-sizes.tex](../specimens/optical-sizes.tex) es plain TeX: usa `\nopagenumbers` y `\bye`, sin `\begin{document}` ni `\end{document}`. El script genera la configuración y las fuentes auxiliares necesarias. No se ejecuta la plantilla por separado.

```sh
python3 scripts/build_optical_specimen.py
python3 scripts/build_optical_specimen.py --text 'HHOOnnoo 0123456789' --size 24
```

La salida por defecto es `build/specimens/optical-sizes.pdf`, con un JSON de trazabilidad. `--output` permite elegir otra ruta. La hoja A4 admite cuerpos hasta 48 pt y rechaza textos que excedan su anchura; para secuencias largas, reducir cuerpo o longitud. El texto acepta letras latinas sin acentos, cifras, espacios y la puntuación básica indicada en `--help`; no acepta comandos TeX. Una secuencia alternativa puede estar cubierta por CM original aunque aún no forme parte del repertorio reducido.

Requiere Python 3, METAFONT (`mf`), `gftopk` y `pdftex` del entorno TeX. No requiere instalar paquetes Python adicionales. Se compilan los ocho originales con correcciones neutras (`blacker=0`, `fillin=0`, `o_correction=1`) a 1200 ppp de salida. Los resultados GF se convierten en PK, y pdfTeX los incrusta como Type 3 con nombres auxiliares propios; las etiquetas y títulos pueden usar las fuentes del sistema TeX. Se verifica la carga de los originales y de cada PK para impedir que el espécimen se sustituya silenciosamente por versiones Type 1 instaladas.

El [JSON de la hoja de referencia](../specimens/reference/optical-sizes-32pt.json) conserva texto, cuerpo, tamaños originales, hashes, resolución y versiones. Son bitmaps de referencia de alta resolución; no son los contornos de la futura fuente OpenType. Se mantienen los originales METAFONT intactos. Las ligaduras y el kerning de esta hoja son los propios de cada diseño CM, algo que debe controlarse al usar secuencias alternativas con ligaduras.

## Muestras a preparar

1. **Forma a igual escala:** mostrar cada glifo original y su equivalente del prototipo al mismo cuerpo de diseño normalizado, alineados por línea base. Superponer o yuxtaponer con escala y transformación documentadas. Permite revisar proporciones, remates y curvas sin confundirlas con el cambio de cuerpo.
2. **Lectura al cuerpo correspondiente:** filas y bloques a cuerpos ópticos originales. Empezar por `cmr5`, `cmr10` y `cmr17` a sus cuerpos declarados; añadir 6, 7, 8, 9 y 12 como controles intermedios. Documentar la conversión entre punto TeX y punto de la aplicación.
3. **Peso a 10 pt:** comparar regular y B, con BX como referencia auxiliar de anchura. No comprimir BX para convertirla en B.
4. **Grado a composición fija:** repetir exactamente los mismos textos a varias posiciones de grado, con `opsz` y `wght` fijos y cajas del mismo ancho. Deben conservarse posiciones y saltos de línea mientras cambia la densidad.

Las comparaciones de forma usarán una representación de referencia sin corrección de dispositivo y declararán la resolución utilizada. Las pruebas de lectura se revisarán en pantalla y en una muestra imprimible cuando exista un contorno adecuado. Se registrará el motor, resolución o escala, unidades, tamaño, ejes y opciones de composición.

## Matriz de ejes

Los rangos reales quedan pendientes del experimento. Cuando existan maestros, muestrear para cada eje mínimo, máximo, valor por defecto y puntos interiores a mitad de camino entre el valor por defecto y cada extremo existente. No son valores de usuario asignados por adelantado. Si el valor por defecto coincide con un extremo, no se inventará una mitad en un tramo vacío.

- Ejes aislados: variar uno manteniendo los otros en su valor por defecto.
- Interacciones: recorrer el producto cartesiano de esas posiciones en los tres ejes para métricas y validez de contornos.
- Revisión visual: incluir todas las esquinas del espacio, centro y filas de transición; ampliar alrededor de cualquier defecto detectado.
- Referencias ópticas originales: incluir sus posiciones explícitas aunque no coincidan con los puntos anteriores, una vez acordado el mapeo de `opsz`.

La referencia regular deberá respetar el valor `wght=400` de la especificación. Se propone `GRAD=0` como origen neutro según el registro de Google Fonts; los extremos y la relación numérica con los parámetros de CM siguen abiertos.

## Criterios de aceptación

| Área | Comprobación y criterio |
| --- | --- |
| Cobertura | Todos los caracteres declarados se resuelven sin `.notdef`; las ligaduras están desactivadas para las comparaciones iniciales. |
| Compilación | Se puede reconstruir el resultado desde un checkout limpio con los comandos y versiones documentados. |
| Estructura | Maestros compatibles, contornos cerrados y ausencia de errores de compilación o validación. Revisar cambios de orientación, curvas degeneradas e intersecciones indeseadas; no rechazar automáticamente solapes intencionales del método elegido. |
| Fidelidad de métricas | Comparar instancias ancla con el original correspondiente, normalizando ambos por su cuerpo de diseño. Objetivo inicial: diferencia de avance no superior a 1 unidad por 1000; justificar y documentar cualquier ajuste deliberado. Esta tolerancia se revisará solo si la cuantización de la referencia exige un método más preciso. |
| Fidelidad de forma | Mantener proporciones, contraste y carácter de los originales en las anclas. No exigir igualdad de píxeles entre rasterizadores distintos. Cualquier desviación de reconstrucción debe mostrarse y evaluarse antes de ampliar el repertorio. |
| opsz | La variación óptica debe concordar con los originales a sus cuerpos y ser continua en posiciones intermedias, sin saltos visibles ni cierres de contraformas. |
| wght | Progresión visual coherente de peso, con contraformas y remates funcionales. Ajustar avances y espaciado al diseño de cada peso y contrastarlos con las referencias originales; no imponer avances constantes entre pesos. |
| GRAD: avance | Para cada pareja fija `(opsz, wght)`, conservar exactamente los avances de todos los glifos al instanciar con el mismo redondeo. Si se comparan datos sin redondear, tolerar solo error numérico de hasta `1e-6 em`; no usar la tolerancia de fidelidad a CM para permitir cambios de grado. |
| GRAD: composición | Con el mismo motor y opciones, comprobar la misma secuencia de glifos, avances y offsets con kerning activado y ligaduras desactivadas. La suma de los avances de la secuencia completa, incluidos los ajustes de kerning, debe ser idéntica entre grados para una pareja fija `(opsz, wght)` y el mismo cuerpo. Los saltos de línea y páginas de muestras idénticas deben coincidir. Revisar también ausencia de colisiones y márgenes visualmente aceptables. |
| Combinaciones | Revisar las pruebas anteriores en todo el muestreo definido, no solo en los maestros. Los defectos limitan el rango o requieren corregir el diseño antes de darlo por válido. |

El cierre del hito de integración exige revisión visual con el usuario. La preparación de estos criterios no equivale a aceptar una fuente que todavía no existe.

## Estado de esta preparación

- Repertorio de 46 caracteres y textos definidos en un archivo de datos.
- Primera hoja de comparación óptica a cuerpo fijo generada desde los ocho originales y revisada visualmente.
- Referencias, matriz y criterios de aceptación definidos.
- Métricas de los originales medidas en el inventario.
- [Prueba de contornos realizada](contour-experiment.md): comparación de cinco glifos en cuatro diseños y reconstrucción compatible de la o.
- Pendientes: extender los contornos compatibles al repertorio, muestras al cuerpo de lectura, rangos y ejecución de las pruebas sobre una fuente variable.

## Referencias de los ejes

- [OpenType: opsz](https://learn.microsoft.com/en-us/typography/opentype/spec/dvaraxistag_opsz).
- [OpenType: wght](https://learn.microsoft.com/en-us/typography/opentype/spec/dvaraxistag_wght).
- [Google Fonts Axis Registry: GRAD](https://github.com/google/fonts/blob/main/axisregistry/Lib/axisregistry/data/grade.textproto).
