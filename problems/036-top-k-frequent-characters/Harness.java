import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static List<Character> top(String s, int k) {
        List<Character> result = Solution.topKChars(s, k);
        Check.ok(result != null, "topKChars() " + Check.t("devolvió null", "returned null"));
        return result;
    }

    static void ask(List<Character> expected, String s, int k) {
        Check.eq(expected, top(s, k), "topKChars(\"" + (s.length() > 40 ? s.substring(0, 40) + "..." : s) + "\", " + k + ")");
    }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                ask(List.of('a', 'n'), "banana bandana", 2);
                ask(List.of('a', 'b'), "abcabc", 2);
                ask(List.of('a', 'A'), "aAa", 2);
                ask(List.of('a', 'b'), "aab", 10);
                return;
            }
            case "large": {
                int n = 1_000_000;
                String alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQ  ";       // 43 letters and two spaces: the spaces are frequent and must be ignored
                Random random = new Random(36);
                StringBuilder text = new StringBuilder(n);
                int[] counts = new int[65_536];
                for (int i = 0; i < n; i++) {
                    char c = alphabet.charAt(random.nextInt(alphabet.length()));
                    text.append(c);
                    counts[c]++;
                }
                String s = text.toString();
                for (int k : new int[]{5, 100}) {
                    List<Character> expected = new ArrayList<>();                           // plain loops: the highest count, the smaller character on a tie, one at a time
                    boolean[] taken = new boolean[65_536];
                    while (expected.size() < k) {
                        int best = -1;
                        for (int c = 0; c < 65_536; c++) {
                            if (c == ' ' || taken[c] || counts[c] == 0) continue;
                            if (best < 0 || counts[c] > counts[best]) best = c;
                        }
                        if (best < 0) break;
                        taken[best] = true;
                        expected.add((char) best);
                    }
                    List<Character> got = top(s, k);
                    Check.eq(expected, got, "the " + k + " most frequent characters of a text of " + n + " characters");
                }
                return;
            }
            case "ties": {
                ask(List.of('a', 'b', 'c'), "abcabc", 3);
                ask(List.of('a', 'b'), "cbacba", 2);
                ask(List.of('A', 'B', 'a', 'b'), "aAbB", 4);                  // 'A' (65) comes before 'a' (97)
                ask(List.of('x', 'y'), "zzyyxx", 2);
                ask(List.of('a', 'b', 'c'), "bbaaac", 3);
                return;
            }
            case "k_and_empty": {
                ask(List.of('a', 'b'), "aab", 10);
                ask(List.of(), "", 3);
                ask(List.of(), "    ", 2);
                ask(List.of('a'), "abc", 1);
                ask(List.of('b', 'a'), "abb", 5);
                return;
            }
            case "spaces_case": {
                ask(List.of('a'), " a b  ", 1);                                // the spaces are the most frequent character here, and they do not count
                ask(List.of('a', 'A'), "a A a", 2);
                ask(List.of('A', 'a'), "Aa aA", 2);
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
