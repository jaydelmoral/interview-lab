import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                String text = "login error login timeout login error refund";
                Check.eq(List.of("login", "error"), Solution.topWords(text, 2), "top 2");
                Check.eq(List.of("login"), Solution.topWords(text, 1), "top 1");
                return;
            }
            case "normalize": {
                String text = "Error! error, ERROR... Login? login; user's user";
                Check.eq(List.of("error", "login", "user"), Solution.topWords(text, 3), "case and punctuation");
                Check.eq(List.of("a", "b"), Solution.topWords("a-b a_b 3a 4b", 2), "digits and symbols separate words");
                return;
            }
            case "ties": {
                Check.eq(List.of("apple", "kiwi", "pear", "zebra"), Solution.topWords("zebra pear kiwi apple", 4), "all tied");
                Check.eq(List.of("b", "a", "c"), Solution.topWords("a b b c c a b", 3), "b=3 first, then a and c (2 each) alphabetically");
                return;
            }
            case "bounds": {
                Check.eq(List.of(), Solution.topWords("x y z", 0), "k = 0");
                Check.eq(List.of("x", "y", "z"), Solution.topWords("x y z", 10), "k larger than the vocabulary");
                Check.eq(List.of(), Solution.topWords("", 3), "empty text");
                Check.eq(List.of(), Solution.topWords("123 456 !!!", 3), "no words at all");
                Check.eq(List.of(), Solution.topWords("x y", -1), "negative k");
                return;
            }
            case "large": {
                Random rnd = new Random(11);
                StringBuilder sb = new StringBuilder();
                String[] vocab = new String[2000];
                for (int i = 0; i < vocab.length; i++) vocab[i] = "" + (char) ('a' + i % 26) + (char) ('a' + (i / 26) % 26) + (char) ('a' + (i / 676) % 26);
                int[] count = new int[vocab.length];
                for (int i = 0; i < 300_000; i++) { int w = (int) Math.abs(rnd.nextGaussian() * 300) % vocab.length; count[w]++; sb.append(vocab[w]).append(i % 7 == 0 ? ", " : " "); }
                List<String> got = Solution.topWords(sb.toString(), 3);
                Check.eq(3, got.size(), "size");
                int best = 0; for (int c : count) best = Math.max(best, c);
                Check.eq(best, count[Arrays.asList(vocab).indexOf(got.get(0))], "the first word must be the most frequent one");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
