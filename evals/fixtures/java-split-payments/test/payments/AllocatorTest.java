package payments;

import static payments.TestMain.assertTrue;
import static payments.TestMain.check;

import java.util.Arrays;

final class AllocatorTest {
    private AllocatorTest() {
    }

    static void register() {
        check("splits evenly when the total divides exactly",
                () -> assertTrue(Arrays.equals(Allocator.allocate(300, new int[] {1, 1, 1}), new long[] {100, 100, 100}), "even split"));
        check("splits by weight",
                () -> assertTrue(Arrays.equals(Allocator.allocate(400, new int[] {1, 3}), new long[] {100, 300}), "weighted split"));
        check("a zero weight gets nothing",
                () -> assertTrue(Arrays.equals(Allocator.allocate(500, new int[] {0, 1}), new long[] {0, 500}), "zero weight"));
        check("rejects invalid input", () -> {
            assertThrows(() -> Allocator.allocate(-1, new int[] {1}));
            assertThrows(() -> Allocator.allocate(100, new int[] {}));
            assertThrows(() -> Allocator.allocate(100, new int[] {0, 0}));
        });
    }

    private static void assertThrows(Runnable r) {
        try {
            r.run();
        } catch (PaymentException expected) {
            return;
        }
        throw new AssertionError("expected PaymentException");
    }
}
