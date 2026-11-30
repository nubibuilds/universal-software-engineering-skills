package payments;

/** Thrown for any invalid payment input. */
public final class PaymentException extends RuntimeException {
    private final String code;

    public PaymentException(String code, String message) {
        super(message);
        this.code = code;
    }

    public String code() {
        return code;
    }
}
