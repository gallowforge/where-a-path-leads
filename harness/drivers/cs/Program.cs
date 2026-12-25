using System;
using System.IO;

Func<string, string> f = args[0] switch {
    "Path.GetFullPath" => Path.GetFullPath,
    // .NET has no function that follows every link; this one follows the last name only, and gives null when that is no link
    "File.ResolveLinkTarget" => p => File.ResolveLinkTarget(p, true)?.FullName ?? Path.GetFullPath(p),
    _ => throw new ArgumentException(args[0])
};
var o = new StreamWriter(Console.OpenStandardOutput()) { AutoFlush = true };
int start = int.Parse(args[2]), i = 0;
foreach (var p in File.ReadLines(args[1])) {
    if (i >= start) {
        try { o.Write($"{i}\tO\t{f(p)}\n"); }
        catch (IOException e) { o.Write($"{i}\tE\t{e.GetType().Name}\n"); }
    }
    i++;
}
