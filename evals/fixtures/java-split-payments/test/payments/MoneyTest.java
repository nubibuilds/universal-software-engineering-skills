package payments;

import static payments.TestMain.assertTrue;
import static payments.TestMain.check;

final class MoneyTest {
    private MoneyTest() {
    }

    static void register() {
        check("formats cents", () -> assertTrue(Money.format(1234).equals("$12.34"), Money.format(1234)));
        check("formats negative cents", () -> assertTrue(Money.format(-5).equals("-$0.05"), Money.format(-5)));
    }
}
