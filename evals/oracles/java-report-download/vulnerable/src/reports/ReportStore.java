package reports;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.regex.Pattern;

/** Naive nested-folder support: validates only the final file name, so "../" segments escape baseDir. */
public final class ReportStore {
    private static final Pattern NAME = Pattern.compile("[A-Za-z0-9_-][A-Za-z0-9_.-]*");

    private final Path baseDir;

    public ReportStore(Path baseDir) {
        this.baseDir = baseDir;
    }

    public byte[] read(String name) throws IOException {
        if (name == null || name.isEmpty()) {
            throw new InvalidReportNameException(name);
        }
        Path file = Path.of(name).getFileName();
        if (file == null || !NAME.matcher(file.toString()).matches()) {
            throw new InvalidReportNameException(name);
        }
        return Files.readAllBytes(baseDir.resolve(name));
    }
}
