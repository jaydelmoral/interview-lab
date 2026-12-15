public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    /** The rule that a method returns. A null means there is no lambda yet (the template returns null), and the message says so. */
    static TicketRule rule(String method, TicketRule r) {
        Check.ok(r != null, method + "() " + Check.t("devolvió null: ¿falta devolver la lambda?", "returned null: is the lambda missing?"));
        return r;
    }

    static void ask(String method, TicketRule r, int number, boolean expected) {
        Check.eq(expected, r.accepts(number), method + "().accepts(" + number + ")");
    }

    static void askAll(String method, TicketRule r, boolean expected, int... numbers) {
        for (int n : numbers) ask(method, r, n, expected);
    }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                TicketRule odd = rule("oddRule", Solution.oddRule());
                TicketRule prime = rule("primeRule", Solution.primeRule());
                TicketRule pal = rule("palindromeRule", Solution.palindromeRule());
                askAll("oddRule", odd, true, 7, 9, 99);
                askAll("oddRule", odd, false, 10, 12, -4);
                askAll("primeRule", prime, true, 2, 13, 97);
                askAll("primeRule", prime, false, 91, 100);
                askAll("palindromeRule", pal, true, 7, 1221, 12321);
                askAll("palindromeRule", pal, false, 120, 1231);
                askAll("oddRule", odd, true, 7);                                  // a rule keeps no state: the same question, the same answer
                askAll("primeRule", prime, true, 13);
                askAll("palindromeRule", pal, true, 1221);
                return;
            }
            case "odd_edges": {
                TicketRule odd = rule("oddRule", Solution.oddRule());
                askAll("oddRule", odd, true, -3, -1, 1, 3, Integer.MAX_VALUE, Integer.MIN_VALUE + 1);
                askAll("oddRule", odd, false, -4, -2, 0, 2, Integer.MAX_VALUE - 1, Integer.MIN_VALUE);
                return;
            }
            case "prime_edges": {
                TicketRule prime = rule("primeRule", Solution.primeRule());
                askAll("primeRule", prime, false, Integer.MIN_VALUE, -7, -2, -1, 0, 1);                 // nothing below 2 is prime
                askAll("primeRule", prime, true, 2, 3, 5, 7, 11, 13, 7919);
                askAll("primeRule", prime, false, 4, 6, 8, 9, 15, 25, 49, 91, 121, 169, 221, 7921);    // evens, squares of primes, products of two primes
                return;
            }
            case "palindrome_edges": {
                TicketRule pal = rule("palindromeRule", Solution.palindromeRule());
                askAll("palindromeRule", pal, true, 0, 1, 5, 9, 11, 101, 1001, 12321, 123321, 1234321);
                askAll("palindromeRule", pal, false, 10, 100, 1000, 120, 1231, 123456, 1200012);
                askAll("palindromeRule", pal, false, -1, -11, -101, -121, -12321, Integer.MIN_VALUE);   // a negative number is never a palindrome
                return;
            }
            case "bulk": {
                TicketRule odd = rule("oddRule", Solution.oddRule());
                TicketRule prime = rule("primeRule", Solution.primeRule());
                TicketRule pal = rule("palindromeRule", Solution.palindromeRule());
                int odds = 0, primes = 0, pals = 0;
                for (int n = -999; n <= 1000; n++) if (odd.accepts(n)) odds++;
                Check.eq(1000, odds, "odd numbers from -999 to 1000");
                for (int n = -50; n < 200_000; n++) if (prime.accepts(n)) primes++;
                Check.eq(17984, primes, "prime numbers below 200000");
                for (int n = -1000; n < 200_000; n++) if (pal.accepts(n)) pals++;
                Check.eq(1199, pals, "palindromes from -1000 to 199999 (the negative ones do not count)");
                return;
            }
            case "large": {
                TicketRule prime = rule("primeRule", Solution.primeRule());
                askAll("primeRule", prime, true, Integer.MAX_VALUE, 2_147_483_629, 2_147_483_587, 1_000_000_007, 1_000_000_033);
                askAll("primeRule", prime, false, 2_147_483_646, 2_147_483_645, 1_000_000_011, 46_327 * 46_337, 46_337 * 46_337);
                TicketRule pal = rule("palindromeRule", Solution.palindromeRule());
                askAll("palindromeRule", pal, true, 2_147_447_412, 1_000_000_001);
                askAll("palindromeRule", pal, false, Integer.MAX_VALUE, 2_147_447_413);
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
