package main

import (
	"bufio"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strconv"
	"syscall"
)

func main() {
	fs := map[string]func(string) (string, error){
		"filepath.Clean":        func(p string) (string, error) { return filepath.Clean(p), nil },
		"filepath.EvalSymlinks": filepath.EvalSymlinks,
	}
	f := fs[os.Args[1]]
	in, err := os.Open(os.Args[2])
	if err != nil || f == nil {
		panic("arguments")
	}
	start, _ := strconv.Atoi(os.Args[3])
	s := bufio.NewScanner(in)
	for i := 0; s.Scan(); i++ {
		if i < start {
			continue
		}
		r, err := f(s.Text())
		if err != nil {
			var no syscall.Errno
			w := err.Error()
			if errors.As(err, &no) {
				w = no.Error()
			}
			os.Stdout.WriteString(fmt.Sprintf("%d\tE\t%s\n", i, w))
		} else {
			os.Stdout.WriteString(fmt.Sprintf("%d\tO\t%s\n", i, r))
		}
	}
}
