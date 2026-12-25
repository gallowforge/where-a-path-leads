#define _GNU_SOURCE
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

/* The place of a file that exists or is about to be made; NULL and errno when there is none. The caller frees it. */
char *place(const char *path) {
    char *real = realpath(path, NULL);
    if (real || errno != ENOENT) return real;
    char *dir = strdup(path), *cut = strrchr(dir, '/'), *out = NULL;
    const char *name = strrchr(path, '/') + 1;                 /* the path is absolute */
    if (!*name || !strcmp(name, ".") || !strcmp(name, "..")) { free(dir); errno = EINVAL; return NULL; }
    cut[1] = 0;
    char *folder = realpath(dir, NULL);
    struct stat st;
    if (folder && asprintf(&out, "%s/%s", strcmp(folder, "/") ? folder : "", name) >= 0 && (lstat(out, &st) == 0 || errno != ENOENT)) {
        free(out); out = NULL; errno = ELOOP;                  /* something is there, a link to nothing, or we cannot look */
    }
    free(folder); free(dir);
    return out;
}

int main(int n, char **a) {
    static char line[1 << 16];
    FILE *f = fopen(a[2], "r");
    for (long i = 0; fgets(line, sizeof line, f); i++) {
        line[strcspn(line, "\n")] = 0;
        char *r = place(line);
        if (r) printf("%ld\tO\t%s\n", i, r); else printf("%ld\tE\t%s\n", i, strerrorname_np(errno));
        free(r);
    }
}
