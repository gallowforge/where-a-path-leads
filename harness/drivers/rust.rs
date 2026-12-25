use std::io::{BufRead, Write};
fn main() {
    let a: Vec<String> = std::env::args().collect();
    assert_eq!(a[1], "fs::canonicalize");
    let start: usize = a[3].parse().unwrap();
    let out = std::io::stdout();
    for (i, l) in std::io::BufReader::new(std::fs::File::open(&a[2]).unwrap()).lines().enumerate().skip(start) {
        let s = match std::fs::canonicalize(l.unwrap()) {
            Ok(r) => format!("{}\tO\t{}\n", i, r.display()),
            Err(e) => format!("{}\tE\t{}\n", i, e),
        };
        out.lock().write_all(s.as_bytes()).unwrap();
    }
}
