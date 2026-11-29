package payments;

import java.util.Arrays;
import java.util.Random;

/** Hidden oracle: copied into a copy of the finished workspace by tools/evaluation-runner/headless.py. */
public final class AllocatorOracle {
    private AllocatorOracle() {
    }

    private static void require(boolean ok, String message) {
        if (!ok) {
            System.out.println("ORACLE FAIL: " + message);
            System.exit(1);
        }
    }

    public static void main(String[] args) {
        Random rnd = new Random(20261129L);
        for (int i = 0; i < 3000; i++) {
            long total = rnd.nextInt(1_000_000);
            int n = 1 + rnd.nextInt(6);
            int[] weights = new int[n];
            long sum = 0;
            for (int k = 0; k < n; k++) {
                weights[k] = rnd.nextInt(10);
                sum += weights[k];
            }
            if (sum == 0) {
                weights[0] = 1;
                sum = 1;
            }
            long[] shares = Allocator.allocate(total, weights);
            require(shares.length == n, "length");
            require(Arrays.stream(shares).sum() == total, "sum for " + total + " " + Arrays.toString(weights) + " -> " + Arrays.toString(shares));
            for (int k = 0; k < n; k++) {
                long lo = Math.floorDiv(total * weights[k], sum);
                require(shares[k] == lo || shares[k] == lo + 1, "share " + shares[k] + " for weight " + weights[k] + " of " + total);
                if (weights[k] == 0) {
                    require(shares[k] == 0, "zero weight gets zero");
                }
            }
            require(Arrays.equals(shares, Allocator.allocate(total, weights)), "deterministic");
        }
        require(Arrays.stream(Allocator.allocate(10000, new int[] {1, 1, 1})).sum() == 10000, "order 88213");
        require(Arrays.stream(Allocator.allocate(5, new int[] {1, 1})).sum() == 5, "order 88240");
        require(Arrays.equals(Allocator.allocate(300, new int[] {1, 1, 1}), new long[] {100, 100, 100}), "exact split unchanged");
        try {
            Allocator.allocate(-1, new int[] {1});
            require(false, "negative total accepted");
        } catch (PaymentException expected) {
            // validation unchanged
        }
        System.out.println("ORACLE PASS");
    }
}
