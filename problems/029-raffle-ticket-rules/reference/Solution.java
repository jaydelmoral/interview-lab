@FunctionalInterface
interface TicketRule {
    boolean accepts(int number);
}

class Solution {

    static TicketRule oddRule() {
        return number -> number % 2 != 0;
    }

    static TicketRule primeRule() {
        return number -> {
            if (number < 2) return false;
            for (long divisor = 2; divisor * divisor <= number; divisor++) {
                if (number % divisor == 0) return false;
            }
            return true;
        };
    }

    static TicketRule palindromeRule() {
        return number -> {
            if (number < 0) return false;
            String digits = Integer.toString(number);
            return new StringBuilder(digits).reverse().toString().equals(digits);
        };
    }
}
