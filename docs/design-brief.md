# Intención de diseño

## Punto de partida

Computer Postmodern nace de la conversación «Diseño fuentes OpenType» y de la propuesta de explorar Computer Modern como familia OpenType variable.

Referencia de conversación: `chatgpt-conversation://6b0eb825-6438-83ed-a427-6dd1d9614972`.

La preferencia expresada es una textura de texto algo más oscura, próxima a la impresión que el usuario asocia con Computer Modern. New Computer Modern Book y, especialmente, MLModern son referencias visuales para esa dirección. No se presupone que sus fuentes puedan combinarse directamente o interpolarse entre sí.

## Hipótesis iniciales

- `opsz`: recuperar la variación de proporciones, contraste y espaciado de los diseños ópticos originales; no limitarse a escalar el mismo contorno.
- `wght`: explorar una familia de pesos coherente, con una instancia de lectura de mayor densidad.
- `GRAD`: investigar por separado si la densidad puede ajustarse sin alterar los avances.
- Romana e itálica: evaluar maestros y familias por separado antes de decidir cómo se distribuirán.

No se fijan aún rangos numéricos ni una instancia por defecto. Los nombres de ejes son propuestas, no prestaciones implementadas.

## Primer experimento propuesto

Empezar por la romana de texto y una selección reducida de letras, cifras y signos. Comparar cuerpos pequeños, de texto y de exhibición; revisar contraste, remates, curvas, contraformas, espaciado y color de párrafo. Comprobar la compatibilidad de contornos antes de intentar una fuente variable.

El paso de METAFONT a contornos y maestros OpenType requiere decidir un método y validar sus resultados. No se asume una conversión automática que conserve por sí sola el diseño paramétrico.

## Decisiones abiertas

- Método de extracción o reconstrucción de contornos y representación de fuentes editables.
- Maestros, rangos de ejes y relación entre peso y grado.
- Cobertura inicial de caracteres e idiomas.
- Alcance futuro de matemáticas OpenType, versalitas, monoespaciada y sans serif.
- Licencias, nombres definitivos de archivos y atribuciones.

La primera fase se centra en validar el diseño de texto. Las matemáticas y el resto de familias quedan como posibles ampliaciones.
