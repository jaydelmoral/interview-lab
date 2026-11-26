# Palabras más frecuentes en tickets

Un equipo de soporte quiere saber qué palabras aparecen más en sus tickets, para detectar los temas que crecen.

**Especificaciones:**

- Una **palabra** es una secuencia máxima de letras inglesas (`a-z`, `A-Z`); cualquier otra cosa (dígitos, puntuación, símbolos, espacios) separa palabras. No importan las mayúsculas: devuelve las palabras en minúsculas.
- Devuelve las `k` palabras más frecuentes, de mayor a menor frecuencia. Las palabras con la misma frecuencia salen en **orden alfabético**.
- Si hay menos de `k` palabras distintas, devuélvelas todas. Para `k <= 0` o un texto sin palabras, devuelve una lista vacía.
- Los textos pueden tener cientos de miles de palabras.

Implementa `static List<String> topWords(String text, int k)` en la clase `Solution`.

**Ejemplo:**

```java
topWords("login error login timeout login error refund", 2)  // ["login", "error"]
```
