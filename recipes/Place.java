import java.io.*;
import java.nio.file.*;

public class Place {
    static Path place(String s) throws IOException {
        Path p = Path.of(s);
        try {
            return p.toRealPath();
        } catch (NoSuchFileException e) {
            String name = s.substring(s.lastIndexOf('/') + 1);      // not getFileName: Path drops a final slash
            if (name.isEmpty() || name.equals(".") || name.equals("..")) throw e;
            Path out = p.getParent().toRealPath().resolve(name);
            if (!Files.notExists(out, LinkOption.NOFOLLOW_LINKS)) throw new IOException("something is there");     // not !exists: that is also true when we cannot look
            return out;
        }
    }

    public static void main(String[] a) throws IOException {
        int i = 0;
        var out = new PrintStream(new BufferedOutputStream(System.out));
        for (String p : Files.readAllLines(Path.of(a[1]))) {
            try { out.println(i + "\tO\t" + place(p)); } catch (IOException e) { out.println(i + "\tE\t" + e.getClass().getSimpleName()); }
            i++;
        }
        out.flush();
    }
}
