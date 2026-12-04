# Computer Postmodern

Proyecto de diseño de una familia tipográfica OpenType variable inspirada en Computer Modern, bajo supervisión del autor del proyecto.

## Objetivos

- Conservar el carácter tipográfico de Computer Modern y explorar sus parámetros originales de METAFONT.
- Desarrollar un eje de tamaño óptico (`opsz`) que permita variar el diseño según el cuerpo de composición.
- Desarrollar un eje de peso (`wght`) coherente con los diseños y parámetros de Computer Modern.
- Desarrollar un eje de grado (`GRAD`) para ajustar la oscuridad del texto manteniendo las métricas de avance.

La prioridad del proyecto son estos tres ejes y su fidelidad a Computer Modern original. Latin Modern, New Computer Modern y MLModern quedan como referencias visuales opcionales. Su uso como material de partida no forma parte del alcance actual; cualquier incorporación futura de archivos, código o contornos requerirá revisar sus licencias en ese momento.

Estos son objetivos de investigación. Todavía no hay fuentes OpenType generadas, maestros compatibles ni proceso de compilación implementado. Los tres ejes son objetivos acordados; sus rangos, maestros y cobertura se decidirán con pruebas visuales y técnicas.

## Contenido

- `sources/upstream/computer-modern/mf.zip`: copia íntegra del archivo aportado por el usuario.
- `sources/upstream/computer-modern/mf/`: originales METAFONT extraídos, sin modificar.
- `sources/upstream/computer-modern/SHA256SUMS`: sumas de comprobación del archivo y los originales.
- `sources/upstream/computer-modern/PROVENANCE.md`: procedencia y notas sobre el material recibido.
- `docs/design-brief.md`: intención de diseño y primeros pasos.

Para comprobar la integridad del material original:

```sh
cd sources/upstream/computer-modern
sha256sum -c SHA256SUMS
```

## Estado y próximos pasos

1. Inventariar parámetros y variantes de Computer Modern, empezando por la romana de texto.
2. Definir muestras y criterios de validación de `opsz`, `GRAD` y `wght` frente a los diseños originales de CM.
3. Elegir el método para obtener contornos y maestros interpolables.
4. Crear un prototipo reducido y evaluar tamaño óptico, peso, espaciado y densidad.
5. Definir la cadena de compilación y validación antes de ampliar la cobertura.

## Licencias

Las aportaciones originales de Computer Postmodern, incluidos los diseños, archivos editables, fuentes generadas y documentación propia, se distribuyen bajo la **SIL Open Font License 1.1** (`OFL-1.1`). El texto completo está en [OFL.txt](OFL.txt).

**Computer Postmodern** es un *Reserved Font Name*: las versiones modificadas distribuidas por terceros deben usar otro nombre salvo permiso expreso del titular correspondiente.

El material de terceros en `sources/upstream/`, incluido `mf.zip` y los originales METAFONT de Computer Modern, queda excluido de esta concesión OFL y conserva sus condiciones y avisos originales. Las cabeceras METAFONT requieren cambiar el nombre del archivo si se modifica su contenido; esta copia se mantiene intacta. Véase [la procedencia de los originales](sources/upstream/computer-modern/PROVENANCE.md).

La OFL del proyecto no sustituye las condiciones de materiales ajenos. Antes de distribuir archivos derivados de CM o incorporar material de otras familias, se comprobará que la distribución respete las condiciones aplicables y se conservarán las atribuciones correspondientes.
