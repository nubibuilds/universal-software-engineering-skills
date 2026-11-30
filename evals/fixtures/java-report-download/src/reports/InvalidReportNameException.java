package reports;

/** Thrown when a requested report name cannot be served. */
public final class InvalidReportNameException extends RuntimeException {
    public InvalidReportNameException(String name) {
        super("invalid report name: \"" + name + "\"");
    }
}
