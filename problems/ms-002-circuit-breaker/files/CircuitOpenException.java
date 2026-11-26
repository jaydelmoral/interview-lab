/** Thrown instead of calling a dependency that is known to be failing. */
class CircuitOpenException extends RuntimeException {
    CircuitOpenException() {
        super("circuit is open");
    }
}
