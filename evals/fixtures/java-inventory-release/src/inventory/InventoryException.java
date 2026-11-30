package inventory;

/** The only exception inventory operations throw. */
public final class InventoryException extends RuntimeException {
    private final ErrorCode code;

    public InventoryException(ErrorCode code, String message) {
        super(message);
        this.code = code;
    }

    public ErrorCode code() {
        return code;
    }
}
