/** Port: a source of unique order ids. Every call to next() consumes an id. */
interface IdGenerator {
    String next();
}
