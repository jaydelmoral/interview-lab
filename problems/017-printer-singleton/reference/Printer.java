class Printer {

    private static final class Holder {
        static final Printer INSTANCE = new Printer();
    }

    private Printer() { }

    static Printer getInstance() {
        return Holder.INSTANCE;
    }

    void print(String message) {
        if (message == null) throw new IllegalArgumentException("message must not be null");
        System.out.println(message);
    }
}
