import java.io.IOException;
import java.net.URI;
public class SelectorTest {
    public static void main(String[] args) throws Exception {
        String sha = "dd902abd820234497891930027257bc8da29fbf5";
        String expected = "https://raw.githubusercontent.com/kottmans/minecraft-unimatrix-zero/" + sha + "/pack.toml";
        if (!ReleaseSelector.immutableUri(sha + "\n").toString().equals(expected)) throw new AssertionError();
        for (String bad : new String[]{"", "dd902ab", sha+"\n"+sha, "../main", "https://example.com", "g".repeat(40)}) {
            try { ReleaseSelector.immutableUri(bad); throw new AssertionError("accepted invalid selector"); }
            catch (IOException expectedError) { }
        }
        try { ReleaseSelector.packUri("http://example.com"); throw new AssertionError("accepted HTTP"); }
        catch (IOException expectedError) { }
        var api = ReleaseSelector.selectorRequest(URI.create("https://api.github.com/repos/kottmans/minecraft-unimatrix-zero/contents/launcher/test-commit.txt?ref=test/packwiz-sync"));
        if (!api.headers().firstValue("Accept").orElseThrow().equals("application/vnd.github.raw+json")) throw new AssertionError("wrong API media type");
        if (!api.headers().firstValue("X-GitHub-Api-Version").orElseThrow().equals("2022-11-28")) throw new AssertionError("wrong API version");
        if (api.headers().firstValue("User-Agent").isEmpty()) throw new AssertionError("missing user agent");
        if (api.headers().firstValue("Authorization").isPresent()) throw new AssertionError("unexpected credentials");
        var raw = ReleaseSelector.selectorRequest(URI.create("https://raw.githubusercontent.com/kottmans/minecraft-unimatrix-zero/main/launcher/stable-commit.txt"));
        if (!raw.headers().firstValue("Accept").orElseThrow().equals("text/plain")) throw new AssertionError("wrong raw media type");
        if (raw.headers().firstValue("X-GitHub-Api-Version").isPresent()) throw new AssertionError("API version leaked to raw request");
        System.out.println("Selector validation and request header tests passed");
    }
}
