import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Locale;

/** Resolves one approved release and delegates installation to Packwiz. */
public final class ReleaseSelector {
    private static final String PACK_BASE =
            "https://raw.githubusercontent.com/kottmans/minecraft-unimatrix-zero/";

    static URI packUri(String selector) throws IOException, InterruptedException {
        URI uri = URI.create(selector);
        if (!"https".equalsIgnoreCase(uri.getScheme()) || uri.getHost() == null
                || uri.getUserInfo() != null || uri.getFragment() != null
                || (uri.getPort() != -1 && uri.getPort() != 443)) {
            throw new IOException("Release selector must be an HTTPS URL without credentials or fragment");
        }
        HttpClient client = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(10))
                .followRedirects(HttpClient.Redirect.NEVER)
                .build();
        HttpRequest request = selectorRequest(uri);
        HttpResponse<byte[]> response = client.send(request, HttpResponse.BodyHandlers.ofByteArray());
        if (response.statusCode() != 200) {
            throw new IOException("Release selector returned HTTP " + response.statusCode());
        }
        if (response.body().length > 128) {
            throw new IOException("Release selector is too large");
        }
        return immutableUri(new String(response.body(), StandardCharsets.US_ASCII));
    }

    static HttpRequest selectorRequest(URI uri) {
        HttpRequest.Builder builder = HttpRequest.newBuilder(uri)
                .timeout(Duration.ofSeconds(30))
                .header("User-Agent", "Unimatrix-Zero-ReleaseSelector/1.1");
        if ("api.github.com".equalsIgnoreCase(uri.getHost())) {
            builder.header("Accept", "application/vnd.github.raw+json")
                    .header("X-GitHub-Api-Version", "2022-11-28");
        } else {
            builder.header("Accept", "text/plain");
        }
        return builder.GET().build();
    }

    static URI immutableUri(String body) throws IOException {
        String commit = body.strip();
        if (!commit.matches("[0-9a-f]{40}")) {
            throw new IOException("Release selector does not contain one full lowercase Git commit ID");
        }
        return URI.create(PACK_BASE + commit + "/pack.toml");
    }

    public static void main(String[] args) {
        if (args.length != 2) {
            System.err.println("Usage: java -jar release-selector.jar <minecraft-directory> <selector-https-url>");
            System.exit(2);
        }
        try {
            Path directory = Path.of(args[0]).toAbsolutePath().normalize();
            Path bootstrap = directory.resolve("packwiz-installer-bootstrap.jar");
            if (!Files.isDirectory(directory) || !Files.isRegularFile(bootstrap)) {
                throw new IOException("Packwiz bootstrap not found in " + directory);
            }
            URI pack = packUri(args[1]);
            System.out.println("Approved Packwiz URL: " + pack);
            boolean windows = System.getProperty("os.name").toLowerCase(Locale.ROOT).startsWith("windows");
            Path java = Path.of(System.getProperty("java.home"), "bin", windows ? "java.exe" : "java");
            Process process = new ProcessBuilder(java.toString(), "-jar", bootstrap.toString(), pack.toString())
                    .directory(directory.toFile()).inheritIO().start();
            int status = process.waitFor();
            if (status != 0) {
                System.err.println("Packwiz exited with status " + status);
            }
            System.exit(status);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            System.err.println("Release synchronization interrupted");
            System.exit(1);
        } catch (IOException | RuntimeException e) {
            System.err.println("Release synchronization failed: " + e.getMessage());
            System.exit(1);
        }
    }
}
