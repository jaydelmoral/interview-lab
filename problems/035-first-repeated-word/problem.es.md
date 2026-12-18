# Primera palabra repetida

Un analizador de tickets busca la primera palabra que se repite en un texto: la palabra cuya **segunda aparición** llega antes que la segunda aparición de cualquier otra.

**Especificaciones:**

- No importan las mayúsculas, y la palabra se devuelve en minúsculas.
- Las palabras se separan por uno o más espacios (también puede haber espacios al principio y al final).
- Si ninguna palabra se repite, o el texto es `null`, está vacío o solo tiene espacios, devuelve `""` (una cadena vacía).
- El texto tiene hasta 1 000 000 de caracteres, solo letras y espacios.

Implementa `static String firstRepeatedWord(String text)` en la clase `Solution`.

**Ejemplo:**

```java
firstRepeatedWord("el perro y el gato y el raton")   // "el"    (su segunda aparición es la palabra número 4; la segunda "y" es la 6)
firstRepeatedWord("a b b a")                         // "b"     (la segunda "b" llega antes que la segunda "a")
firstRepeatedWord("Hola mundo hola")                 // "hola"  (no importan las mayúsculas)
firstRepeatedWord("uno dos tres")                    // ""      (nada se repite)
```
