import java.io.File;
import java.io.IOException;
import java.net.HttpURLConnection;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.Properties;
import java.util.concurrent.TimeUnit;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/**
 * Start jar for the hosted server: brings the pack files up to the newest commit on GitHub, then
 * hands over to the host's own server.jar (named in this jar's Class-Path). See README.md.
 */
public class AutoUpdateStart {
    static final Path DIR = Path.of("auto-update");
    static final Path INSTALLED = DIR.resolve("installed-commit.txt");
    // Exists while an update runs. If it is still there at the next start, the files may be mixed.
    static final Path UNFINISHED = DIR.resolve("update-unfinished");
    static final int ATTEMPTS = 3;

    public static void main(String[] args) throws Exception {
        boolean start;
        try {
            start = update();
        } catch (Exception e) {
            log("Update failed: " + e);
            start = !Files.exists(UNFINISHED);
        }
        if (!start) {
            log("NOT STARTING: the last update did not finish, so mods may be missing and the world could lose blocks.");
            log("Fix the problem shown above and restart. To start anyway, set enabled=false in auto-update/config.properties.");
            System.exit(1);
        }
        log("Starting the server.");
        Class.forName("app.mcjars.serverstarter.ServerStarter").getMethod("main", String[].class).invoke(null, (Object) args);
    }

    /** Returns false when the server must not start. */
    static boolean update() throws Exception {
        Properties config = new Properties();
        try (var in = Files.newBufferedReader(DIR.resolve("config.properties"))) {
            config.load(in);
        }
        if (!Boolean.parseBoolean(config.getProperty("enabled", "true").trim())) {
            log("Updates are switched off in auto-update/config.properties.");
            return true;
        }
        String repo = config.getProperty("repo").trim();
        String branch = config.getProperty("branch", "main").trim();

        // Git's own ref list: always current and without the API's rate limit. Files are then read by
        // commit, because raw.githubusercontent.com serves branch files up to 5 minutes late.
        String refs = get(config.getProperty("gitBase", "https://github.com/").trim() + repo + ".git/info/refs?service=git-upload-pack");
        String commit = find("([0-9a-f]{40}) refs/heads/" + Pattern.quote(branch) + "\\n", refs, "branch " + branch);
        if (!Files.exists(UNFINISHED) && Files.exists(INSTALLED) && Files.readString(INSTALLED).trim().equals(commit)) {
            log("Already up to date (" + commit.substring(0, 7) + ").");
            return true;
        }

        String pack = config.getProperty("rawBase", "https://raw.githubusercontent.com/").trim() + repo + "/" + commit + "/pack.toml";
        String neoforge = find("(?m)^neoforge = \"([^\"]+)\"", get(pack), "NeoForge version");
        if (!Files.isDirectory(Path.of("libraries/net/neoforged/neoforge", neoforge))) {
            log("Update skipped: the pack needs NeoForge " + neoforge + ". Install it in the panel, then restart.");
            return !Files.exists(UNFINISHED);
        }

        log("Updating to " + commit.substring(0, 7) + " ...");
        // Only before a fresh update: a retry must not replace the good copy with a mixed one.
        if (!Files.exists(UNFINISHED)) backup();
        Files.writeString(UNFINISHED, commit);
        for (int attempt = 1; attempt <= ATTEMPTS; attempt++) {
            if (runInstaller(pack)) {
                Files.writeString(INSTALLED, commit);
                Files.delete(UNFINISHED);
                log("Update finished.");
                return true;
            }
            log("Attempt " + attempt + " of " + ATTEMPTS + " failed.");
        }
        return false;
    }

    static boolean runInstaller(String pack) throws Exception {
        Process p = new ProcessBuilder(
                Path.of(System.getProperty("java.home"), "bin", "java").toString(), "-Xmx512M",
                "-jar", DIR.resolve("packwiz-installer-bootstrap.jar").toString(),
                "--bootstrap-no-update", "--bootstrap-main-jar", DIR.resolve("packwiz-installer.jar").toString(),
                "--no-gui", "--side", "server", pack)
                .redirectOutput(ProcessBuilder.Redirect.INHERIT).redirectError(ProcessBuilder.Redirect.INHERIT).start();
        p.getOutputStream().close(); // no console input, so the installer cannot wait for an answer
        if (!p.waitFor(15, TimeUnit.MINUTES)) {
            p.destroyForcibly().waitFor();
            log("The installer took longer than 15 minutes.");
            return false;
        }
        return p.exitValue() == 0;
    }

    /** Keeps the config and scripts from before the update in auto-update/previous. */
    static void backup() throws IOException {
        Path target = DIR.resolve("previous");
        if (Files.exists(target)) {
            try (Stream<Path> old = Files.walk(target)) {
                old.sorted(java.util.Comparator.reverseOrder()).map(Path::toFile).forEach(File::delete);
            }
        }
        for (String folder : new String[] {"config", "kubejs"}) {
            Path source = Path.of(folder);
            if (!Files.isDirectory(source)) continue;
            try (Stream<Path> files = Files.walk(source)) {
                for (Path f : (Iterable<Path>) files::iterator) {
                    Path to = target.resolve(f);
                    if (Files.isDirectory(f)) Files.createDirectories(to);
                    else Files.copy(f, to, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.COPY_ATTRIBUTES);
                }
            }
        }
    }

    static String get(String url) throws IOException {
        HttpURLConnection c = (HttpURLConnection) URI.create(url).toURL().openConnection();
        c.setConnectTimeout(10_000);
        c.setReadTimeout(20_000);
        c.setRequestProperty("User-Agent", "server-auto-update");
        if (c.getResponseCode() != 200) throw new IOException("HTTP " + c.getResponseCode() + " from " + url);
        try (var in = c.getInputStream()) {
            return new String(in.readAllBytes(), StandardCharsets.UTF_8);
        }
    }

    static String find(String regex, String text, String what) throws IOException {
        Matcher m = Pattern.compile(regex).matcher(text);
        if (!m.find()) throw new IOException(what + " not found");
        return m.group(1);
    }

    static void log(String text) {
        System.out.println("[auto-update] " + text);
    }
}
