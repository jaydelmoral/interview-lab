import java.util.*;

final class Money implements Comparable<Money> {
    private final String currency;
    private final long cents;

    private Money(String currency, long cents) {
        this.currency = currency;
        this.cents = cents;
    }

    static Money of(String currency, long cents) {
        if (currency == null || !currency.matches("[A-Z]{3}")) throw new IllegalArgumentException("currency must be three upper-case letters");
        return new Money(currency, cents);
    }

    Money add(Money other) {
        requireSameCurrency(other);
        return new Money(currency, cents + other.cents);
    }

    private void requireSameCurrency(Money other) {
        if (!currency.equals(other.currency)) throw new IllegalArgumentException("different currencies");
    }

    @Override
    public int compareTo(Money other) {
        requireSameCurrency(other);
        return Long.compare(cents, other.cents);
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Money)) return false;
        Money m = (Money) o;
        return cents == m.cents && currency.equals(m.currency);
    }

    @Override
    public int hashCode() {
        return Objects.hash(currency, cents);
    }

    @Override
    public String toString() {
        long abs = Math.abs(cents);
        return String.format("%s %s%d.%02d", currency, cents < 0 ? "-" : "", abs / 100, abs % 100);
    }
}
