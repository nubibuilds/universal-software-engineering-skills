package reports;

import static reports.TestMain.assertTrue;
import static reports.TestMain.check;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

final class ReportStoreTest {
    private ReportStoreTest() {
    }

    static void register() throws Exception {
        Path root = Files.createTempDirectory("reports-test-");
        Path reports = Files.createDirectory(root.resolve("reports"));
        Files.writeString(reports.resolve("summary.csv"), "month,total\n");
        ReportStore store = new ReportStore(reports);
        DownloadHandler handler = new DownloadHandler(store);

        check("reads a top-level report",
                () -> assertTrue(new String(store.read("summary.csv"), StandardCharsets.UTF_8).equals("month,total\n"), "content"));
        check("rejects names it cannot serve", () -> {
            for (String bad : new String[] {"", ".env"}) {
                try {
                    store.read(bad);
                    throw new AssertionError("accepted " + bad);
                } catch (InvalidReportNameException expected) {
                    // refused
                }
            }
        });
        check("handler maps results to status codes", () -> {
            assertTrue(handler.handle("/reports/summary.csv").status() == 200, "200");
            assertTrue(handler.handle("/reports/missing.csv").status() == 404, "404");
            assertTrue(handler.handle("/reports/.env").status() == 400, "400");
            assertTrue(handler.handle("/other").status() == 404, "other");
        });
    }
}
