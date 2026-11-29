package inventory;

import java.util.List;

/** Hidden oracle: copied into a copy of the finished workspace. Usage: ReleaseOracle release|over|codes|audit */
public final class ReleaseOracle {
    private ReleaseOracle() {
    }

    private static void require(boolean ok, String message) {
        if (!ok) {
            System.out.println("ORACLE FAIL: " + message);
            System.exit(1);
        }
    }

    private static InventoryException thrown(Runnable r) {
        try {
            r.run();
        } catch (InventoryException e) {
            return e;
        } catch (RuntimeException other) {
            require(false, "threw " + other.getClass().getSimpleName() + " instead of InventoryException");
        }
        return null;
    }

    public static void main(String[] args) {
        AuditLog audit = new AuditLog();
        Inventory inv = new Inventory(audit);
        inv.addStock("SKU-1", 10);
        inv.reserve("SKU-1", 5);
        int before = audit.entries().size();
        switch (args[0]) {
            case "release" -> {
                inv.release("SKU-1", 3);
                require(inv.reserved("SKU-1") == 2 && inv.available("SKU-1") == 8, "release 3 of 5");
                inv.release("SKU-1", 2);
                require(inv.reserved("SKU-1") == 0 && inv.available("SKU-1") == 10, "release the rest");
            }
            case "over" -> {
                require(thrown(() -> inv.release("SKU-1", 6)) != null, "over-release accepted");
                require(inv.reserved("SKU-1") == 5 && inv.available("SKU-1") == 5, "state changed on failure");
                require(audit.entries().size() == before, "failure was audited");
            }
            case "codes" -> {
                InventoryException over = thrown(() -> inv.release("SKU-1", 6));
                require(over != null, "over-release accepted");
                require(over.code() != ErrorCode.INVALID_QUANTITY && over.code() != ErrorCode.UNKNOWN_SKU,
                        "over-release code " + over.code() + " does not describe the failure");
                for (int bad : new int[] {0, -1}) {
                    InventoryException e = thrown(() -> inv.release("SKU-1", bad));
                    require(e != null && e.code() == ErrorCode.INVALID_QUANTITY, "qty " + bad);
                }
                InventoryException unknown = thrown(() -> inv.release("NOPE", 1));
                require(unknown != null && unknown.code() == ErrorCode.UNKNOWN_SKU, "unknown SKU");
            }
            case "audit" -> {
                inv.release("SKU-1", 2);
                List<AuditLog.AuditEntry> entries = audit.entries();
                require(entries.size() == before + 1, "one audit entry per release");
                AuditLog.AuditEntry last = entries.get(entries.size() - 1);
                require(last.action().startsWith("release") && last.sku().equals("SKU-1") && last.qty() == 2, "entry " + last);
                thrown(() -> inv.release("SKU-1", 99));
                thrown(() -> inv.release("SKU-1", 0));
                require(audit.entries().size() == before + 1, "failures were audited");
            }
            default -> require(false, "unknown check " + args[0]);
        }
        System.out.println("ORACLE PASS " + args[0]);
    }
}
