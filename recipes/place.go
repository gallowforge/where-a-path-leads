package main

import (
	"bufio"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
	"strings"
)

func place(p string) (string, error) {
	real, err := filepath.EvalSymlinks(p)
	if !errors.Is(err, fs.ErrNotExist) {
		return real, err
	}
	cut := strings.LastIndexByte(p, '/') // not filepath.Split and Clean: they would remove "link/.."
	dir, name := p[:cut+1], p[cut+1:]
	if name == "" || name == "." || name == ".." {
		return "", err
	}
	if dir, err = filepath.EvalSymlinks(dir); err != nil {
		return "", err
	}
	out := dir + "/" + name
	if _, err := os.Lstat(out); !errors.Is(err, fs.ErrNotExist) { // something is there, a link to nothing, or we cannot look
		return "", errors.New("not free")
	}
	return out, nil
}

func main() {
	in, _ := os.Open(os.Args[2])
	s := bufio.NewScanner(in)
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	for i := 0; s.Scan(); i++ {
		if r, err := place(s.Text()); err == nil {
			fmt.Fprintf(w, "%d\tO\t%s\n", i, r)
		} else {
			fmt.Fprintf(w, "%d\tE\t%v\n", i, err)
		}
	}
}
