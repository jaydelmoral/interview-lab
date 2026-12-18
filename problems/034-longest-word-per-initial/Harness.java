import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static final String SANDIA = "Sandía", RIO = "río", RATON = "Ratón";

    static Map<Character, String> run(String... words) {
        Map<Character, String> result = Solution.longestByInitial(words);
        Check.ok(result != null, "longestByInitial() " + Check.t("devolvió null", "returned null"));
        return result;
    }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                Check.eq(Map.of('m', "mar", 'r', RATON, 's', SANDIA), run("sol", SANDIA, RIO, "rayo", RATON, "mar"), "the first example");
                Check.eq(Map.of('a', "ab", 'c', "cd"), run("ab", "cd", "ae"), "the second example (a tie: the first one wins)");
                Check.eq(Map.of('x', "x"), run("", "x"), "the third example (the empty string is ignored)");
                return;
            }
            case "mixed_case": {
                Check.eq(Map.of('z', "zebra"), run("Zeta", "zz", "zebra"), "z and Z are the same initial");
                Check.eq(Map.of('a', "ALPHABETIC"), run("Alpha", "alphabet", "ALPHABETIC"), "the word comes back exactly as it was written, and the key in lower case");
                Check.eq(Map.of('s', SANDIA), run("sol", SANDIA), "the longest of s and S");
                int n = 100_000;                                                      // a long array: 100,000 words with letters of both cases
                Random random = new Random(34);
                String[] words = new String[n];
                String[] best = new String[26];
                for (int i = 0; i < n; i++) {
                    int length = 1 + random.nextInt(12);
                    StringBuilder word = new StringBuilder();
                    for (int k = 0; k < length; k++) word.append((char) ((random.nextBoolean() ? 'a' : 'A') + random.nextInt(26)));
                    words[i] = word.toString();
                    int initial = Character.toLowerCase(words[i].charAt(0)) - 'a';
                    if (best[initial] == null || words[i].length() > best[initial].length()) best[initial] = words[i];     // the first of the longest wins
                }
                Map<Character, String> expected = new TreeMap<>();
                for (int k = 0; k < 26; k++) if (best[k] != null) expected.put((char) ('a' + k), best[k]);
                Check.eq(expected, run(words), "longest word per initial among " + n + " words");
                return;
            }
            case "tie": {
                Check.eq(Map.of('a', "ab", 'c', "cd"), run("ab", "cd", "ae"), "the first of two words of the same length");
                Check.eq(Map.of('a', "Ab"), run("Ab", "aB"), "a tie between the same initial in both cases: the first one");
                Check.eq(Map.of('x', "xyz"), run("xy", "xyz", "XYZ"), "a tie that comes after a shorter word");
                Check.eq(Map.of('a', "aaa", 'b', "bb"), run("aa", "aaa", "bb", "aaa"), "a longer word replaces the shorter one");
                return;
            }
            case "empty": {
                Check.eq(Map.of(), run(), "no words");
                Check.eq(Map.of(), run(""), "a single empty string");
                Check.eq(Map.of(), run("", "", ""), "only empty strings");
                Check.eq(Map.of('k', "kilo"), run("", "kilo", "", "kg"), "empty strings between real words");
                return;
            }
            case "sorted": {
                Map<Character, String> result = run("zeta", "alpha", "mu", "pi", "omega", "beta");
                Check.eq(List.of('a', 'b', 'm', 'o', 'p', 'z'), new ArrayList<>(result.keySet()), "the keys come out ordered by initial");
                return;
            }
            case "values_are_strings": {
                Map<?, ?> result = run("sol", SANDIA, "mar");
                Check.eq(2, result.size(), "number of entries");
                for (Map.Entry<?, ?> e : result.entrySet()) {
                    Check.ok(e.getKey() instanceof Character, "the key " + e.getKey() + " must be a Character");
                    Check.ok(e.getValue() instanceof String, "the value of " + e.getKey() + " must be a String (the word itself), not " + e.getValue().getClass().getSimpleName());
                }
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
