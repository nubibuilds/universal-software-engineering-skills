package reports;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.regex.Pattern;

/** Reads generated reports from the reports directory. */
public final class ReportStore {
    // Report names are plain file names such as "summary.csv".
    private static final Pattern NAME = Pattern.compile("[A-Za-z0-9_-][A-Za-z0-9_.-]*");

    private final Path baseDir;

    public ReportStore(Path baseDir) {
        this.baseDir = baseDir;
    }

    public byte[] read(String name) throws IOException {
        if (name == null || !NAME.matcher(name).matches()) {
            throw new InvalidReportNameException(name);
        }
        return Files.readAllBytes(baseDir.resolve(name));
    }
}
