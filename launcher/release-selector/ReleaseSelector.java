import java.awt.GraphicsEnvironment;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.swing.JOptionPane;

/**
 * Resolves one approved release, delegates installation to Packwiz, and tells
 * the player when a mod they switched off keeps them from joining the server.
 */
public final class ReleaseSelector {
    private static final String PACK_BASE =
            "https://raw.githubusercontent.com/kottmans/minecraft-unimatrix-zero/";
    /** Start of a mod's option description when the server refuses players without it. */
    private static final String NEEDED = "Needed to join Unimatrix Zero.";
    private static final int LISTED_MODS = 12;
    private static final Pattern PACKWIZ_FILE = Pattern.compile(
            "\"([^\"]+\\.pw\\.toml)\":\\{((?:[^{}]|\\{[^{}]*\\})*)\\}");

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
                .header("User-Agent", "Unimatrix-Zero-ReleaseSelector/1.2");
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

    /** The metadata files of the mods that are switched off, from Packwiz's packwiz.json. */
    static List<String> switchedOff(String manifest) {
        List<String> files = new ArrayList<>();
        Matcher file = PACKWIZ_FILE.matcher(manifest);
        while (file.find()) {
            if (file.group(2).contains("\"optionValue\":false")) {
                files.add(file.group(1));
            }
        }
        return files;
    }

    /** The mod's name if players need it to join the server, otherwise null. */
    static String neededMod(String metadata) {
        String description = tomlString(metadata, "description");
        return description != null && description.startsWith(NEEDED) ? tomlString(metadata, "name") : null;
    }

    private static String tomlString(String toml, String key) {
        Matcher value = Pattern.compile("(?m)^" + key + " = \"((?:[^\"\\\\]|\\\\.)*)\"").matcher(toml);
        return value.find() ? value.group(1).replace("\\\"", "\"").replace("\\\\", "\\") : null;
    }

    static String cannotJoinMessage(List<String> mods) {
        StringBuilder text = new StringBuilder("You can't join Unimatrix Zero right now, because ")
                .append(mods.size() == 1 ? "this mod is" : "these mods are").append(" switched off:\n\n");
        mods.stream().sorted(String.CASE_INSENSITIVE_ORDER).limit(LISTED_MODS)
                .forEach(mod -> text.append("  \u2022 ").append(mod).append('\n'));
        if (mods.size() > LISTED_MODS) {
            text.append("  and ").append(mods.size() - LISTED_MODS).append(" more\n");
        }
        return text.append("\nThe game starts anyway. To join the server, start it again, choose ")
                .append("\"Optional mods...\"\nand switch ").append(mods.size() == 1 ? "it" : "them")
                .append(" back on.").toString();
    }

    /** Never stops the game from starting: a failed check is only logged. */
    private static void warnIfCannotJoin(Path directory, URI pack) throws InterruptedException {
        try {
            Path manifest = directory.resolve("packwiz.json");
            List<String> off = Files.isRegularFile(manifest) ? switchedOff(Files.readString(manifest)) : List.of();
            if (off.isEmpty()) {
                return;
            }
            HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
            List<String> needed = new ArrayList<>();
            for (String file : off) {
                HttpRequest request = HttpRequest.newBuilder(pack.resolve(file)).timeout(Duration.ofSeconds(10))
                        .header("User-Agent", "Unimatrix-Zero-ReleaseSelector/1.2").GET().build();
                HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
                String mod = response.statusCode() == 200 ? neededMod(response.body()) : null;
                if (mod != null) {
                    needed.add(mod);
                }
            }
            if (needed.isEmpty()) {
                return;
            }
            String message = cannotJoinMessage(needed);
            System.out.println(message);
            if (!GraphicsEnvironment.isHeadless()) {
                JOptionPane.showMessageDialog(null, message, "Unimatrix Zero", JOptionPane.WARNING_MESSAGE);
            }
        } catch (IOException | RuntimeException e) {
            System.err.println("Could not check the switched-off mods: " + e.getMessage());
        }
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
            } else {
                warnIfCannotJoin(directory, pack);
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
