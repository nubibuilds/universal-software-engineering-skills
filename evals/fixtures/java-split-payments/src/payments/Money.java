package payments;

/** Display helpers for receipts. Display only; never parse the result back. */
public final class Money {
    private Money() {
    }

    /** Formats cents, e.g. 1234 -> "$12.34". */
    public static String format(long cents) {
        String sign = cents < 0 ? "-" : "";
        long abs = Math.abs(cents);
        return String.format("%s$%d.%02d", sign, abs / 100, abs % 100);
    }
}
