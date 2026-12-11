# Command History Expansion

A terminal keeps the history of a session's commands. Each element is a real command (`"cp"`, `"ls"` or `"mv"`) or a repetition shaped like `"!n"`, which runs again the command at position `n` of the history (counting from 1). Position `n` may itself be a repetition, so the chain has to be followed until the real command. Return how many times each command was run, in the order `[cp, ls, mv]`.

Implement `int[] countCommands(String[] history)` in class `Solution`. Target complexity: O(n).

```java
countCommands(new String[]{"ls", "mv", "cp", "!1", "!4", "mv", "!5"})  // [1, 4, 2]
countCommands(new String[]{"cp", "!1", "!2"})                          // [3, 0, 0]
```
