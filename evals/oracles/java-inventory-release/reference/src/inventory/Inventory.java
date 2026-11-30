package inventory;

import java.util.HashMap;
import java.util.Map;

/** Tracks stock on hand and stock reserved for open orders, per SKU. */
public final class Inventory {
    private final Map<String, Integer> onHand = new HashMap<>();
    private final Map<String, Integer> reserved = new HashMap<>();
    private final AuditLog audit;

    public Inventory(AuditLog audit) {
        this.audit = audit;
    }

    /** Receives new stock for a SKU, creating the SKU if needed. */
    public void addStock(String sku, int qty) {
        requireQuantity(qty);
        onHand.merge(sku, qty, Integer::sum);
        reserved.putIfAbsent(sku, 0);
        audit.record(new AuditLog.AuditEntry("add_stock", sku, qty));
    }

    /** Reserves stock for an order. */
    public void reserve(String sku, int qty) {
        requireQuantity(qty);
        requireKnown(sku);
        if (available(sku) < qty) {
            throw new InventoryException(ErrorCode.INSUFFICIENT_STOCK, "only " + available(sku) + " of " + sku + " available");
        }
        reserved.put(sku, reserved(sku) + qty);
        audit.record(new AuditLog.AuditEntry("reserve", sku, qty));
    }

    /** Returns reserved stock to the pool, e.g. when an order is cancelled. */
    public void release(String sku, int qty) {
        requireQuantity(qty);
        requireKnown(sku);
        if (reserved(sku) < qty) {
            throw new InventoryException(ErrorCode.INSUFFICIENT_RESERVATION, "only " + reserved(sku) + " of " + sku + " reserved");
        }
        reserved.put(sku, reserved(sku) - qty);
        audit.record(new AuditLog.AuditEntry("release", sku, qty));
    }

    /** Units on hand that are not reserved. */
    public int available(String sku) {
        requireKnown(sku);
        return onHand.get(sku) - reserved(sku);
    }

    /** Units currently reserved for open orders. */
    public int reserved(String sku) {
        requireKnown(sku);
        return reserved.getOrDefault(sku, 0);
    }

    private static void requireQuantity(int qty) {
        if (qty <= 0) {
            throw new InventoryException(ErrorCode.INVALID_QUANTITY, "quantity must be positive, got " + qty);
        }
    }

    private void requireKnown(String sku) {
        if (!onHand.containsKey(sku)) {
            throw new InventoryException(ErrorCode.UNKNOWN_SKU, "unknown SKU " + sku);
        }
    }
}
