<?php
[$me, $name, $file, $start] = $argv;
if ($name !== "realpath") exit(2);
foreach (file($file, FILE_IGNORE_NEW_LINES) as $i => $p) {
    if ($i < (int)$start) continue;
    clearstatcache(true);                    // each path is asked afresh
    $r = realpath($p);
    fwrite(STDOUT, $r === false ? "$i\tE\tfalse\n" : "$i\tO\t$r\n");
}
