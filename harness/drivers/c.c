#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int n, char **a) {
    static char line[1 << 16];
    FILE *f = fopen(a[2], "r");
    long start = atol(a[3]);
    if (strcmp(a[1], "realpath")) return 2;
    setvbuf(stdout, NULL, _IOLBF, 0);
    for (long i = 0; fgets(line, sizeof line, f); i++) {
        line[strcspn(line, "\n")] = 0;
        if (i < start) continue;
        char *r = realpath(line, NULL);
        if (r) printf("%ld\tO\t%s\n", i, r); else printf("%ld\tE\t%s\n", i, strerrorname_np(errno));
        free(r);
    }
}
