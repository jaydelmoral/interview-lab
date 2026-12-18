# Top-K Frequent Characters

A compression system needs the `k` most frequent characters of a text.

**Specifications:**

- Spaces are ignored, and case matters: `'a'` and `'A'` are different characters.
- Sort by frequency from highest to lowest and, on a tie, by character in ascending order (Java's order, so upper case comes before lower case).
- If there are fewer than `k` distinct characters, return all of them. An empty text, or one made only of spaces, gives an empty list.
- The text has from 0 to 1,000,000 characters, and `k` is between 1 and 100.

Implement `static List<Character> topKChars(String s, int k)` in class `Solution`.

**Example:**

```java
topKChars("banana bandana", 2)   // [a, n]   (a = 6, n = 4, b = 2, d = 1)
topKChars("abcabc", 2)           // [a, b]   (the three tie at 2: they are ordered by character)
topKChars("aAa", 2)              // [a, A]   (case matters: a = 2, A = 1)
topKChars("aab", 10)             // [a, b]   (there are fewer than k distinct characters)
```
