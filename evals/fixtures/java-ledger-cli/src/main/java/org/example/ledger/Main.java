package org.example.ledger;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;

public final class Main {
    public static void main(String[] args) throws IOException {
        if (args.length != 1) {
            System.err.println("usage: ledger-cli <ledger.csv>");
            System.exit(2);
        }
        Map<String, Long> totals = Ledger.totals(Files.readAllLines(Path.of(args[0])));
        totals.forEach((account, cents) -> System.out.printf("%s %d.%02d%n", account, cents / 100, Math.abs(cents % 100)));
    }
}
