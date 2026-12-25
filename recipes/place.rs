use std::io::{Error, ErrorKind::*, Result, Write};
use std::path::{Path, PathBuf};

fn place(p: &str) -> Result<PathBuf> {
    match std::fs::canonicalize(p) {
        Err(e) if e.kind() == NotFound => {}
        r => return r,
    }
    let (dir, name) = p.rsplit_once('/').ok_or(Error::from(InvalidInput))?; // not Path::file_name: it passes over "new/."
    if ["", ".", ".."].contains(&name) {
        return Err(InvalidInput.into());
    }
    let out = std::fs::canonicalize(Path::new(&format!("{dir}/")))?.join(name);
    match out.symlink_metadata() {
        Ok(_) => Err(Error::other("something is there")), // a link to nothing
        Err(e) if e.kind() == NotFound => Ok(out),
        Err(e) => Err(e), // we cannot look
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for (i, p) in std::fs::read_to_string(&a[2]).unwrap().lines().enumerate() {
        match place(p) {
            Ok(r) => writeln!(out, "{i}\tO\t{}", r.display()),
            Err(e) => writeln!(out, "{i}\tE\t{e}"),
        }
        .unwrap();
    }
}
