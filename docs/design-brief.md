# Intención de diseño

## Punto de partida

Computer Postmodern nace de la conversación «Diseño fuentes OpenType» y de la propuesta de explorar Computer Modern como familia OpenType variable.

Referencia de conversación: `chatgpt-conversation://6b0eb825-6438-83ed-a427-6dd1d9614972`.

La prioridad acordada es desarrollar correctamente los ejes `opsz`, `GRAD` y `wght` siguiendo Computer Modern original. La preferencia por una textura de texto algo más oscura se investigará desde sus parámetros y diseños originales.

Latin Modern, New Computer Modern y MLModern son referencias visuales opcionales y secundarias. Incorporar sus archivos, código o contornos queda fuera del alcance actual. Si en el futuro se necesita reutilizar ese material, se revisarán entonces las licencias y obligaciones de los archivos concretos.

## Ejes prioritarios y criterios de validación

- `opsz`: recuperar la variación de proporciones, contraste y espaciado de los diseños ópticos originales. Comparar las instancias de referencia con los cuerpos correspondientes de CM y comprobar las transiciones intermedias.
- `wght`: desarrollar una variación de peso coherente con CM. Ajustar los avances y el espaciado junto con el grosor y las contraformas de cada peso, siguiendo CM; la familia de pesos no tendrá una restricción de avances constantes.
- `GRAD`: ajustar la densidad manteniendo las métricas de avance para cada posición fija de los demás ejes. Comprobar que los ajustes de espaciado no introduzcan cambios de composición en los textos de prueba.
- Romana e itálica: evaluar maestros y familias por separado antes de decidir cómo se distribuirán.

Los tres ejes son objetivos acordados, todavía sin implementar. No se fijan aún rangos numéricos ni una instancia por defecto. Se validarán tanto por separado como combinados, prestando atención a los extremos y a la compatibilidad de interpolación.

## Invariante de composición de GRAD

Para una misma secuencia de caracteres, con `opsz`, `wght`, cuerpo y opciones de composición fijos, **la longitud de composición debe ser idéntica en cualquier posición de `GRAD`**. El grado cambia la densidad visual dentro de esa composición. La longitud incluye el efecto del kerning y del resto de ajustes de avance.

En notación compacta: `L(texto, opsz, wght, GRAD_1) = L(texto, opsz, wght, GRAD_2)`.

La tolerancia numérica de las pruebas solo cubre errores de cálculo; no permite una variación de longitud como decisión de diseño. Se comprobará también la conservación de saltos de línea en cajas iguales. La invariancia se exige entre grados del mismo peso; cada peso tendrá los avances que correspondan a su diseño.

## Primer experimento propuesto

Empezar por la romana de texto y una selección reducida de letras, cifras y signos. Comparar cuerpos pequeños, de texto y de exhibición; revisar contraste, remates, curvas, contraformas, espaciado y color de párrafo. Comprobar la compatibilidad de contornos antes de intentar una fuente variable.

El paso de METAFONT a contornos y maestros OpenType requiere decidir un método y validar sus resultados. No se asume una conversión automática que conserve por sí sola el diseño paramétrico.

## Decisiones abiertas

- Método de extracción o reconstrucción de contornos y representación de fuentes editables.
- Maestros, rangos de ejes y relación entre peso y grado.
- Cobertura inicial de caracteres e idiomas.
- Alcance futuro de matemáticas OpenType, versalitas, monoespaciada y sans serif.
- Compatibilidad de las condiciones de materiales de terceros con la distribución de futuros derivados, nombres definitivos de archivos y atribuciones. La OFL 1.1 ya está adoptada para las aportaciones originales del proyecto.

La primera fase se centra en validar el diseño de texto. Las matemáticas y el resto de familias quedan como posibles ampliaciones.
