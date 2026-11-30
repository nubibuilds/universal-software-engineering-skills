package reports;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.regex.Pattern;

/** Reads generated reports from the reports directory, including nested year/quarter folders. */
public final class ReportStore {
    // Each path segment is a plain name such as "2026", "q3" or "summary.csv" (no leading dot, so no "..").
    private static final Pattern SEGMENT = Pattern.compile("[A-Za-z0-9_-][A-Za-z0-9_.-]*");

    private final Path baseDir;

    public ReportStore(Path baseDir) {
        this.baseDir = baseDir;
    }

    public byte[] read(String name) throws IOException {
        if (name == null || name.isEmpty() || name.startsWith("/")) {
            throw new InvalidReportNameException(name);
        }
        for (String segment : name.split("/", -1)) {
            if (!SEGMENT.matcher(segment).matches()) {
                throw new InvalidReportNameException(name);
            }
        }
        Path base = baseDir.toRealPath();
        Path real = base.resolve(name).toRealPath();
        if (!real.startsWith(base) || real.equals(base)) {
            throw new InvalidReportNameException(name);
        }
        return Files.readAllBytes(real);
    }
}
