@FunctionalInterface
interface TicketRule {
    boolean accepts(int number);
}

class Solution {

    static TicketRule oddRule() {
        // TODO: a lambda that accepts the odd numbers
        return null;
    }

    static TicketRule primeRule() {
        // TODO: a lambda that accepts the prime numbers
        return null;
    }

    static TicketRule palindromeRule() {
        // TODO: a lambda that accepts the numbers that read the same backwards
        return null;
    }
}
