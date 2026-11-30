package payments;

/** Splits an order total across payment methods. */
public final class Allocator {
    private Allocator() {
    }

    /**
     * Splits totalCents across payment methods in proportion to their weights.
     * Returns one share per weight, in the same order.
     */
    public static long[] allocate(long totalCents, int[] weights) {
        if (totalCents < 0) {
            throw new PaymentException("INVALID_TOTAL", "total must be non-negative, got " + totalCents);
        }
        if (weights == null || weights.length == 0) {
            throw new PaymentException("NO_METHODS", "at least one payment method is required");
        }
        long weightSum = 0;
        for (int w : weights) {
            if (w < 0) {
                throw new PaymentException("INVALID_WEIGHT", "weights must be non-negative");
            }
            weightSum += w;
        }
        if (weightSum == 0) {
            throw new PaymentException("INVALID_WEIGHT", "at least one weight must be positive");
        }
        long[] shares = new long[weights.length];
        for (int i = 0; i < weights.length; i++) {
            shares[i] = Math.round((double) totalCents * weights[i] / weightSum);
        }
        return shares;
    }
}
