// Opens through os.Root what a program was asked for, or creates it, and says where the file is: the name the kernel gives for the open file.
package main

import (
	"bufio"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"strings"
)

func main() {
	base := os.Args[2]
	r, err := os.OpenRoot(base)
	if err != nil {
		panic(err)
	}
	s := bufio.NewScanner(os.Stdin)
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	for s.Scan() {
		rel := strings.TrimLeft(strings.TrimPrefix(s.Text(), base+"/"), "/")
		if rel == "" {
			rel = "."
		}
		end := "there"
		f, err := r.Open(rel)
		if errors.Is(err, fs.ErrNotExist) {
			end = "new"
			f, err = r.OpenFile(rel, os.O_CREATE|os.O_WRONLY, 0o600)
		}
		if err != nil {
			var p *fs.PathError
			if errors.As(err, &p) {
				err = p.Err
			}
			fmt.Fprintf(w, "refused\t%s\n", err)
			continue
		}
		at, err := os.Readlink(fmt.Sprintf("/proc/self/fd/%d", f.Fd()))
		if err != nil {
			panic(err)
		}
		f.Close()
		if end == "new" {
			if err := os.Remove(at); err != nil {
				panic(err)
			}
		}
		fmt.Fprintf(w, "%s\t%s\n", end, at)
	}
}
