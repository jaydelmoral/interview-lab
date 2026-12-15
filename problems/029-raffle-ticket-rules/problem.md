# Raffle Ticket Rules

A community raffle sorts its tickets with small **rules**. A rule is a piece of behaviour that answers one yes/no question about a ticket number. The interface that describes it is already in the template:

```java
@FunctionalInterface
interface TicketRule {
    boolean accepts(int number);
}
```

**Specifications:**

- Each of the three methods **returns** a rule, and each rule must be written as a **lambda expression** (a method reference also counts).
- `oddRule()` accepts the odd numbers; `primeRule()` accepts the prime numbers; `palindromeRule()` accepts the numbers whose digits read the same forwards and backwards.
- A rule must work for **any** `int`: `0` and the negative even numbers are even, `-3` is odd; no number below `2` is prime; no negative number is a palindrome.
- A rule keeps no state: asking it the same question twice gives the same answer.
- Tickets go up to `Integer.MAX_VALUE`, and a rule must answer almost at once even then.

Implement `static TicketRule oddRule()`, `static TicketRule primeRule()` and `static TicketRule palindromeRule()` in class `Solution` (the `TicketRule` interface is already in the template).

**Example:**

```java
Solution.oddRule().accepts(7)            // true
Solution.oddRule().accepts(-4)           // false
Solution.primeRule().accepts(13)         // true
Solution.primeRule().accepts(91)         // false  (7 × 13)
Solution.palindromeRule().accepts(1221)  // true
Solution.palindromeRule().accepts(120)   // false
```
