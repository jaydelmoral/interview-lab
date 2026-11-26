import java.lang.reflect.*;
import java.util.*;

public class Harness {
    public static void main(String[] a) { Runner.run(a[0], Harness::t); }

    static void t(String id) throws Throwable {
        switch (id) {
            case "equality": {
                Money a = Money.of("USD", 1250), b = Money.of("USD", 1250);
                Check.ok(a != b, "of(...) is expected to build new objects here");
                Check.ok(a.equals(b) && b.equals(a), "equal currency and amount must be equals()");
                Check.ok(a.hashCode() == b.hashCode(), "equal objects must have the same hashCode");
                Check.eq(1, new HashSet<>(List.of(a, b)).size(), "size of a HashSet holding both");
                Check.ok(!a.equals(Money.of("USD", 1251)), "different amount");
                Check.ok(!a.equals(Money.of("EUR", 1250)), "different currency");
                Check.ok(!a.equals(null), "equals(null) must be false");
                Check.ok(!a.equals("USD 12.50"), "equals(other type) must be false");
                return;
            }
            case "add": {
                Money a = Money.of("MXN", 1000), b = Money.of("MXN", 255);
                Money c = a.add(b);
                Check.eq(Money.of("MXN", 1255), c, "1000 + 255");
                Check.eq(Money.of("MXN", 1000), a, "the left operand must not change");
                Check.eq(Money.of("MXN", 255), b, "the right operand must not change");
                Check.eq(Money.of("MXN", -45), Money.of("MXN", 100).add(Money.of("MXN", -145)), "negative result");
                Check.raises(IllegalArgumentException.class, () -> a.add(Money.of("USD", 1)), "different currencies");
                return;
            }
            case "format": {
                Check.eq("USD 12.50", Money.of("USD", 1250).toString(), "12.50");
                Check.eq("EUR 0.05", Money.of("EUR", 5).toString(), "0.05");
                Check.eq("USD 0.00", Money.of("USD", 0).toString(), "zero");
                Check.eq("USD -3.07", Money.of("USD", -307).toString(), "negative");
                Check.eq("MXN -0.05", Money.of("MXN", -5).toString(), "negative below one unit");
                Check.eq("MXN 100000.00", Money.of("MXN", 10_000_000).toString(), "large");
                return;
            }
            case "validation": {
                Check.raises(IllegalArgumentException.class, () -> Money.of(null, 1), "null currency");
                Check.raises(IllegalArgumentException.class, () -> Money.of("", 1), "empty currency");
                Check.raises(IllegalArgumentException.class, () -> Money.of("US", 1), "two letters");
                Check.raises(IllegalArgumentException.class, () -> Money.of("usd", 1), "lower case");
                Check.raises(IllegalArgumentException.class, () -> Money.of("USDX", 1), "four letters");
                Check.raises(IllegalArgumentException.class, () -> Money.of("U$D", 1), "symbol");
                return;
            }
            case "compare": {
                List<Money> l = new ArrayList<>(List.of(Money.of("USD", 500), Money.of("USD", -20), Money.of("USD", 100)));
                Collections.sort(l);
                Check.eq(List.of(Money.of("USD", -20), Money.of("USD", 100), Money.of("USD", 500)), l, "sorted ascending");
                Check.ok(Money.of("USD", 5).compareTo(Money.of("USD", 5)) == 0, "equal amounts compare as 0");
                Check.ok(Money.of("USD", 1).compareTo(Money.of("USD", 2)) < 0, "less than");
                Check.raises(IllegalArgumentException.class, () -> Money.of("USD", 1).compareTo(Money.of("EUR", 1)), "different currencies");
                return;
            }
            case "immutable": {
                Check.ok(Modifier.isFinal(Money.class.getModifiers()), "class Money must be final");
                for (Field f : Money.class.getDeclaredFields()) {
                    if (Modifier.isStatic(f.getModifiers())) continue;
                    Check.ok(Modifier.isPrivate(f.getModifiers()) && Modifier.isFinal(f.getModifiers()), "field '" + f.getName() + "' must be private final");
                }
                for (Method m : Money.class.getDeclaredMethods()) {
                    Check.ok(!(m.getName().startsWith("set") && m.getParameterCount() == 1), "a value object must not have setters: " + m.getName());
                }
                return;
            }
            default: throw new AssertionError("unknown test");
        }
    }
}
