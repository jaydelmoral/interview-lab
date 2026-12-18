# Palabra más larga por inicial

Un diccionario de autocompletado necesita, para cada letra inicial, la palabra más larga que empieza con ella.

**Especificaciones:**

- La inicial no distingue mayúsculas de minúsculas (`"Sandía"` y `"sol"` comparten la `s`), pero la palabra se devuelve tal como venía. Las claves del mapa son la inicial en minúscula.
- Si dos palabras de la misma inicial tienen el mismo largo, gana la que aparece primero.
- Las cadenas vacías se ignoran.
- El resultado es un mapa ordenado por inicial (un `TreeMap`).
- El arreglo tiene de 0 a 100 000 palabras.

Implementa `static Map<Character, String> longestByInitial(String[] words)` en la clase `Solution`.

**Ejemplo:**

```java
longestByInitial(new String[]{"sol", "Sandía", "río", "rayo", "Ratón", "mar"})   // {m=mar, r=Ratón, s=Sandía}
longestByInitial(new String[]{"ab", "cd", "ae"})                                  // {a=ab, c=cd}  ("ab" y "ae" empatan en 2: gana la primera)
longestByInitial(new String[]{"", "x"})                                           // {x=x}  (la cadena vacía se ignora)
```
