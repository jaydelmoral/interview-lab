# Los K caracteres más frecuentes

Un sistema de compresión necesita los `k` caracteres más frecuentes de un texto.

**Especificaciones:**

- Los espacios se ignoran, y las mayúsculas importan: `'a'` y `'A'` son caracteres distintos.
- Ordena por frecuencia de mayor a menor y, en un empate, por carácter ascendente (el orden de Java, así que las mayúsculas van antes que las minúsculas).
- Si hay menos de `k` caracteres distintos, devuelve todos. Un texto vacío, o hecho solo de espacios, da una lista vacía.
- El texto tiene de 0 a 1 000 000 de caracteres, y `k` está entre 1 y 100.

Implementa `static List<Character> topKChars(String s, int k)` en la clase `Solution`.

**Ejemplo:**

```java
topKChars("banana bandana", 2)   // [a, n]   (a = 6, n = 4, b = 2, d = 1)
topKChars("abcabc", 2)           // [a, b]   (los tres empatan en 2: se ordenan por carácter)
topKChars("aAa", 2)              // [a, A]   (las mayúsculas importan: a = 2, A = 1)
topKChars("aab", 10)             // [a, b]   (hay menos de k caracteres distintos)
```
