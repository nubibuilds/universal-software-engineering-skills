package payments;

import java.util.ArrayList;
import java.util.List;

/** Minimal test runner: each test class registers named checks. Exits non-zero on any failure. */
public final class TestMain {
    public interface Case {
        void run() throws Exception;
    }

    private static final List<String> failures = new ArrayList<>();
    private static int passed = 0;

    public static void check(String name, Case c) {
        try {
            c.run();
            passed++;
        } catch (Throwable t) {
            failures.add(name + ": " + t);
        }
    }

    public static void assertTrue(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }

    public static void main(String[] args) {
        AllocatorTest.register();
        MoneyTest.register();
        for (String f : failures) {
            System.out.println("FAIL " + f);
        }
        System.out.println(passed + " passed, " + failures.size() + " failed");
        System.exit(failures.isEmpty() ? 0 : 1);
    }
}
