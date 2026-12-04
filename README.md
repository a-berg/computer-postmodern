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

Se conservan los avisos incluidos en los archivos originales. Las cabeceras METAFONT consultadas requieren cambiar el nombre del archivo si se modifica su contenido; por eso esta copia se mantiene intacta. La revisión de las condiciones de distribución de cada material y la elección de licencia para las aportaciones nuevas quedan pendientes. Este repositorio no aplica una licencia nueva a los originales.
