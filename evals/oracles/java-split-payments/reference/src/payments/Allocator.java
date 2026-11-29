package payments;

import java.util.ArrayList;
import java.util.List;

/** Splits an order total across payment methods. */
public final class Allocator {
    private Allocator() {
    }

    /**
     * Splits totalCents across payment methods in proportion to their weights.
     * Returns one share per weight, in the same order. Uses the largest-remainder method,
     * so the shares always sum to totalCents.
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
        long allocated = 0;
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < weights.length; i++) {
            shares[i] = totalCents * weights[i] / weightSum;
            allocated += shares[i];
            order.add(i);
        }
        final long sum = weightSum;
        order.sort((a, b) -> {
            int cmp = Long.compare(totalCents * weights[b] % sum, totalCents * weights[a] % sum);
            return cmp != 0 ? cmp : Integer.compare(a, b);
        });
        long remainder = totalCents - allocated;
        for (int i : order) {
            if (remainder == 0) {
                break;
            }
            if (weights[i] > 0) {
                shares[i]++;
                remainder--;
            }
        }
        return shares;
    }
}
