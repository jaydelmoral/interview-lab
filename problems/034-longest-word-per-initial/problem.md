# Longest Word per Initial

An autocomplete dictionary needs, for each starting letter, the longest word that begins with it.

**Specifications:**

- The initial ignores case (`"Sandía"` and `"sol"` share the `s`), but the word is returned exactly as it came. The keys of the map are the initial in lower case.
- If two words of the same initial have the same length, the one that appears first wins.
- Empty strings are ignored.
- The result is a map ordered by initial (a `TreeMap`).
- The array has from 0 to 100,000 words.

Implement `static Map<Character, String> longestByInitial(String[] words)` in class `Solution`.

**Example:**

```java
longestByInitial(new String[]{"sol", "Sandía", "río", "rayo", "Ratón", "mar"})   // {m=mar, r=Ratón, s=Sandía}
longestByInitial(new String[]{"ab", "cd", "ae"})                                  // {a=ab, c=cd}  ("ab" and "ae" tie at 2: the first wins)
longestByInitial(new String[]{"", "x"})                                           // {x=x}  (the empty string is ignored)
```
