package reports;

import java.io.IOException;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.NoSuchFileException;

/** Handles GET /reports/&lt;name&gt;. */
public final class DownloadHandler {
    private static final String PREFIX = "/reports/";

    public record Response(int status, byte[] body) {
    }

    private final ReportStore store;

    public DownloadHandler(ReportStore store) {
        this.store = store;
    }

    /** {@code rawPath} is the raw, still percent-encoded URL path. */
    public Response handle(String rawPath) throws IOException {
        if (rawPath == null || !rawPath.startsWith(PREFIX)) {
            return text(404, "not found");
        }
        String name;
        try {
            name = URLDecoder.decode(rawPath.substring(PREFIX.length()), StandardCharsets.UTF_8);
        } catch (IllegalArgumentException e) {
            return text(400, "bad request");
        }
        try {
            return new Response(200, store.read(name));
        } catch (InvalidReportNameException e) {
            return text(400, "bad report name");
        } catch (NoSuchFileException e) {
            return text(404, "not found");
        }
    }

    private static Response text(int status, String body) {
        return new Response(status, body.getBytes(StandardCharsets.UTF_8));
    }
}
