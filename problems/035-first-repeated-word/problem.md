# First Repeated Word

A ticket analyzer looks for the first word that repeats in a text: the word whose **second appearance** comes before the second appearance of any other word.

**Specifications:**

- Case does not matter, and the word is returned in lower case.
- Words are separated by one or more spaces (there may be spaces at the start and at the end too).
- If no word repeats, or the text is `null`, empty or only spaces, return `""` (an empty string).
- The text has up to 1,000,000 characters, only letters and spaces.

Implement `static String firstRepeatedWord(String text)` in class `Solution`.

**Example:**

```java
firstRepeatedWord("el perro y el gato y el raton")   // "el"    (its second appearance is word number 4; the second "y" is number 6)
firstRepeatedWord("a b b a")                         // "b"     (the second "b" comes before the second "a")
firstRepeatedWord("Hola mundo hola")                 // "hola"  (case is ignored)
firstRepeatedWord("uno dos tres")                    // ""      (nothing repeats)
```
