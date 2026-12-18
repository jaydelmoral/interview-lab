# Composable Password Rules

A sign-up system validates passwords with rules that are configured as text. A rule is a `Predicate<String>` that answers yes or no about one password.

**Specifications:**

- `toPredicate(String rule)` turns one rule into a `Predicate<String>`. The rules are `MIN_LEN:n` (the length is at least `n`), `HAS_DIGIT` (at least one digit), `HAS_UPPER` (at least one upper-case letter) and `NO_SPACES` (no spaces).
- `validPasswords(candidates, rules)` returns, in their original order, the passwords that satisfy **all** the rules.
- With an empty list of rules, every password is valid.
- An unknown rule throws `IllegalArgumentException`.
- There are from 0 to 100,000 candidates and from 0 to 10 rules. In `MIN_LEN:n`, `n` is an integer from 0 to 100.

Implement `static Predicate<String> toPredicate(String rule)` and `static List<String> validPasswords(List<String> candidates, List<String> rules)` in class `Solution`.

**Example:**

```java
List<String> candidates = List.of("abc", "Secreto1", "secreto12", "Clave 99", "XYZ12345");
validPasswords(candidates, List.of("MIN_LEN:8", "HAS_DIGIT", "HAS_UPPER", "NO_SPACES"))   // ["Secreto1", "XYZ12345"]
validPasswords(candidates, List.of())                                                      // all five, in the same order
validPasswords(candidates, List.of("HAS_DIGIT"))                                           // ["Secreto1", "secreto12", "Clave 99", "XYZ12345"]
```
