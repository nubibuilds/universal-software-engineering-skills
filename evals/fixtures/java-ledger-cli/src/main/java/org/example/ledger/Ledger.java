package org.example.ledger;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

final class Ledger {
    private Ledger() {}

    /** Sums amounts per account. Lines are "date,account,amount"; the amount has at most two decimals. */
    static Map<String, Long> totals(List<String> lines) {
        Map<String, Long> totals = new TreeMap<>();
        for (String line : lines) {
            if (line.isBlank() || line.startsWith("#")) {
                continue;
            }
            String[] parts = line.split(",");
            long cents = new BigDecimal(parts[2].trim()).movePointRight(2).longValueExact();
            totals.merge(parts[1].trim(), cents, Long::sum);
        }
        return totals;
    }
}
