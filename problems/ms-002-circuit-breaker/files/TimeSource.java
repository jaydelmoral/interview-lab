/** Port: the current time in milliseconds. Tests move it by hand, so nothing ever really waits. */
interface TimeSource {
    long millis();
}
