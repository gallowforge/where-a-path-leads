<?php
function place(string $p): string|false {
    $real = realpath($p);
    if ($real !== false) return $real;
    $cut = strrpos($p, '/');
    $name = substr($p, $cut + 1);
    if ($name === '' || $name === '.' || $name === '..') return false;
    $dir = realpath(substr($p, 0, $cut + 1));
    if ($dir === false || !is_dir($dir) || !is_executable($dir)) return false;      // the last: we could not look into it
    $out = "$dir/$name";
    return is_link($out) || file_exists($out) ? false : $out;      // is_link does not follow the name. realpath gives no reason, so a loop ends here too
}
$s = '';
foreach (file($argv[2], FILE_IGNORE_NEW_LINES) as $i => $p) { $r = place($p); $s .= $r === false ? "$i\tE\tfalse\n" : "$i\tO\t$r\n"; }
echo $s;
