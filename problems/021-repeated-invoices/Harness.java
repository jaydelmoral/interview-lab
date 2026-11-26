import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static void t(String id) throws Throwable {
        switch (id) {
            case "small": {
                Check.eq(List.of("F-10", "F-11"), Solution.repeatedInvoices(List.of("F-10", "F-11", "F-10", "F-12", "F-11", "F-10")), "example");
                Check.eq(List.of("X"), Solution.repeatedInvoices(List.of("X", "Y", "X")), "one repeated");
                return;
            }
            case "order": {
                Check.eq(List.of("A", "B"), Solution.repeatedInvoices(List.of("B", "A", "A", "B")), "A repeats (position 2) before B (position 3)");
                Check.eq(List.of("A"), Solution.repeatedInvoices(List.of("A", "A", "A", "A")), "listed once, however many times");
                Check.eq(List.of("C", "B", "A"), Solution.repeatedInvoices(List.of("A", "B", "C", "C", "B", "A", "C")), "second occurrences at positions 3 (C), 4 (B) and 5 (A)");
                return;
            }
            case "contract": {
                Check.eq(List.of(), Solution.repeatedInvoices(List.of("a", "b", "c")), "no repetitions");
                Check.eq(List.of(), Solution.repeatedInvoices(List.of()), "empty input");
                Check.eq(List.of(), Solution.repeatedInvoices(List.of("f-1", "F-1")), "case matters");
                List<String> in = new ArrayList<>(List.of("p", "p", "q"));
                List<String> copy = new ArrayList<>(in);
                Solution.repeatedInvoices(in);
                Check.eq(copy, in, "the input must not change");
                return;
            }
            case "large": {
                int n = 300_000;
                List<String> in = new ArrayList<>(n);
                for (int i = 0; i < n - 1000; i++) in.add(String.format("INV-%07d", i));
                for (int i = 0; i < 1000; i++) in.add(String.format("INV-%07d", i * 7));
                List<String> out = Solution.repeatedInvoices(in);
                Check.eq(1000, out.size(), "repeated invoices");
                Check.eq("INV-0000000", out.get(0), "first");
                Check.eq("INV-0006993", out.get(999), "last");
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
