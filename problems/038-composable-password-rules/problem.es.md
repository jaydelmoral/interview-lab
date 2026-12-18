# Reglas de contraseña combinables

Un sistema de registro valida contraseñas con reglas que se configuran como texto. Una regla es un `Predicate<String>` que responde sí o no sobre una contraseña.

**Especificaciones:**

- `toPredicate(String rule)` convierte una regla en un `Predicate<String>`. Las reglas son `MIN_LEN:n` (el largo es al menos `n`), `HAS_DIGIT` (al menos un dígito), `HAS_UPPER` (al menos una letra mayúscula) y `NO_SPACES` (no tiene espacios).
- `validPasswords(candidates, rules)` devuelve, en su orden original, las contraseñas que cumplen **todas** las reglas.
- Con una lista de reglas vacía, todas las contraseñas son válidas.
- Una regla desconocida lanza `IllegalArgumentException`.
- Hay de 0 a 100 000 candidatas y de 0 a 10 reglas. En `MIN_LEN:n`, `n` es un entero de 0 a 100.

Implementa `static Predicate<String> toPredicate(String rule)` y `static List<String> validPasswords(List<String> candidates, List<String> rules)` en la clase `Solution`.

**Ejemplo:**

```java
List<String> candidates = List.of("abc", "Secreto1", "secreto12", "Clave 99", "XYZ12345");
validPasswords(candidates, List.of("MIN_LEN:8", "HAS_DIGIT", "HAS_UPPER", "NO_SPACES"))   // ["Secreto1", "XYZ12345"]
validPasswords(candidates, List.of())                                                      // las cinco, en el mismo orden
validPasswords(candidates, List.of("HAS_DIGIT"))                                           // ["Secreto1", "secreto12", "Clave 99", "XYZ12345"]
```
