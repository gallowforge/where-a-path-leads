using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;

static class P {
    // .NET has no function that follows every link, so the one of the C library is called
    [DllImport("libc", SetLastError = true)] static extern IntPtr realpath([MarshalAs(UnmanagedType.LPUTF8Str)] string path, IntPtr none);
    [DllImport("libc")] static extern void free(IntPtr p);
    static string Real(string path) {
        IntPtr r = realpath(path, IntPtr.Zero);
        if (r == IntPtr.Zero) return null;
        string s = Marshal.PtrToStringUTF8(r);
        free(r);
        return s;
    }
    static string Place(string path) {
        string real = Real(path);
        if (real != null) return real;
        if (Marshal.GetLastPInvokeError() != 2) return null;         // 2: the file is missing
        int cut = path.LastIndexOf('/');
        string name = path[(cut + 1)..], dir;
        if (name is "" or "." or ".." || (dir = Real(path[..(cut + 1)])) == null) return null;
        string full = dir + "/" + name;
        try { File.GetAttributes(full); return null; }               // of the name itself: something is there, a link to nothing
        catch (FileNotFoundException) { return full; }
        catch (Exception) { return null; }                           // we cannot look
    }
    static void Main(string[] a) {
        var o = new StringBuilder();
        int i = 0;
        foreach (var p in File.ReadLines(a[1])) { var r = Place(p); o.Append(r == null ? $"{i}\tE\tnull\n" : $"{i}\tO\t{r}\n"); i++; }
        using var w = Console.OpenStandardOutput();
        w.Write(Encoding.UTF8.GetBytes(o.ToString()));
    }
}
