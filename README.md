# Computer Postmodern

Proyecto de diseño de una familia tipográfica OpenType variable inspirada en Computer Modern, bajo supervisión del autor del proyecto.

## Objetivos

- Conservar el carácter tipográfico de Computer Modern y explorar sus parámetros originales de METAFONT.
- Desarrollar un eje de tamaño óptico (`opsz`) que permita variar el diseño según el cuerpo de composición.
- Explorar un eje de peso (`wght`) y una densidad de impresión más generosa, tomando como referencias visuales Latin Modern, New Computer Modern Book y MLModern.
- Evaluar un eje de grado (`GRAD`) para ajustar la oscuridad del texto manteniendo las métricas, si el diseño permite hacerlo.

Estos son objetivos de investigación. Todavía no hay fuentes OpenType generadas, maestros compatibles ni proceso de compilación implementado. Los ejes, sus rangos y la cobertura se decidirán con pruebas visuales.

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
2. Comparar muestras con Latin Modern, New Computer Modern Book y MLModern.
3. Elegir el método para obtener contornos y maestros interpolables.
4. Crear un prototipo reducido y evaluar tamaño óptico, peso, espaciado y densidad.
5. Definir la cadena de compilación y validación antes de ampliar la cobertura.

## Licencias

Se conservan los avisos incluidos en los archivos originales. Las cabeceras METAFONT consultadas requieren cambiar el nombre del archivo si se modifica su contenido; por eso esta copia se mantiene intacta. La revisión de las condiciones de distribución de cada material y la elección de licencia para las aportaciones nuevas quedan pendientes. Este repositorio no aplica una licencia nueva a los originales.
