package inventory;

import static inventory.TestMain.assertCode;
import static inventory.TestMain.assertTrue;
import static inventory.TestMain.check;

final class InventoryTest {
    private InventoryTest() {
    }

    private static Inventory setup(AuditLog audit) {
        Inventory inv = new Inventory(audit);
        inv.addStock("SKU-1", 10);
        return inv;
    }

    static void register() {
        check("addStock increases what is available", () -> assertTrue(setup(new AuditLog()).available("SKU-1") == 10, "available"));
        check("reserve moves stock and is audited", () -> {
            AuditLog audit = new AuditLog();
            Inventory inv = setup(audit);
            inv.reserve("SKU-1", 4);
            assertTrue(inv.available("SKU-1") == 6 && inv.reserved("SKU-1") == 4, "counts");
            assertTrue(audit.entries().get(audit.entries().size() - 1).equals(new AuditLog.AuditEntry("reserve", "SKU-1", 4)), "audit");
        });
        check("reserve rejects more than is available and changes nothing", () -> {
            AuditLog audit = new AuditLog();
            Inventory inv = setup(audit);
            assertCode(ErrorCode.INSUFFICIENT_STOCK, () -> inv.reserve("SKU-1", 11));
            assertTrue(inv.reserved("SKU-1") == 0 && audit.entries().size() == 1, "unchanged");
        });
        check("reserve validates quantity and SKU", () -> {
            Inventory inv = setup(new AuditLog());
            assertCode(ErrorCode.INVALID_QUANTITY, () -> inv.reserve("SKU-1", 0));
            assertCode(ErrorCode.UNKNOWN_SKU, () -> inv.reserve("NOPE", 1));
        });
    }
}
