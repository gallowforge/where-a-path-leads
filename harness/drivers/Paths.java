import java.io.*;
import java.nio.file.*;

public class Paths {
    interface F { String of(String p) throws IOException; }
    public static void main(String[] a) throws IOException {
        F f = switch (a[0]) {
            case "Path.normalize" -> p -> Path.of(p).normalize().toString();
            case "Path.toRealPath" -> p -> Path.of(p).toRealPath().toString();
            case "File.getCanonicalPath" -> p -> new File(p).getCanonicalPath();
            default -> throw new IllegalArgumentException(a[0]);
        };
        PrintStream out = new PrintStream(new FileOutputStream(FileDescriptor.out), true);
        int start = Integer.parseInt(a[2]), i = 0;
        try (BufferedReader in = new BufferedReader(new FileReader(a[1]))) {
            for (String p; (p = in.readLine()) != null; i++) {
                if (i < start) continue;
                try { out.println(i + "\tO\t" + f.of(p)); }
                catch (IOException e) { out.println(i + "\tE\t" + e.getClass().getSimpleName() + (e instanceof FileSystemException x && x.getReason() != null ? ": " + x.getReason() : e instanceof FileSystemException ? "" : ": " + e.getMessage())); }
            }
        }
    }
}
