import java.util.*;

public class Harness {
    public static void main(String[] a) {
        Runner.run(a[0], Harness::t);
    }

    static void t(String id) throws Throwable {
        Solution s = new Solution();
        switch (id) {
            case "basic": {
                Check.eq(new int[]{1, 4, 2}, s.countCommands(new String[]{"ls", "mv", "cp", "!1", "!4", "mv", "!5"}), Check.t("ejemplo 1", "example 1"));
                Check.eq(new int[]{3, 0, 0}, s.countCommands(new String[]{"cp", "!1", "!2"}), Check.t("ejemplo 2", "example 2"));
                Check.eq(new int[]{0, 3, 2}, s.countCommands(new String[]{"mv", "ls", "!2", "!1", "!3"}), Check.t("ejemplo 3", "example 3"));
                return;
            }
            case "chain": {
                Check.eq(new int[]{4, 0, 3}, s.countCommands(new String[]{"cp", "!1", "!2", "!3", "mv", "!5", "!6"}), Check.t("una repetición que apunta a otra repetición", "a repetition that points to another repetition"));
                Check.eq(new int[]{0, 5, 0}, s.countCommands(new String[]{"ls", "!1", "!1", "!3", "!2"}), Check.t("varias repeticiones encadenadas", "several chained repetitions"));
                return;
            }
            case "long": {
                int n = 100_000;
                String[] h = new String[n];
                h[0] = "ls";
                for (int i = 1; i < n; i++) h[i] = "!" + i;
                Check.eq(new int[]{0, n, 0}, s.countCommands(h), Check.t("cadena de 100 000 repeticiones", "chain of 100,000 repetitions"));
                return;
            }
            case "single": {
                Check.eq(new int[]{1, 0, 0}, s.countCommands(new String[]{"cp"}), Check.t("un solo comando (cp)", "a single command (cp)"));
                Check.eq(new int[]{0, 0, 1}, s.countCommands(new String[]{"mv"}), Check.t("un solo comando (mv)", "a single command (mv)"));
                return;
            }
            case "digits": {
                String[] h = new String[12_346];
                Arrays.fill(h, "cp");
                h[12_344] = "mv";          // position 12345
                h[12_345] = "!12345";      // position 12346 repeats position 12345
                Check.eq(new int[]{12_344, 0, 2}, s.countCommands(h), Check.t("`!n` con n de varios dígitos", "`!n` with a many-digit n"));
                return;
            }
            case "equals": {
                String[] h = {new String("cp"), new String("!1"), new String("ls"), new String("!3"), new String("mv")};
                Check.eq(new int[]{2, 2, 1}, s.countCommands(h), Check.t("compara los textos con equals (o switch), no con ==", "compare the texts with equals (or switch), not with =="));
                return;
            }
            default: throw new AssertionError(Check.t("prueba desconocida", "unknown test"));
        }
    }
}
