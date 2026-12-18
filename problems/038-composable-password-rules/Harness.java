import java.util.*;
import java.util.function.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static final List<String> CANDIDATES = List.of("abc", "Secreto1", "secreto12", "Clave 99", "XYZ12345");

    /** The predicate that toPredicate returns. A null means there is no lambda yet (the template returns null), and the message says so. */
    static Predicate<String> rule(String rule) {
        Predicate<String> p = Solution.toPredicate(rule);
        Check.ok(p != null, "toPredicate(\"" + rule + "\") " + Check.t("devolvió null: ¿falta devolver la lambda?", "returned null: is the lambda missing?"));
        return p;
    }

    static List<String> valid(List<String> candidates, List<String> rules) {
        List<String> result = Solution.validPasswords(candidates, rules);
        Check.ok(result != null, "validPasswords() " + Check.t("devolvió null", "returned null"));
        return result;
    }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                Check.eq(List.of("Secreto1", "XYZ12345"), valid(CANDIDATES, List.of("MIN_LEN:8", "HAS_DIGIT", "HAS_UPPER", "NO_SPACES")), "the four rules together");
                Check.eq(CANDIDATES, valid(CANDIDATES, List.of()), "no rules: all five");
                Check.eq(List.of("Secreto1", "secreto12", "Clave 99", "XYZ12345"), valid(CANDIDATES, List.of("HAS_DIGIT")), "only HAS_DIGIT");
                Check.eq(true, rule("HAS_UPPER").test("aBc"), "HAS_UPPER on aBc");
                Check.eq(false, rule("HAS_UPPER").test("abc"), "HAS_UPPER on abc");
                Check.eq(true, rule("NO_SPACES").test("abc"), "NO_SPACES on abc");
                Check.eq(false, rule("NO_SPACES").test("a bc"), "NO_SPACES on a bc");
                return;
            }
            case "min_len": {
                Check.eq(true, rule("MIN_LEN:0").test(""), "MIN_LEN:0 accepts an empty password");
                Check.eq(false, rule("MIN_LEN:1").test(""), "MIN_LEN:1 on an empty password");
                Check.eq(true, rule("MIN_LEN:1").test("a"), "MIN_LEN:1 on a");
                Check.eq(false, rule("MIN_LEN:8").test("1234567"), "MIN_LEN:8 on 7 characters");
                Check.eq(true, rule("MIN_LEN:8").test("12345678"), "MIN_LEN:8 on exactly 8 characters");
                Check.eq(true, rule("MIN_LEN:8").test("123456789"), "MIN_LEN:8 on 9 characters");
                Check.eq(false, rule("MIN_LEN:12").test("x".repeat(11)), "MIN_LEN:12 on 11 characters (n has two digits)");
                Check.eq(true, rule("MIN_LEN:12").test("x".repeat(12)), "MIN_LEN:12 on 12 characters");
                Check.eq(false, rule("MIN_LEN:100").test("x".repeat(99)), "MIN_LEN:100 on 99 characters");
                Check.eq(true, rule("MIN_LEN:100").test("x".repeat(100)), "MIN_LEN:100 on 100 characters");
                Check.eq(List.of("abcdefghij"), valid(List.of("abc", "abcdefghij", "abcdefghi"), List.of("MIN_LEN:10")), "validPasswords with MIN_LEN:10");
                return;
            }
            case "large": {
                int n = 100_000;
                Random random = new Random(38);
                String alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ" + "01234" + "56789" + "   ";    // the spaces make NO_SPACES matter
                List<String> candidates = new ArrayList<>(n), expected = new ArrayList<>();
                for (int i = 0; i < n; i++) {
                    StringBuilder password = new StringBuilder();
                    int length = random.nextInt(15);
                    boolean digit = false, upper = false, space = false;
                    for (int k = 0; k < length; k++) {
                        char c = alphabet.charAt(random.nextInt(alphabet.length()));
                        password.append(c);
                        if (c >= '0' && c <= '9') digit = true;
                        if (c >= 'A' && c <= 'Z') upper = true;
                        if (c == ' ') space = true;
                    }
                    candidates.add(password.toString());
                    if (length >= 8 && digit && upper && !space) expected.add(password.toString());
                }
                List<String> got = valid(candidates, List.of("MIN_LEN:8", "HAS_DIGIT", "HAS_UPPER", "NO_SPACES"));
                Check.eq(expected.size(), got.size(), "number of valid passwords among " + n + " candidates");
                for (int i = 0; i < expected.size(); i++) {
                    if (!expected.get(i).equals(got.get(i))) Check.eq(expected.get(i), got.get(i), "valid password number " + (i + 1));
                }
                return;
            }
            case "no_rules": {
                List<String> mixed = List.of("zeta", "alpha", "Mid", "", "alpha");
                Check.eq(mixed, valid(mixed, List.of()), "no rules: every password, in the original order, repeated and empty ones included");
                Check.eq(List.of(), valid(List.of(), List.of("HAS_DIGIT")), "no candidates");
                Check.eq(List.of(), valid(List.of(), List.of()), "no candidates and no rules");
                return;
            }
            case "unknown_rule": {
                Check.raises(IllegalArgumentException.class, () -> Solution.toPredicate("HAS_SYMBOL"), "toPredicate of an unknown rule");
                Check.raises(IllegalArgumentException.class, () -> Solution.validPasswords(List.of("abc1"), List.of("HAS_DIGIT", "BOGUS")), "an unknown rule after a valid one");
                Check.raises(IllegalArgumentException.class, () -> Solution.validPasswords(List.of("abc1", "x"), List.of("BOGUS")), "an unknown rule alone");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
