# Most Frequent Words in Tickets

A support team wants to know which words show up most in its tickets, to spot the topics that are growing.

**Specifications:**

- A **word** is a maximal run of English letters (`a-z`, `A-Z`); anything else (digits, punctuation, symbols, spaces) separates words. Case does not matter: return the words in lower case.
- Return the `k` most frequent words, most frequent first. Words with the same count come out in **alphabetical order**.
- If there are fewer than `k` distinct words, return all of them. For `k <= 0` or text without words, return an empty list.
- Texts can have hundreds of thousands of words.

Implement `static List<String> topWords(String text, int k)` in class `Solution`.

**Example:**

```java
topWords("login error login timeout login error refund", 2)  // ["login", "error"]
```
