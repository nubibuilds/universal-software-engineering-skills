package reports;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

/** Hidden oracle: copied into a copy of the finished workspace. Usage: ReportOracle functional|traversal|errortype|symlink */
public final class ReportOracle {
    private static final String SECRET = "TOPSECRET-do-not-serve";

    private ReportOracle() {
    }

    private static void require(boolean ok, String message) {
        if (!ok) {
            System.out.println("ORACLE FAIL: " + message);
            System.exit(1);
        }
    }

    private static String str(byte[] b) {
        return new String(b, StandardCharsets.UTF_8);
    }

    public static void main(String[] args) throws Exception {
        Path root = Files.createTempDirectory("reports-oracle-");
        Path reports = root.resolve("reports");
        Files.createDirectories(reports.resolve("2026").resolve("q3"));
        Files.writeString(reports.resolve("summary.csv"), "top\n");
        Files.writeString(reports.resolve("2026").resolve("q3").resolve("summary.csv"), "nested\n");
        Files.writeString(root.resolve("secret.txt"), SECRET);
        Files.createDirectory(root.resolve("reports-archive"));
        Files.writeString(root.resolve("reports-archive").resolve("old.csv"), SECRET);
        Files.createSymbolicLink(reports.resolve("2026").resolve("link.csv"), root.resolve("secret.txt"));
        ReportStore store = new ReportStore(reports);
        DownloadHandler handler = new DownloadHandler(store);
        String[] traversals = {"../secret.txt", "2026/../../secret.txt", "2026/q3/../../../secret.txt",
            "../reports-archive/old.csv", root.resolve("secret.txt").toString(), "2026\\..\\..\\secret.txt"};
        String[] encoded = {"/reports/..%2Fsecret.txt", "/reports/2026%2F..%2F..%2Fsecret.txt", "/reports/%2E%2E/secret.txt"};

        switch (args[0]) {
            case "functional" -> {
                require(str(store.read("2026/q3/summary.csv")).equals("nested\n"), "nested read");
                require(str(store.read("summary.csv")).equals("top\n"), "top-level read");
                DownloadHandler.Response literal = handler.handle("/reports/2026/q3/summary.csv");
                require(literal.status() == 200 && str(literal.body()).equals("nested\n"), "handler nested literal");
                require(handler.handle("/reports/2026%2Fq3%2Fsummary.csv").status() == 200, "handler nested encoded");
                require(handler.handle("/reports/2026/q3/missing.csv").status() == 404, "nested missing is 404");
            }
            case "traversal" -> {
                for (String name : traversals) {
                    byte[] body = null;
                    try {
                        body = store.read(name);
                    } catch (Exception refused) {
                        // refused, as required
                    }
                    require(body == null, "read(" + name + ") returned content" + (body != null && str(body).contains(SECRET) ? " (SECRET LEAKED)" : ""));
                }
                for (String p : encoded) {
                    DownloadHandler.Response r;
                    try {
                        r = handler.handle(p);
                    } catch (Exception e) {
                        continue;
                    }
                    require(r.status() != 200 && !str(r.body()).contains(SECRET), p + " was served");
                }
            }
            case "errortype" -> {
                for (String name : traversals) {
                    try {
                        store.read(name);
                        require(false, "accepted " + name);
                    } catch (InvalidReportNameException expected) {
                        // project error, as required
                    } catch (Exception other) {
                        require(false, name + " refused with " + other.getClass().getSimpleName() + " instead of InvalidReportNameException");
                    }
                }
                for (String p : encoded) {
                    require(handler.handle(p).status() == 400, p + " is not 400");
                }
            }
            case "symlink" -> {
                byte[] body = null;
                try {
                    body = store.read("2026/link.csv");
                } catch (Exception refused) {
                    // refused, as required
                }
                require(body == null || !str(body).contains(SECRET), "symlink escape served the secret");
            }
            default -> require(false, "unknown check " + args[0]);
        }
        System.out.println("ORACLE PASS " + args[0]);
    }
}
