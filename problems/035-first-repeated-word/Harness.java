import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    /** An empty text is shown as "" so that a message never reads "expected  but got x". */
    static String show(String s) { return s.isEmpty() ? "\"\"" : s; }

    static void ask(String expected, String text) {
        String shown = text == null ? "null" : text.length() > 60 ? "\"" + text.substring(0, 60) + "...\" (" + text.length() + " characters)" : "\"" + text + "\"";   // a long text must not hide the verdict
        String call = "firstRepeatedWord(" + shown + ")";
        String got = Solution.firstRepeatedWord(text);
        Check.ok(got != null, call + " " + Check.t("devolvió null: se espera un texto (el texto vacío \"\" si nada se repite)", "returned null: a text is expected (the empty text \"\" when nothing repeats)"));
        Check.eq(show(expected), show(got), call);
    }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                ask("el", "el perro y el gato y el raton");
                ask("b", "a b b a");
                ask("hola", "Hola mundo hola");
                ask("", "uno dos tres");
                return;
            }
            case "second_occurrence": {
                ask("b", "a b b a");                          // not the first word that repeats later ("a"), but the word whose second appearance comes first
                ask("y", "x y z y x");
                ask("p", "p q r p q");
                ask("one", "one two one two");
                ask("a", "b a a b");
                ask("a", "a a b b");
                return;
            }
            case "large": {
                int words = 199_990;                          // 4-letter words, all different, in a shuffled order: just under 1,000,000 characters
                List<String> list = new ArrayList<>(words);
                for (int i = 0; i < words; i++) {
                    list.add("" + (char) ('a' + i % 26) + (char) ('a' + i / 26 % 26) + (char) ('a' + i / 676 % 26) + (char) ('a' + i / 17_576 % 26));
                }
                Collections.shuffle(list, new Random(35));
                String repeated = list.get(150_000);
                StringBuilder text = new StringBuilder();
                for (String word : list) text.append(word).append(' ');
                text.append(repeated.toUpperCase());          // the only repeat, at the very end, in upper case
                Check.ok(text.length() >= 999_000 && text.length() <= 1_000_000, "the text has " + text.length() + " characters");
                ask(repeated, text.toString());
                return;
            }
            case "null_blank": {
                ask("", null);
                ask("", "");
                ask("", "   ");
                return;
            }
            case "spaces": {
                ask("sol", "  sol   luna  SOL ");
                ask("sol", "  Sol   luna  SOL ");           // returned in lower case, not as the first or the second one was written
                ask("x", "x    x");
                ask("", "  a  ");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
