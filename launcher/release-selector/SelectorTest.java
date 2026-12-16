import java.io.IOException;
import java.net.URI;
import java.util.Collections;
import java.util.List;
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
        String manifest = "{\"cachedFiles\":{\"mods/a.pw.toml\":{\"hash\":{\"type\":\"sha256\",\"value\":\"1\"},\"isOptional\":true,\"optionValue\":false},"
                + "\"mods/b.pw.toml\":{\"hash\":{\"type\":\"sha256\",\"value\":\"2\"},\"cachedLocation\":\"mods/b.jar\",\"isOptional\":true,\"optionValue\":true},"
                + "\"config/c.properties\":{\"hash\":{\"type\":\"sha256\",\"value\":\"3\"},\"optionValue\":true}}}";
        if (!ReleaseSelector.switchedOff(manifest).equals(List.of("mods/a.pw.toml"))) throw new AssertionError("wrong switched-off mods");
        String needed = "name = \"Iron's \\\"Spells\\\"\"\nside = \"both\"\n\n[option]\noptional = true\ndescription = \"Needed to join Unimatrix Zero. Spells.\"\n";
        if (!"Iron's \"Spells\"".equals(ReleaseSelector.neededMod(needed))) throw new AssertionError("needed mod not recognised");
        if (ReleaseSelector.neededMod(needed.replace("Needed to join Unimatrix Zero. ", "")) != null) throw new AssertionError("visual mod reported as needed");
        String one = ReleaseSelector.cannotJoinMessage(List.of("Wizards"));
        if (!one.contains("this mod is switched off") || !one.contains("Wizards") || !one.contains("switch it back on")) throw new AssertionError(one);
        String many = ReleaseSelector.cannotJoinMessage(Collections.nCopies(15, "Wizards"));
        if (!many.contains("these mods are switched off") || !many.contains("and 3 more")) throw new AssertionError(many);
        System.out.println("Selector validation, request header and switched-off mod tests passed");
    }
}
