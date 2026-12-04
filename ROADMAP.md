# Roadmap de Computer Postmodern

## Primer hito: prototipo variable de romana

[Hito en GitHub: Prototipo variable de romana](https://github.com/a-berg/computer-postmodern/milestone/1).

El resultado esperado es una fuente variable de prueba con un repertorio reducido de romana que demuestre el funcionamiento coherente de `opsz`, `GRAD` y `wght`, por separado y combinados, siguiendo Computer Modern original. No se fija una fecha de entrega.

## Unidades de trabajo

| Issue | Resultado | Dependencias |
| --- | --- | --- |
| [#1 — Inventariar parámetros y diseños originales de CM](https://github.com/a-berg/computer-postmodern/issues/1) | Relación entre archivos, parámetros, cuerpos ópticos, peso y grado. | Punto de partida. |
| [#2 — Definir repertorio y pruebas](https://github.com/a-berg/computer-postmodern/issues/2) | Glifos, textos, muestras y criterios de aceptación. | Se apoya en #1; puede comenzar mientras avanza el inventario. |
| [#3 — Validar METAFONT a contornos interpolables](https://github.com/a-berg/computer-postmodern/issues/3) | Método elegido y prueba reducida reproducible. | #1 y selección inicial de #2. |
| [#4 — Construir opsz](https://github.com/a-berg/computer-postmodern/issues/4) | Variación óptica contrastada con los cuerpos originales. | #3 y criterios de #2. |
| [#5 — Construir wght y GRAD](https://github.com/a-berg/computer-postmodern/issues/5) | Peso y grado diferenciados; grado con avances constantes. | #3 y criterios de #2; coordinación con #4. |
| [#6 — Integrar y validar](https://github.com/a-berg/computer-postmodern/issues/6) | Prototipo de tres ejes, compilación reproducible y revisión visual. | Resultados de #1–#5. |

## Criterios del hito

- `opsz` recupera los cambios de diseño de CM según el cuerpo, con transiciones coherentes.
- `wght` ofrece una progresión de peso que conserva el carácter de CM, con avances y espaciado ajustados a cada peso.
- `GRAD` ajusta la densidad conservando exactamente la longitud de composición de una misma secuencia a `opsz`, `wght` y cuerpo fijos, incluidos el kerning y los demás ajustes de avance; conserva también los saltos de línea en cajas iguales.
- Los tres ejes se prueban en posiciones intermedias, extremos y combinaciones.
- Las fuentes editables, instrucciones de compilación y muestras permiten reproducir y revisar el resultado.
- Las atribuciones y condiciones de los materiales utilizados quedan documentadas antes de distribuir el prototipo.

Los rangos, maestros, herramientas y tolerancias se decidirán a partir de las primeras pruebas. No se da por hecho que la conversión automática de METAFONT resuelva la compatibilidad de los contornos.

## Forma de trabajo

Las issues son la fuente de verdad del estado de cada unidad. Cada una recoge objetivo, resultado esperado y criterios de cierre. Este documento mantiene el alcance y las dependencias; no duplica porcentajes de avance ni listas de tareas.

Se empezará por #1 y la definición inicial de #2. La issue #5 podrá dividirse en peso y grado si el método lo aconseja. Las decisiones técnicas relevantes se documentarán en el repositorio y se enlazarán desde su issue. El cierre del hito requiere revisar las muestras con el usuario.

## Alcance posterior

La ampliación de caracteres e idiomas, itálicas, matemáticas OpenType, sans serif y monoespaciada se planificará tras validar el prototipo. No se abren issues para esas fases todavía.

La base de trabajo es CM original. LM, NCM y MLModern quedan como referencias visuales opcionales; incorporar archivos, código o contornos suyos requiere revisar en ese momento sus licencias concretas.
