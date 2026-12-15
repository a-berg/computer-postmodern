# Computer Postmodern

[Compilar y revisar la romana variable 0.110](docs/prototype.md) · [Muestras de los tres ejes](experiments/grade175/README.md)

Proyecto de diseño de una familia tipográfica OpenType variable inspirada en Computer Modern, bajo supervisión del autor del proyecto.

## Objetivos

- Conservar el carácter tipográfico de Computer Modern y explorar sus parámetros originales de METAFONT.
- Desarrollar un eje de tamaño óptico (`opsz`) que permita variar el diseño según el cuerpo de composición.
- Desarrollar un eje de peso (`wght`) coherente con los diseños y parámetros de Computer Modern, ajustando los avances al diseño de cada peso.
- Desarrollar un eje de grado (`GRAD`) para ajustar la densidad visual del texto conservando exactamente la longitud de composición de una misma secuencia a `opsz`, `wght` y cuerpo fijos, incluido el efecto del kerning.

La prioridad del proyecto son estos tres ejes y su fidelidad a Computer Modern original. Latin Modern, New Computer Modern y MLModern quedan como referencias visuales opcionales. Su uso como material de partida no forma parte del alcance actual; cualquier incorporación futura de archivos, código o contornos requerirá revisar sus licencias en ese momento.

El [prototipo óptico](experiments/opsz/README.md) compila una romana OpenType variable de 46 caracteres con ocho maestros, espaciado y kerning originales de CM. El [ensayo de peso y grado](experiments/weight/README.md) combina los tres ejes y comprueba la composición a grado variable.

## Contenido

- `sources/upstream/computer-modern/mf.zip`: copia íntegra del archivo aportado por el usuario.
- `sources/upstream/computer-modern/mf/`: originales METAFONT extraídos, sin modificar.
- `sources/upstream/computer-modern/SHA256SUMS`: sumas de comprobación del archivo y los originales.
- `sources/upstream/computer-modern/PROVENANCE.md`: procedencia y notas sobre el material recibido.
- `docs/design-brief.md`: intención de diseño y primeros pasos.
- `docs/cm-inventory.md`: inventario de parámetros originales, referencias seleccionadas y mediciones reproducibles.
- `docs/prototype-tests.md`: repertorio reducido y criterios de prueba del prototipo.
- `docs/contour-experiment.md`: comparación de métodos de contorno y prueba de una o compatible en UFO 3.
- `scripts/inventory_cm.py` y `scripts/measure_cm.py`: extracción de parámetros y comprobación con METAFONT.
- `scripts/build_optical_specimen.py`: generación de especímenes ópticos con texto y cuerpo configurables.

Para comprobar la integridad del material original:

```sh
cd sources/upstream/computer-modern
sha256sum -c SHA256SUMS
```

## Estado y próximos pasos

El [roadmap](ROADMAP.md) organiza el primer [hito: Prototipo variable de romana](https://github.com/a-berg/computer-postmodern/milestone/1) en seis issues, con resultados verificables y dependencias. El [inventario inicial de CM](docs/cm-inventory.md) ya está documentado: 16 diseños, sus parámetros y métricas de referencia comprobadas con METAFONT. Está preparado un [repertorio de 46 caracteres y un plan de pruebas](docs/prototype-tests.md), junto con la [primera hoja óptica de CM a 32 pt](specimens/reference/optical-sizes-32pt.pdf). La [prueba de contornos](docs/contour-experiment.md) ya compara dos métodos y reconstruye una `o` compatible en cuatro diseños. La [prueba del eje óptico](experiments/opsz/README.md) amplía la reconstrucción al repertorio completo del prototipo y recoge las muestras a tamaño de lectura.

## Licencias

Las aportaciones originales de Computer Postmodern, incluidos los diseños, archivos editables, fuentes generadas y documentación propia, se distribuyen bajo la **SIL Open Font License 1.1** (`OFL-1.1`). El texto completo está en [OFL.txt](OFL.txt).

**Computer Postmodern** es un *Reserved Font Name*: las versiones modificadas distribuidas por terceros deben usar otro nombre salvo permiso expreso del titular correspondiente.

El material de terceros en `sources/upstream/`, incluido `mf.zip` y los originales METAFONT de Computer Modern, queda excluido de esta concesión OFL y conserva sus condiciones y avisos originales. Las cabeceras METAFONT requieren cambiar el nombre del archivo si se modifica su contenido; esta copia se mantiene intacta. Véase [la procedencia de los originales](sources/upstream/computer-modern/PROVENANCE.md).

La OFL del proyecto no sustituye las condiciones de materiales ajenos. Antes de distribuir archivos derivados de CM o incorporar material de otras familias, se comprobará que la distribución respete las condiciones aplicables y se conservarán las atribuciones correspondientes.
