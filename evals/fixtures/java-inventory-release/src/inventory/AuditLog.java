package inventory;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Append-only record of successful inventory changes. */
public final class AuditLog {
    public record AuditEntry(String action, String sku, int qty) {
    }

    private final List<AuditEntry> entries = new ArrayList<>();

    public void record(AuditEntry entry) {
        entries.add(entry);
    }

    public List<AuditEntry> entries() {
        return Collections.unmodifiableList(entries);
    }
}
